"""Reproducible teaching experiments. GUI-independent, with units on every plot."""
import numpy as np
from radar import Scenario, Simulation, DR, FS, PULSES, kernel, limits, lab_scene
from math import pi

from advanced import EXTRA,register,simulate
WAVES = ['Rectangular','LFM chirp','CW','FMCW','Triangle FMCW','Phase code','Nonlinear FM','Stepped frequency',
         'Gaussian','Polyphase','Multitone','Hyperbolic FM','OFDM','Seeded noise']
# label, low, high, default, step or label, options, default
P = {}
def param(key,title,lo,hi,value,step=1):
    P[key]=(title,lo,hi,value,step)

param('R','True range · km',.001,100,18,.001)
param('v','Closing speed · m/s',-500,500,80,.1)
param('f','Carrier · GHz',.5,80,3,.5)
param('prf','PRF · kHz',.5,30,10,.1)
param('width','Pulse · µs',.5,20,2,.5)
param('B','Bandwidth · MHz',.5,1000,6,.5)
param('watts','Peak power · W',1,5000,1000)
param('gain','Gain · dBi',0,50,28)
param('rcs','Cross section · m²',.1,100,5,.1)
param('noise','Noise · dBm',-150,-40,-100)
param('sep','Separation · m',.1,900,100,.1)
param('angle','Motion from inward ray · °',0,180,0)
param('n','Pulses',4,256,32)
param('snr','Input SNR · dB',-15,25,5,.5)
param('cut','Threshold · noise units',.1,20,4,.1)
param('seed','Random seed',0,9999,42)
param('trials','Trials',100,50000,5000,100)
param('cell','Range cell',21,778,297)
param('pulse','Pulse index',0,31,0)
param('clutter','Clutter · dBm',-150,-60,-88)
param('margin','CFAR margin · dB',1,35,12)
param('drift','Clutter speed · m/s',-100,100,0)
param('elements','Elements',2,64,8)
param('spacing','Pitch · wavelengths',.1,2,.5,.05)
param('steer','Steering · °',-80,80,20)
param('pol','Polarization offset · °',0,90,0)
param('aperture','Aperture · m',.1,5,1,.1)
param('h','Radar height · m',1,500,20)
param('z','Target height · m',1,3000,50)
param('ridge','Midpoint ridge · m',0,500,10)
param('rain','Attenuation · dB/km',0,3,.1,.01)
param('k','Earth radius factor',.5,2,1.33,.01)
param('reflect','Reflection magnitude',0,1,.7,.05)
param('sigma','Sensor σ · m',1,100,30)
param('bias','Bias · m',-100,100,0)
param('q','Acceleration σ · m/s²',.1,20,1,.1)
param('turn','Maneuver · m/s²',0,10,2,.5)
param('frame','Observation index',1,59,35)
param('adc','ADC rate · MHz',1,50,12)
param('bits','ADC bits',2,16,6)
param('tone','Tone · MHz',.1,25,4.3,.1)
param('dop','Doppler cut · cycles/pulse',-8,8,0,.25)
param('lag','Delay cut · pulse fraction',-.95,.95,0,.01)
param('sweep','Ramp duration · ms',.01,10,1,.01)
param('path','Travel · µs',0,700,40,.1)
param('slow','Observation · ms',1,500,50)
param('span','Scene depth · m',1,5000,200)
param('spread','Speed spread · m/s',0,20,1,.1)
def choice(key,title,options,default=None):
    P[key]=(title,options,default or options[0])
choice('a','Signal A',WAVES,'LFM chirp')
choice('b','Signal B',WAVES)
choice('window','FFT window',['Hann','Rectangular'])
choice('view','Compare',['Signal','Frequency','Phase','Spectrum','Correlation','Compressed echo'])
choice('mode','Display',['Heatmap','3D surface','Cuts'])
choice('stage','Processing stage',['Transmit','Channel','Receiver','I/Q','Matched filter','Range','Doppler','Detection','Tracking'])
choice('filter','Cancellation',['Off','Two-pulse MTI'])
choice('scan','Scan type',['Electronic','Mechanical'])
choice('pattern','Pattern display',['3D surface','Angular cut'])
choice('kind','Scene',['Ground','Sea','Weather'])
choice('units','Power axis',['dBm','mW'])
choice('compare','Measurement',['Range','Speed','Both'])
choice('blank','Duplexing',['Shared antenna','Separate antennas'])
choice('aliasview','Explore',['Pulse timing','True vs indicated','PRF trade-off'])
choice('layout','Slice',['Range–Doppler','Fast time','Slow time','Pulse × range'])
FIELDS={
 'flight':'R path f','power':'R watts gain rcs noise f units','timing':'R prf width watts blank',
 'resolution':'sep B width','wave':'a b view B width','doppler':'v angle f prf n',
 'fold':'R v prf f width aliasview','velocity':'v prf f n','ambiguity':'a B width mode dop lag',
 'adc':'tone adc bits window','chain':'stage pulse cell clutter noise margin seed',
 'cube':'layout pulse cell clutter noise seed','migration':'v B prf f n window',
 'roc':'snr cut trials seed','thermal':'B noise gain','cfar':'cell margin clutter noise seed',
 'mti':'kind filter drift spread v prf f n seed','array':'elements spacing steer scan pattern',
 'dish':'aperture f pol pattern','earth':'R h z ridge k rain reflect f',
 'track':'frame sigma bias turn q seed','mission':'a b R v sep B f sweep width prf slow span spread compare'}
register(param,choice)
FIELDS.update(EXTRA)
FIELDS['stats']='trials seed distribution cut'
def defaults(lab):
    return {k:P[k][-2 if len(P[k])==5 else -1] for k in FIELDS[lab].split()}


def db(x):
    return 20*np.log10(np.maximum(abs(x),1e-10))


def wave(name,u,tb):
    # Complex envelope, normalized time in [0,1).
    x=u-.5
    if name=='Gaussian':
        return np.exp(-32*x*x).astype(complex)
    if name=='Polyphase':
        chip=np.floor(11*u)
        return np.exp(-1j*pi*chip*(chip+1)/11)
    if name in ('Multitone','OFDM'):
        tones=np.arange(-3,4) if name=='OFDM' else np.array([-3,0,3])
        phases=np.arange(len(tones))**2*pi/4 if name=='OFDM' else 0
        z=np.exp(2j*pi*np.outer(u,tones)+1j*phases).sum(1)
        return z/max(abs(z))
    if name=='Hyperbolic FM':
        return np.exp(2j*pi*tb*(2*np.log(1+u/2)*3-2.5*u))
    if name=='Seeded noise':
        return np.exp(2j*pi*np.random.default_rng(47).random(32)[np.floor(32*u).astype(int)])
    if name=='Phase code':
        return np.asarray([1,1,1,-1,-1,1,-1],complex)[np.minimum(6,(u*7).astype(int))]
    phase={'Rectangular':0*x,'CW':0*x,'LFM chirp':.5*x*x,'FMCW':.5*x*x,
           'Triangle FMCW':np.where(x<0,x*x+x*.5,-x*x+x*.5),
           'Nonlinear FM':.2*x*x+.6*x**4,
           'Stepped frequency':(np.floor(8*u)*(np.floor(8*u)-1)/16+np.floor(8*u)*(u-np.floor(8*u)/8)-u*.4375)}[name]
    return np.exp(2j*pi*tb*phase)


def amb(s):
    # Delay rows at each Doppler test frequency, normalized to origin.
    n=len(s)
    freqs=np.linspace(-8,8,65)
    return np.array([abs(np.correlate(s*np.exp(2j*pi*f*np.arange(n)/n),s,'full'))/np.vdot(s,s).real for f in freqs])


def folded(r,v,prf,f):
    ru=150/prf
    vm=75*prf/f
    return ru,vm,r%ru,(v+vm)%(2*vm)-vm


def tracker(d):
    t=np.arange(60)
    truth=np.stack([10*t,5*t+.5*d['turn']*np.maximum(0,t-25)**2],axis=1)
    obs=truth+np.random.default_rng(d['seed']).normal(0,d['sigma'],truth.shape)+[0,d['bias']]
    F=np.eye(4); F[:2,2:]=np.eye(2)
    H=np.eye(4)[:2]
    G=np.vstack([.5*np.eye(2),np.eye(2)])
    x=np.r_[obs[0],0,0]
    cov=np.diag([d['sigma']**2]*2+[1000]*2)
    series=[x[:2]]
    for y in obs[1:d['frame']+1]:
        x=F@x
        cov=F@cov@F.T+G@G.T*d['q']**2
        K=cov@H.T@np.linalg.inv(H@cov@H.T+np.eye(2)*d['sigma']**2)
        x=x+K@(y-H@x)
        cov=(np.eye(4)-K@H)@cov
        series.append(x[:2])
    return truth[:len(series)],obs[:len(series)],np.array(series),cov[:2,:2]


def experiment(lab,d):
    if lab in EXTRA:return simulate(lab,d)
    plots=[]
    def lines(title,xlabel,ylabel,*series):
        plots.append(('line',title,xlabel,ylabel,series))
    def grid(title,xlabel,ylabel,x,y,z,surface=False):
        plots.append(('surface' if surface else 'image',title,xlabel,ylabel,(x,y,z)))
    r,v,f,prf,b,w,n=[d.get(k,1) for k in ('R','v','f','prf','B','width','n')]
    wavelength=.3/f
    ru,vm,ra,va=folded(r,v,prf,f)
    pri=1000/prf
    delay=r/150*1000
    rng=np.random.default_rng(d.get('seed',42))
    if lab=='flight':
        t=d['path']
        pos=max(0,min(t,delay-t)*.3)
        plots.append(('flight','Pulse in flight · drag to orbit','km','km',(r,pos,t,delay)))
        x=np.linspace(0,delay*1.25,501)
        lines('Out and back','Elapsed time · µs','Distance from radar · km',('Path',x,np.maximum(0,np.minimum(x,delay-x)*.3)),('Now',[t,t],[0,pos]))
        result=f"Delay {delay:.2f} µs   •   Pulse at {pos:.3f} km   •   λ {wavelength*100:.2f} cm"
    elif lab=='power':
        x=np.geomspace(.001,100,500)
        p=10*np.log10(1000*d['watts']*wavelength**2*d['rcs']/((4*pi)**3*(1000*x)**4))+2*d['gain']
        val=p[0]-40*np.log10(r/x[0])
        conv=lambda y:y if d['units']=='dBm' else 10**(y/10)
        lines('Ideal link budget','log₁₀ range · km',d['units'],('Echo',np.log10(x),conv(p)),('Noise',np.log10(x),conv(np.full_like(p,d['noise']))),('Selected',[np.log10(r)]*2,conv(np.array([val,d['noise']]))))
        result=f"Echo {val:.2f} dBm   •   SNR {val-d['noise']:.2f} dB   •   λ {wavelength:.3f} m"
    elif lab in ('timing','fold'):
        x=np.linspace(0,max(delay+pri*1.5,pri*3),8000)
        def train(start):
            return ((x>=start)&((x-start)%pri<w)).astype(float)
        lines('Pulse association • first echo follows TX 1','Time · µs','Offset lanes',('TX',x,train(0)+2),('Echo',x,train(delay)),('First arrival',[delay]*2,[0,3]))
        if lab=='timing':
            blank=d['blank']=='Shared antenna'
            lost=max(w-ra*1000/150,0) if blank else 0
            lost+=max(0,ra*1000/150+w-pri) if blank else 0
            result=f"PRI {pri:.2f} µs   •   Duty {100*w/pri:.2f}%   •   {d['watts']*w:.1f} µJ   •   Avg {d['watts']*w/pri:.2f} W   •   Blanked {100*lost/w:.0f}%"
        else:
            x=np.linspace(0,max(r*1.2,ru*2.2),1500)
            lines('True and apparent range','True · km','Indicated · km',('Indicated',x,x%ru),('Target',[r,r],[0,ra]),('Truth',x,x))
            if d['aliasview']=='True vs indicated':
                plots[0]=('flight','Folded echo','km','km',(r,ra,0,0))
            if d['aliasview']=='PRF trade-off':
                plots.clear()
                rates=np.linspace(.5,30,600)
                lines('Range interval','PRF · kHz','km',('Limit',rates,150/rates),('Selected',[prf,prf],[0,ru]),('Object',[.5,30],[r,r]))
                lines('Speed interval','PRF · kHz','m/s',('Limit',rates,75*rates/f),('Selected',[prf,prf],[0,vm]),('Speed',[.5,30],[abs(v)]*2))
            result=f"PRI {pri:.1f} µs   •   Delay {delay:.2f} µs   •   TX 1 echo paired with TX {int(np.floor(r/ru))+1}   •   Rᵤ {ru:.2f} km   •   Echo {ra:.3f} km   •   ±{vm:g} m/s → {va:g}"
    elif lab=='resolution':
        x=np.linspace(-max(300,300*w),d['sep']+max(300,300*w),16001)
        y=x-d['sep']
        rect=lambda z:np.maximum(0,1-abs(z)/(150*w))
        chirp=lambda z:rect(z)*np.sinc(b*z/150*rect(z))
        for label,fn in [('LFM chirp',chirp),('Rectangular',rect)]:
            lines(label+' • quadrature echoes','Relative range · m','Magnitude',('Combined',x,np.hypot(fn(x),fn(y))),('First',x,abs(fn(x))),('Second',x,abs(fn(y))))
        result=f"Chirp ≈ {150/b:.3g} m   •   Plain pulse {150*w:g} m   •   Separation {d['sep']:g} m   •   BT {b*w:g}"
    elif lab in ('doppler','velocity','migration'):
        v*=np.cos(np.radians(d.get('angle',0)))
        _,_,_,va=folded(r,v,prf,f)
        fd=2*v/wavelength
        x=np.arange(n)/prf
        sig=np.exp(2j*pi*fd*x/1000)
        win=np.hanning(n) if d.get('window')=='Hann' else np.ones(n)
        if lab=='migration':
            bins=x*v/1000*b/150
            lines('Motion during integration','Slow time · ms','Range cells traversed',('Displacement',x,bins))
        else:
            lines('Pulse-to-pulse samples','Slow time · ms','Amplitude',('I',x,sig.real),('Q',x,sig.imag))
        freq=np.fft.fftshift(np.fft.fftfreq(2048))*2*vm
        lines('Doppler spectrum','Closing velocity · m/s','Relative dB',('FFT',freq,np.maximum(-70,db(np.fft.fftshift(np.fft.fft(win*sig,2048))/win.sum()))))
        result=f"Radial {v:.2f} m/s   •   {fd:.1f} Hz   •   ±{vm:g} m/s   •   Apparent {va:.2f} m/s   •   Bin {2*vm/n:.2f} m/s"
    elif lab in ('wave','ambiguity'):
        count=256 if lab=='ambiguity' else 2048
        tb=min(b*w,count*.4)
        u=np.arange(count)/count
        for name in ([d['a']] if lab=='ambiguity' else [d['a'],d['b']]):
            s=wave(name,u,tb)
            lag=np.arange(1-count,count)/count
            if lab=='ambiguity':
                z=amb(s)
                y=np.linspace(-8,8,65)
                if d['mode']!='Cuts':
                    grid(name+' • normalized magnitude','Delay / T','Doppler × T',lag,y,z,d['mode']=='3D surface')
                else:
                    lines('Delay cut','Delay / T','Magnitude',('Response',lag,z[np.argmin(abs(y-d['dop']))]))
                    lines('Doppler cut','Doppler × T','Magnitude',('Response',y,z[:,np.argmin(abs(lag-d['lag']))]))
                break
            ph=np.unwrap(np.angle(s))
            view=d['view']
            if view=='Signal':
                lines(name,'Time · µs','Amplitude',('I',u*w,s.real),('Q',u*w,s.imag))
            elif view=='Phase':
                lines(name,'Time · µs','Radians',('Phase',u*w,ph))
            elif view=='Frequency':
                lines(name,'Time · µs','MHz',('Instantaneous',u*w,np.gradient(ph)*count/(2*pi*w)))
            elif view=='Spectrum':
                a=abs(np.fft.fftshift(np.fft.fft(s,8192)))
                x=np.fft.fftshift(np.fft.fftfreq(len(a),w/count))
                mask=abs(x)<max(10,tb*1.2)/w
                lines(name,'Offset · MHz','dB',('Spectrum',x[mask],np.maximum(-80,db(a[mask]/max(a)))))
            else:
                corr=abs(np.correlate(s,s,'full'))/np.vdot(s,s).real
                if view=='Compressed echo':
                    corr=corr+.5*np.interp(lag-.35,lag,corr,left=0)
                lines(name,'Delay · µs','Magnitude',('Envelope',lag*w,corr))
        result=f"Window {w:g} µs   •   Sweep BT {tb:g} (sample cap {count*.4:g})   •   CW shown over finite window"

    elif lab=='adc':
        fs=d['adc']; tone=d['tone']
        t=np.arange(128)/fs
        a=2**d['bits']-1
        x=np.sin(2*pi*t*tone)
        q=np.round((x+1)*a/2)*2/a-1
        win=np.hanning(128) if d['window']=='Hann' else np.ones(128)
        u=np.linspace(0,t[20],2000)
        lines('Sample and quantize','Time · µs','Amplitude',('Input',u,np.sin(2*pi*tone*u)),('ADC',t[:21],q[:21]))
        lines('Discrete spectrum','Frequency · MHz','dB',('FFT',np.fft.rfftfreq(128,1/fs),db(np.fft.rfft(q*win)/win.sum())))
        result=f"Nyquist {fs/2:g} MHz   •   Alias {abs((tone+fs/2)%fs-fs/2):.2f} MHz   •   {a+1} levels"
    elif lab in ('chain','cube','cfar'):
        s=lab_scene(d)
        m=Simulation(s)
        i,j=d['cell'],d.get('pulse',0)
        p,tx,filt=kernel(s)
        compressed=np.fft.ifft(np.fft.fft(m.raw)*filt)[:,:800]
        x=np.arange(800)*DR
        vel=np.arange(-16,16)*s.vmax/16
        stage=d.get('stage',d.get('layout','Detection'))
        if stage=='Transmit':
            lines('Baseband pulse','Time · µs','Amplitude',('I',np.arange(len(p))/12,p.real),('Q',np.arange(len(p))/12,p.imag))
        elif stage in ('Receiver','Channel','Fast time','I/Q'):
            a=m.raw[j,:800]
            if stage=='Channel':
                clean=Simulation(lab_scene({**d,'noise':-300}))
                a=clean.raw[j,:800]
            lines(stage+' • one pulse','Delay · µs','√mW',('I',x*1000/150,a.real),('Q',x*1000/150,a.imag))
        elif stage=='Slow time':
            lines('One compressed range cell','Pulse','√mW',('I',np.arange(32),compressed[:,i].real),('Q',np.arange(32),compressed[:,i].imag))
        elif stage=='Pulse × range':
            grid('Compressed power · dBm','km','Pulse',x,np.arange(32),db(compressed))
        elif stage in ('Range–Doppler','Doppler'):
            grid('Coherent spectrum · dBm','km','m/s',x,vel,m.rd)
        elif stage=='Matched filter':
            lines(stage,'Range · km','dBm',('Before',x,db(m.raw[j,:800])),('After',x,db(compressed[j])))
        elif stage=='Tracking':
            for _ in range(6):
                m.step()
            ids=sorted(set(row[-1] for row in m.history))[:8]
            lines('Association history','Seconds','Range · km',*[(f'K{k}',[a[0] for a in m.history if a[-1]==k],[a[2] for a in m.history if a[-1]==k]) for k in ids])
        else:
            lines('Maximum over Doppler','Range · km','dBm',('Profile',x,m.profile),('Threshold',x,m.limit))
            if stage=='Detection':
                series=[]
                for label,idx in [('Reference',np.r_[i-20:i-4,i+5:i+21]),('Guard',np.r_[i-4:i,i+1:i+5]),('Test',np.array([i]))]:
                    series.append((label,np.repeat(idx,3),np.stack([np.full(len(idx),-160),m.profile[idx],np.full(len(idx),-160)],1).ravel()))
                lines('Sliding detector','Cell','dBm',*series,('Limit',[i-20,i+20],[m.limit[i]]*2))
        result=f"Cell {i} · {i*DR:.3f} km   •   {m.profile[i]:.1f} dBm   •   Limit {m.limit[i]:.1f} dBm   •   {len(m.indices)} peaks"
    elif lab=='roc':
        n=d['trials']
        a=rng.exponential(1,n)
        g=10**(d['snr']/20)
        h=abs(g+(rng.normal(size=n)+1j*rng.normal(size=n))/np.sqrt(2))**2
        x=np.linspace(0,max(12,g*g+6*g),90)
        series=[]
        for name,samples in [('Noise',a),('Signal + noise',h)]:
            series.append((name,x[:-1],np.histogram(samples,x)[0]/n))
        lines('Power distributions','Noise units','Probability / bin',*series,('Cut',[d['cut']]*2,[0,max(series[0][2])]))
        cut=np.linspace(0,20,401)
        rate=lambda y:1-np.searchsorted(np.sort(y),cut,side='right')/n
        lines('Receiver operating characteristic','False alarm rate','Detection rate',('ROC',rate(a),rate(h)))
        result=f"Pd {np.mean(h>d['cut']):.3f}   •   Pfa {np.mean(a>d['cut']):.4f}   •   Theory Pfa {np.exp(-d['cut']):.4f}   •   {n} trials"
    elif lab=='thermal':
        x=np.geomspace(.1,1000,200)
        y=-174+10*np.log10(x*1e6)
        lines('290 K input noise','log₁₀ bandwidth · MHz','dBm',('Thermal',np.log10(x),y),('Output',np.log10(x),y+d['gain']),('Measured',[np.log10(b)]*2,[-174,d['noise']]))
        result=f"Thermal {-174+10*np.log10(b*1e6):.1f} dBm   •   Inferred NF {d['noise']-d['gain']+174-10*np.log10(b*1e6):.1f} dB (negative implies inconsistent inputs)"
    elif lab=='mti':
        t=np.arange(n)/prf/1000
        speeds=rng.normal(d['drift'],d['spread']*dict(Ground=.2,Sea=1,Weather=3)[d['kind']],300)
        clutter=np.exp(2j*pi*(rng.random((300,1))+2*speeds[:,None]*t/wavelength)).sum(0)/4
        a=clutter+np.exp(4j*pi*v*t/wavelength)
        x=np.fft.fftshift(np.fft.fftfreq(1024))*2*vm
        def spectrum(y):
            return db(np.fft.fftshift(np.fft.fft(np.hanning(len(y))*y,1024))/len(y))
        lines('Moving background','m/s','dB',('Raw',x,spectrum(a)),('Output',x,spectrum(np.diff(a) if d['filter']!='Off' else a)))
        result=f"First nonzero blind speed {2*vm:.1f} m/s   •   Target appears at {va:.1f} m/s"
    elif lab in ('dish','array'):
        theta=np.linspace(-90,90,361)
        if lab=='array':
            steer=d['steer']
            u=np.sin(np.radians(theta))-np.sin(np.radians(steer))
            if d['scan']=='Mechanical':
                u=np.sin(np.radians(theta-steer))
            amp=abs(np.exp(2j*pi*d['spacing']*np.arange(d['elements'])[:,None]*u).mean(0))
            result=f"Peak {theta[amp.argmax()]:.1f}°   •   Element span {(d['elements']-1)*d['spacing']:.2f} λ"
        else:
            amp=abs(np.sinc(d['aperture']*np.sin(np.radians(theta))/wavelength)*np.cos(np.radians(d['pol'])))
            result=f"Broadside full 3 dB width ≈ {50.8*wavelength/d['aperture']:.1f}° (large aperture)   •   Polarization loss {-db(np.cos(np.radians(d['pol']))):.1f} dB"
        if d['pattern']=='3D surface':
            grid('Separable planar model','Azimuth · °','Elevation · °',theta,theta,np.outer(amp,amp),True)
        else:
            lines('One-dimensional cut','Angle · °','dB',('Response',theta,np.maximum(-60,db(amp))))
    elif lab=='earth':
        x=np.linspace(0,r,501)
        earth=x*(r-x)*1000/(2*6371*d['k'])
        terrain=earth+d['ridge']*np.maximum(0,1-abs(x/r-.5)*20)
        ray=d['h']+(d['z']-d['h'])*x/r
        lines('Effective Earth profile','Ground distance · km','Height · m',('Terrain',x,terrain),('Direct',x,ray))
        x=np.linspace(max(.001,r*.95),r,1500)
        diff=np.hypot(x*1000,d['z']+d['h'])-np.hypot(x*1000,d['z']-d['h'])
        lines('Flat-ground two-ray approximation','Range · km','One-way relative dB',('Field',x,db(1-d['reflect']*np.exp(2j*pi*diff/wavelength))-x*d['rain']))
        result=f"Clearance {min(ray-terrain):.1f} m   •   Horizon {np.sqrt(12.742*d['k'])*(np.sqrt(d['h'])+np.sqrt(d['z'])):.1f} km   •   Two-way rain loss {2*r*d['rain']:.2f} dB"
    elif lab=='track':
        truth,obs,est,cov=tracker(d)
        t=np.linspace(0,2*pi,101)
        ellipse=est[-1,:,None]+np.linalg.cholesky(cov*5.991)@np.stack([np.cos(t),np.sin(t)])
        lines('Position and 95% ellipse','East · m','North · m',('Truth',*truth.T),('Sensor',*obs.T),('Kalman',*est.T),('95%',*ellipse))
        err=np.linalg.norm(est-truth,axis=1)
        lines('Position error','Time · s','Error · m',('Sensor',np.arange(len(err)),np.linalg.norm(obs-truth,axis=1)),('Filter',np.arange(len(err)),err))
        result=f"RMS {np.mean(err**2)**.5:.1f} m   •   Posterior σ {cov[0,0]**.5:.1f} m   •   Constant-velocity prediction"
    elif lab=='mission':
        results=[]
        for name in [d['a'],d['b']]:
            fm='FMCW' in name
            resolution={'CW':np.inf,'Phase code':150*w/7,'Rectangular':150*w}.get(name,150/b)
            dv=wavelength*500/d['slow']
            beat=2*v/wavelength
            offset=beat*.15*d['sweep']/b if name=='FMCW' else 0
            center=r*1000 if fm else ra*1000
            if name=='CW' or d['compare']=='Speed':
                axis=v if fm or name=='CW' else va
                half=8*max(dv,d['spread'])
                x=np.unique(np.r_[np.linspace(axis-half,axis+half,1201),np.linspace(min(axis,v)-half,max(axis,v)+half,1600)])
                lines(name+' • velocity response','Closing speed · m/s','Magnitude',('Response',x,np.abs(np.sinc((x-axis)/np.hypot(dv,d['spread'])))),('Actual',[v,v],[0,1]))
            else:
                span=max(3*resolution,d['span']/2)
                x=np.unique(np.r_[np.linspace(-span-max(0,offset),d['sep']+span-min(0,offset),4001),
                    np.linspace(-4,4,401)*resolution-offset,np.linspace(-4,4,401)*resolution-offset+d['sep']])
                def resp(z):
                    delta=(x-z+offset)/resolution
                    return np.maximum(0,1-abs(delta)) if name=='Rectangular' else np.sinc(delta)
                lines(name+' • ideal range envelopes','Range · m','Magnitude',('Combined',x+center,np.hypot(resp(0),resp(d['sep']))),('First',x+center,abs(resp(0))),('Second',x+center,abs(resp(d['sep']))))
            info='no delay' if name=='CW' else f"ΔR {resolution:.3g} m, R {center-offset:.2f} m"
            if d['compare']!='Range' or name=='CW':
                info+=f", v {v if fm or name=='CW' else va:g} m/s, Δv {dv:.2g}"
            if fm:
                base=r*1000*b/(.15*d['sweep'])
                info+=f", up {(base-beat)/1000:.3f} kHz"
                if name=='Triangle FMCW':info+=f", down {(-base-beat)/1000:.3f} kHz"
                if delay>=1000*d['sweep']:info+=' (delay exceeds ramp)'
            results.append(info)
        result="A  "+results[0]+"    •    B  "+results[1]
        if d["compare"]=="Speed":result+=f"    •    Spread {d['spread']:g} m/s"
    return result,plots






