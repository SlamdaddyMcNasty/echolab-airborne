"""Small, explicitly scoped experiments for Academy 4 and 5."""
import numpy as np
from math import pi

EXTRA={
 'ownship':'speed_air speed_est azimuth depression f',
 'rail':'offset v','breath':'f mm rate static remove snr seed','altimeter':'orbit rough extra correction seed',
 'soil':'depth eps assumed attenuation B','sar':'ap samples gap f B','crop':'tau eps pol',
 'weather':'prf f v spread n looks seed','bistatic':'baseline east north',
 'fusion':'sigma other bias trials seed','auto':'distance gap v second B ramp f snr seed',
 'fft':'tone adc bits binindex window keep','stats':'snr trials seed distribution cut',
 'volume':'cell3 channel p3 steer spacing slice3 seed','paired':'a b B width width2 balance snr seed',
 'replay':'frame','bench':'stage2 win2 bits bypass noise clutter seed cell',
 'math':'ratio angle','phasefold':'f mm','samplearray':'steer spacing elements',
 'precision':'R prf f v','coupling':'B sweep R v f',
 'propagate':'path R prf f camera','taper':'elements spacing steer taper',
 'fluctuate':'snr trials seed cut fluctuation pulses2'}

def register(param,choice):
    for key,title,lo,hi,initial,step in [
        ('speed_air','Aircraft speed · m/s',0,300,100,1),('speed_est','Estimated speed · m/s',0,300,100,1),
        ('azimuth','Look from nose · °',0,180,30,1),('depression','Below horizon · °',0,90,30,1),
        ('offset','Closest slant range · m',2,300,15,1),('mm','Displacement · mm',.1,30,4,.05),
        ('rate','Cycles / min',5,40,16,1),('static','Stationary amplitude',0,3,.5,.1),
        ('orbit','Aircraft height · km',1,15,5,1),('rough','Surface spread · m',.2,8,1,.1),
        ('extra','Path delay · ns',0,50,10,1),('correction','Correction · ns',0,50,10,1),
        ('depth','Layer depth · m',.2,10,2,.1),('eps','Relative permittivity',1,25,4,.1),
        ('assumed','Estimated permittivity',1,25,4,.1),('attenuation','Loss · dB/m',0,8,1,.1),
        ('ap','Aperture length · m',.5,12,8,.1),('samples','Aperture positions',4,128,64,1),
        ('gap','Second offset · m',0,5,1,.05),('tau','Canopy optical depth',0,3,.4,.05),
        ('looks','Independent looks',1,128,32,1),('baseline','Baseline · km',1,30,6,1),
        ('east','East · km',-15,15,2,1),('north','North · km',1,15,4,1),
        ('other','Sensor B σ · m',1,100,5,1),('distance','Near range · m',2,40,16,.1),
        ('second','Second speed · m/s',-25,25,-4,.5),('ramp','Ramp length · µs',20,100,40,1),
        ('binindex','Fourier bin',0,63,23,1),('keep','Retained bins',1,65,4,1),
        ('cell3','Delay cell',0,63,23,1),('channel','Receiver',0,7,2,1),('p3','Pulse',0,15,3,1),
        ('width2','B duration · µs',.5,20,6,.5),('ratio','Power ratio',.01,100,2,.01),
        ('pulses2','Integrated pulses',1,32,8,1)]:
        param(key,title,lo,hi,initial,step)
    choice('remove','Subtract static echo',['On','Off'])
    choice('distribution','Random variable',['Gaussian voltage','Rayleigh magnitude','Exponential power'])
    choice('slice3','Slice through selection',['Delay × pulse','Delay × receiver','Pulse × receiver','Doppler × angle'])
    choice('balance','Control',['Equal peak','Equal energy','Equal duration','Equal span and duration'])
    choice('stage2','Inspect',['Raw I/Q','Quantized','Correlation','Doppler FFT','Threshold'])
    choice('win2','Weighting',['Hann','Rectangular','Blackman'])
    choice('bypass','Bypass',['None','ADC quantizer','Matched filter','Doppler window'])
    choice('camera','Camera',['Stationary','Follow pulse'])
    choice('taper','Array weights',['Uniform','Hann'])
    choice('fluctuation','Scattering power',['Constant','One draw per dwell','One draw per pulse'])


def aperture(d):
    pos=np.linspace(-d['ap']/2,d['ap']/2,d['samples'])
    x=np.linspace(-4,4,161)
    y=np.linspace(28,32,65)
    phase=4*pi*d['f']/.3
    R=np.hypot(x[None,:]-pos[:,None],30)
    z=np.zeros((len(y),len(x)),complex)
    raw=np.zeros(len(x),complex)
    for tx in (-d['gap']/2,d['gap']/2):
        actual=np.hypot(pos-tx,30)
        raw+=np.mean(np.sinc((R-actual[:,None])*d['B']/150)*np.exp(-1j*phase*actual[:,None]),axis=0)
        for j,place in enumerate(pos):
            delta=np.hypot(x-place,y[:,None])-actual[j]
            z+=np.sinc(delta*d['B']/150)*np.exp(1j*phase*delta)/len(pos)
    return x,y,abs(z),abs(raw)


def virtual_cube(d):
    a,p,k=np.indices((8,16,64))
    phase=a*d['spacing']*np.sin(np.radians(d['steer']))+3*p/16
    rng=np.random.default_rng(d['seed'])
    return (np.sinc((k-23)/2)*np.exp(2j*pi*phase)
            +.65*np.sinc((k-44)/2)*np.exp(2j*pi*(-.2*a-4*p/16))
            +.025*(rng.normal(size=k.shape)+1j*rng.normal(size=k.shape)))


def auto_map(d):
    f=d['f']; T=d['ramp']*1e-6; b=d['B']*1e6
    rng=np.random.default_rng(d['seed'])
    n,m=64,768
    data=(rng.normal(size=(n,m))+1j*rng.normal(size=(n,m)))*10**(-d['snr']/20)/np.sqrt(2)
    for r,v in [(d['distance'],d['v']),(d['distance']+d['gap'],d['second'])]:
        fd=2*v*f/.3
        data+=np.exp(2j*pi*((r*b/150e6-fd*T)*np.arange(m)/m+fd*T*np.arange(n)[:,None]))
    image=np.fft.fftshift(np.fft.fft2(data*np.outer(np.hanning(n),np.hanning(m))),axes=0)
    return np.arange(m//2)*150e6/b,np.fft.fftshift(np.fft.fftfreq(n,T))*.15/f,abs(image[:,:m//2])/(n*m/4)


def simulate(lab,d):
    from labs import wave,db,folded
    from radar import Scenario, Simulation, kernel, lab_scene
    plots=[]
    def line(title,x,y,*series):
        plots.append(('line',title,x,y,series))
    def grid(title,xlabel,ylabel,x,y,z):
        plots.append(('image',title,xlabel,ylabel,(x,y,z)))
    rng=np.random.default_rng(d.get('seed',42))
    f=d.get('f',3); lam=.3/f
    v=d.get('v',0); n=d.get('trials',1000)
    noise=10**(-d.get('snr',10)/20)
    b=d.get('B',1); r=d.get('R',0)
    if lab=='ownship':
        x=np.arange(181)
        projection=np.cos(np.radians(x))*np.cos(np.radians(d['depression']))
        raw=projection*d['speed_air']
        estimate=projection*d['speed_est']
        i=int(d['azimuth'])
        line('Fixed ground in the aircraft frame','Look from nose · °','Closure · m/s',
            ('Measured',x,raw),('Selected',[i],[raw[i]]))
        line('After subtracting predicted motion','Look from nose · °','Residual · m/s',
            ('Corrected',x,raw-estimate),('Selected',[i],[raw[i]-estimate[i]]))
        out=f"Raw {raw[i]:+.2f} m/s   •   Doppler {2*raw[i]/lam:+.1f} Hz   •   Corrected {raw[i]-estimate[i]:+.2f} m/s"
    elif lab=='rail':
        t=np.linspace(-8,8,501)
        distance=np.hypot(d['offset'],v*t)
        closing=-v**2*t/distance
        line('Constant track speed','Time from crossing · s','Slant distance · m',('Distance',t,distance))
        line('Projection onto line of sight','Time · s','m/s',('Closing',t,closing),('Track speed',t,np.full_like(t,abs(v))))
        out=f"Closest {d['offset']} m   •   Speed at crossing {abs(v):g} m/s   •   Radial speed there 0 m/s"
    elif lab=='breath':
        t=np.arange(800)/40
        x=d['mm']*np.sin(2*pi*t*d['rate']/60)
        z=np.exp(4j*pi*x/(lam*1000))+d['static']+noise*(rng.normal(size=len(t))+1j*rng.normal(size=len(t)))/np.sqrt(2)
        if d['remove']=='On':z-=d['static']
        q=np.unwrap(np.angle(z))
        estimated=(q-q[0])*lam*1000/(4*pi)
        line('Wrapped complex phase','Seconds','Radians',('Phase',t,np.angle(z)))
        line('Relative displacement','Seconds','mm',('Truth',t,x),('Recovered',t,estimated))
        out=f"Half wavelength {lam*500:.2f} mm   •   RMS error {np.mean((estimated-x)**2)**.5:.2f} mm"
    elif lab=='altimeter':
        u=np.linspace(-25,60,851)
        s=d['rough']
        y=np.clip(.5+.5*np.tanh((u-d['extra']*.15)/s),0,1)*np.exp(-np.maximum(0,u-d['extra']*.15)/55)+rng.normal(0,.018,len(u))
        edge=u[np.argmax(y>y.max()/2)]
        peak=u[y.argmax()]
        line('Echo around predicted arrival','Excess path / 2 · m','Power',('Return',u,y),('Half peak',u,np.full_like(u,y.max()/2)),('Edge',[edge]*2,[0,1]))
        out=f"Nominal delay {d['orbit']/150:.4f} ms   •   Corrected edge error {edge-d['correction']*.15:.2f} m   •   Peak error {peak-d['correction']*.15:.2f} m"
    elif lab=='soil':
        tau=d['depth']*np.sqrt(d['eps'])/.15
        x=np.linspace(0,max(4*tau,2500/b),3000)
        amp=10**(-2*d['depth']*d['attenuation']/20)
        line('Isolated interface return','Time · ns','Relative magnitude',('Echo',x,amp*abs(np.sinc((x-tau)*b/1000))),('Ideal arrival',[tau,tau],[0,1]))
        out=f"Delay {tau:.2f} ns   •   Air estimate {tau*.15:.2f} m   •   Corrected {tau*.15/np.sqrt(d['assumed']):.2f} m   •   Loss {2*d['depth']*d['attenuation']:.1f} dB"
    elif lab=='sar':
        x,y,z,raw=aperture(d)
        line('Broadside cut','Along track · m','Magnitude',('Focused',x,z[len(y)//2]),('Unfocused',x,raw))
        grid('Backprojection · normalized','Along track · m','Ground range · m',x,y,z/max(1e-9,z.max()))
        out=f"Nominal cross-range {lam*30/(2*d['ap']):.2f} m   •   Sample pitch {d['ap']/(d['samples']-1):.3f} m   •   Range cell {150/b:.2f} m"
    elif lab=='crop':
        x=np.linspace(0,3,301)
        soil=((np.sqrt(d['eps'])-1)/(np.sqrt(d['eps'])+1))**2
        trans=np.exp(-2*x)
        co=soil*trans*np.cos(np.radians(d['pol']))**2+.08*(1-trans)
        cross=.005*soil*trans+.045*(1-trans)
        i=round(100*d['tau'])
        line('Illustrative canopy mixture','Optical depth','Relative power',('Co',x,co),('Cross',x,cross),('Selected',[x[i]]*2,[0,max(co.max(),cross.max())]))
        out=f"Transmission {trans[i]:.1%}   •   Co {co[i]:.3f}   •   Cross {cross[i]:.3f}   •   Cross / co {cross[i]/max(co[i],1e-10):.2f}"
    elif lab=='weather':
        count=d['n']; pr=d['prf']*1000
        x=np.fft.fftshift(np.fft.fftfreq(count,1/pr))*lam/2
        speeds=rng.normal(v,d['spread'],(d['looks'],48,1))
        ph=rng.random(speeds.shape)
        y=np.exp(2j*pi*(2*speeds/lam*np.arange(count)/pr+ph)).sum(axis=1)
        p=abs(np.fft.fftshift(np.fft.fft(y*np.hanning(count)),axes=1))**2
        acc=np.cumsum(p,0); acc/=acc.sum(axis=1,keepdims=True)
        means=acc@x
        std=np.sqrt(acc[-1]@(x-means[-1])**2)
        line('Velocity distribution','Closing · m/s','Power fraction',('Average',x,acc[-1]))
        line('Moment convergence','Independent looks','m/s',('Mean',np.arange(1,len(p)+1),means),('Population',[1,len(p)],[v,v]))
        out=f"Peak {x[acc[-1].argmax()]:.2f} m/s   •   Mean {means[-1]:.2f} m/s   •   Width {std:.2f} m/s   •   Interval ±{pr*lam/4:.2f}"
    elif lab=='bistatic':
        x,y=d['east'],d['north']; base=d['baseline']
        theta=np.linspace(0,2*pi,401)
        rows=[];times=[]
        for j,dx in enumerate([base,-base]):
            a=(np.hypot(x,y)+np.hypot(x-dx,y))/2
            times.append((2*a-base)/.3)
            rows.append((f'RX {j+1}',dx/2+a*np.cos(theta),np.sqrt(a*a-base*base/4)*np.sin(theta)))
        line('Constant excess delay','East · km','North · km',*rows,('Object',[x],[y]),('Stations',[-base,0,base],[0,0,0]))
        out=f"Excess delays {times[0]:.2f} and {times[1]:.2f} µs   •   Mirror at ({x}, { -y}) km"
    elif lab=='fusion':
        a=rng.normal(0,d['sigma'],n); b2=rng.normal(d['bias'],d['other'],n)
        weight=d['sigma']**2/(d['sigma']**2+d['other']**2)
        est=a*(1-weight)+b2*weight
        series=[]
        for name,samples in [('A',a),('B',b2),('Fused',est)]:
            y,x=np.histogram(samples,80,density=True)
            series.append((name,x[:-1],y))
        line('Error distributions','Error · m','Density',*series)
        out=f"B weight {weight:.1%}   •   Predicted σ {np.sqrt(weight)*d['other']:.2f} m   •   RMS fused {np.mean(est**2)**.5:.2f} m   •   Equal {np.mean(((a+b2)/2)**2)**.5:.2f} m"
    elif lab=='auto':
        x,y,z=auto_map(d)
        stop=min(len(x),max(10,np.searchsorted(x,d['distance']+d['gap']+5)))
        line('Peak over velocities','Indicated range · m','dB',('Peak',x[:stop],db(z.max(axis=0)[:stop])))
        grid('Range and velocity • normalized','Indicated range · m','Closing · m/s',x[:stop],y,z[:,:stop]/z.max())
        out=f"Gap {d['gap']:g} m   •   Range bin {150/b:.3f} m   •   Speed bin {y[1]-y[0]:.2f} m/s   •   Interval ±{-y[0]:.2f} m/s"
    elif lab=='fft':
        t=np.arange(128)/d['adc']
        y=np.cos(2*pi*t*d['tone'])
        levels=2**d['bits']-1
        y=np.round((y+1)*levels/2)*2/levels-1
        if d['window']=='Hann':y*=np.hanning(128)
        X=np.fft.rfft(y)
        idx=np.argsort(-abs(X))[:d['keep']]
        rx=np.zeros_like(X);rx[idx]=X[idx]
        reconstructed=np.fft.irfft(rx)
        phasors=np.cumsum(y*np.exp(-2j*pi*d['binindex']*np.arange(128)/128))
        line('Cumulative Fourier vector','Real','Imaginary',('Path',phasors.real,phasors.imag))
        line('Inverse FFT','Time · µs','Amplitude',('Input',t,y),('Retained',t,reconstructed))
        out=f"Bin {d['binindex']*d['adc']/128:.3f} MHz   •   Sum magnitude {abs(phasors[-1]):.2f}   •   RMS {np.mean((reconstructed-y)**2)**.5:.4f}"
    elif lab=='stats':
        name=d['distribution']
        z=(rng.normal(size=n)+1j*rng.normal(size=n))/np.sqrt(2)
        values=[z.real,abs(z),abs(z)**2][['Gaussian voltage','Rayleigh magnitude','Exponential power'].index(name)]
        hist,x=np.histogram(values,60,density=True)
        line(name,'Sample value','Density',('PDF',x[:-1],hist))
        line('Empirical cumulative distribution','Sample value','Probability',('CDF',np.sort(values),np.arange(1,n+1)/n))
        out=f"Mean {values.mean():.4f}   •   Variance {values.var():.4f}   •   P(X > {d['cut']}) {np.mean(values>d['cut']):.4f}"
    elif lab=='fluctuate':
        m=d['pulses2']
        shape={'Constant':None,'One draw per pulse':(n,m),'One draw per dwell':(n,1)}[d['fluctuation']]
        power=1 if shape is None else rng.exponential(1,shape)
        z=(rng.normal(size=(n,m))+1j*rng.normal(size=(n,m)))/np.sqrt(2)
        output=abs(np.sqrt(power)/noise+z)**2
        count=np.unique(np.geomspace(10,n,90).astype(int))
        rate=np.cumsum(output.mean(1)>d['cut'])[count-1]/count
        conf=1.96*np.sqrt(rate*(1-rate)/count)
        line('Trial convergence','Trials','Probability',('Pd',count,rate),('Upper',count,np.minimum(1,rate+conf)),('Lower',count,np.maximum(0,rate-conf)))
        out=f"Pd {rate[-1]:.3f}   •   Approx. 95% half-width {conf[-1]:.4f}   •   Pfa {np.mean((abs(z)**2).mean(1)>d['cut']):.4f}"
    elif lab=='volume':
        z=virtual_cube(d)
        a,p,k=d['channel'],d['p3'],d['cell3']
        spec=abs(np.fft.fftshift(np.fft.fft2(z[:,:,k],s=(32,64))))
        plots.append(('cube','Drag cube','Delay','Pulse',(z,a,p,k)))
        names=['Delay × pulse','Delay × receiver','Pulse × receiver','Doppler × angle']
        j=names.index(d['slice3'])
        data=abs([z[a],z[:,p],z[:,:,k],spec][j])
        x,y=names[j].split(' × ')
        grid('Magnitude • normalized',x+' index',y+' index',np.arange(data.shape[1]),np.arange(data.shape[0]),data/data.max())
        out=f"8 × 16 × 64 samples   •   I {z[a,p,k].real:+.3f}   Q {z[a,p,k].imag:+.3f}   •   Phase {np.angle(z[a,p,k]):.3f} rad"
    elif lab=='paired':
        dt=.025
        t=np.arange(1600)*dt
        noisevec=noise*(rng.normal(size=len(t))+1j*rng.normal(size=len(t)))/np.sqrt(2)
        summary=[]
        for key in ['a','b']:
            length=d['width'] if key=='a' or d['balance'] in ('Equal duration','Equal span and duration') else d['width2']
            N=round(length/dt)
            amp=1
            signal=wave(d[key],np.arange(N)/N,min(b,12)*length)
            if d['balance']=='Equal energy':amp=np.sqrt(d['width']/(dt*np.vdot(signal,signal).real))
            raw=noisevec.copy()
            raw[200:200+N]+=signal*amp
            raw[480:480+N]+=.3*signal*amp
            y=abs(np.correlate(raw,signal,'valid'))/N
            line(d[key]+' • sampled correlator','Delay · µs','Amplitude',(key.upper(),t[:len(y)],y))
            summary.append(f"{key.upper()} E {np.sum(abs(signal*amp)**2)*dt:.2f}   peak {max(abs(signal*amp)):.2f}")
        out='   •   '.join(summary)+f"   •   Sweep span {min(b,12):g} MHz max"
    elif lab=='bench':
        s=lab_scene(d)
        src=Simulation(s)
        full=abs(src.raw).max()
        lv=2**(d['bits']-1)-1
        z=src.raw/full
        q=(np.round(z.real*lv)+1j*np.round(z.imag*lv))*full/lv
        if d['bypass']=='ADC quantizer':q=src.raw
        compressed=q if d['bypass']=='Matched filter' else np.fft.ifft(np.fft.fft(q)*kernel(s)[2])
        win={'Hann':np.hanning,'Blackman':np.blackman,'Rectangular':np.ones}[d['win2']](32)
        if d['bypass']=='Doppler window':win=np.ones(32)
        rd=db(np.fft.fftshift(np.fft.fft(compressed*win[:,None],axis=0),axes=0)/win.sum())
        name=d['stage2']; i=d['cell']
        if name in ('Raw I/Q','Quantized','Correlation'):
            values={'Raw I/Q':src.raw,'Quantized':q,'Correlation':compressed}[name][0,:800]
            line(name,'Sample','Voltage · √mW',('I',np.arange(800),values.real),('Q',np.arange(800),values.imag))
        elif name=='Doppler FFT':
            line(name,'Velocity · m/s','dBm',('Cell',np.arange(-16,16)*s.vmax/16,rd[:,i]))
        else:
            line(name,'Cell','dBm',('Power',np.arange(800),rd[:,:800].max(0)),('Threshold',[0,799],[s.threshold]*2))
        out=f"Cell {i}   •   Peak {rd[:,i].max():.2f} dBm   •   Above threshold {np.sum(rd[:,:800].max(0)>s.threshold)} cells"
    elif lab=='math':
        t=np.linspace(0,2*pi,200); a=np.radians(d['angle'])
        line('Complex unit circle','Real','Imaginary',('Circle',np.cos(t),np.sin(t)),('Phasor',[0,np.cos(a)],[0,np.sin(a)]))
        x=np.geomspace(.01,100,500)
        line('Power conversion','Ratio','dB',('Decibels',x,10*np.log10(x)),('Selected',[d['ratio']],[10*np.log10(d['ratio'])]))
        out=f"Power {10*np.log10(d['ratio']):.3f} dB   •   Amplitude ratio {np.sqrt(d['ratio']):.3f}   •   I {np.cos(a):.3f} Q {np.sin(a):.3f}"
    elif lab=='phasefold':
        x=np.linspace(0,40,1001); period=lam*500
        line('Repeated phase','Displacement · mm','Radians',('Wrapped',x,np.angle(np.exp(2j*pi*x/period))),('Selected',[d['mm']]*2,[-pi,pi]))
        out=f"Repeats every {period:.3f} mm   •   Remainder {d['mm']%period:.3f} mm"
    elif lab=='precision':
        ru,vm,ra,va=folded(r,v,d['prf'],f)
        x=np.linspace(0,max(ru*2,r*1.1),1001)
        line('Range folds','True km','Reported km',('Folded',x,x%ru),('Selected',[r]*2,[0,ra]))
        x=np.linspace(-max(2*vm,abs(v)),max(2*vm,abs(v)),1001)
        line('Velocity folds','True m/s','Reported m/s',('Folded',x,(x+vm)%(2*vm)-vm),('Selected',[v]*2,[0,va]))
        out=f"Rᵤ = 150 / {d['prf']:g} = {ru:.3f} km   •   vmax = 75 × {d['prf']:g} / {f:g} = {vm:.2f} m/s   •   Reports {ra:.2f} km, {va:.2f} m/s"
    elif lab=='coupling':
        speed=np.linspace(-500,500,501)
        scale=.15*d['sweep']/b
        fd=2*v/lam
        beat=r*1000/scale
        line('Signed beat','Speed · m/s','kHz',('Up',speed,(beat-2*speed/lam)/1000),('Down',speed,(-beat-2*speed/lam)/1000))
        line('Inferred distance error','Speed · m/s','m',('One slope',speed,-2*speed/lam*scale),('Paired',speed,speed*0),('Selected',[v],[ -fd*scale]))
        out=f"Up {(beat-fd)/1000:.3f} kHz   •   Down {(-beat-fd)/1000:.3f} kHz   •   Single offset {-fd*scale:.3f} m   •   Paired {r*1000:g} m"
    elif lab=='propagate':
        delay=r/.15; t=d['path']; pri=1000/d['prf']
        plots.append(('train','Pulse fronts','km','km',(r,t,pri,d['camera'])))
        x=np.linspace(0,max(t,delay+pri),501)
        line('Timing of transmissions','Elapsed · µs','Distance · km',*[(f'TX {i+1}',x,np.maximum(0,np.minimum(x-i*pri,delay-x+i*pri)*.3)) for i in range(min(5,int(t/pri)+1))])
        out=f"Pulse {int(t/pri)+1}   •   First echo {delay:.3f} µs   •   λ {lam*100:.2f} cm   •   Elapsed {t:.1f} µs"
    elif lab in ('samplearray','taper'):
        x=np.linspace(-90,90,1441)
        u=d['spacing']*(np.sin(np.radians(x))-np.sin(np.radians(d['steer'])))
        w=np.hanning(d['elements']+2)[1:-1] if d.get('taper')=='Hann' else np.ones(d['elements'])
        pattern=abs(w@np.exp(2j*pi*np.outer(np.arange(len(w)),u)))/sum(w)
        line('Array response','Angle · °','dB',('Gain',x,np.maximum(-65,db(pattern))))
        out=f"Inter-element phase {360*d['spacing']*np.sin(np.radians(d['steer'])):.2f}°   •   Effective elements {sum(w)**2/sum(w*w):.2f}"
    elif lab=='replay':
        from recordings import replay
        return replay(d)
    else:
        raise KeyError(lab)
    return out,plots





