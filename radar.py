"""Monostatic pulse-Doppler teaching model. SI units except scene distances (km)."""
from dataclasses import dataclass, field, asdict
from math import *
import json
import numpy as np

C = 300_000_000
FS = 12_000_000
DR = C / (2*FS) / 1000
BINS = 800
PULSES = 32
DT = .1


@dataclass
class Target:
    name: str
    east: float
    north: float
    altitude: float
    speed: float
    heading: float
    rcs: float

    def position(self, t):
        d = t*self.speed/1000
        return self.east+d*sin(radians(self.heading)), self.north+d*cos(radians(self.heading)), self.altitude

    def geometry(self, t):
        x,y,z = self.position(t)
        r = max(.001, hypot(x,y,z))
        vr = self.speed*(x*sin(radians(self.heading))+y*cos(radians(self.heading)))/r
        return r, degrees(atan2(x,y))%360, degrees(asin(z/r)), vr


@dataclass
class Scenario:
    flight_height: float = 0
    flight_speed: float = 0
    course: float = 90
    waveform: str = "LFM chirp"
    width: float = 2
    bandwidth: float = 6
    prf: float = 8000
    carrier: float = 3
    rpm: float = 6
    beam: float = 16
    tilt: float = 10
    vertical: float = 30
    power: float = 1000
    gain: float = 28
    loss: float = 6
    noise: float = -98
    clutter: float = -102
    threshold: float = -94
    adaptive: bool = False
    margin: float = 15
    terrain: bool = True
    seed: int = 42
    targets: list = field(default_factory=lambda: [
        Target("T01", -5, 4, 1.4, 75, 125, 8),
        Target("T02", 2, 3, .9, 48, 210, 3),
        Target("T03", 6, -1.9, 1.8, 95, 335, 12),
        Target("T04", -2.6, -3.8, .7, 55, 65, 5)])

    @property
    def resolution(self):
        return 150/self.bandwidth if self.waveform == "LFM chirp" else 150*self.width

    @property
    def wavelength(self):
        return .3/self.carrier

    def platform(self,t):
        distance=t*self.flight_speed/1000
        return distance*sin(radians(self.course)),distance*cos(radians(self.course)),self.flight_height

    def relative(self,obj,t):
        return tuple(x-y for x,y in zip(obj.position(t),self.platform(t)))

    def measure(self,obj,t):
        x,y,z=self.relative(obj,t)
        vx,vy,_=self.platform(1000)
        r=max(.001,hypot(x,y,z))
        rate=((obj.speed*sin(radians(obj.heading))-vx)*x+(obj.speed*cos(radians(obj.heading))-vy)*y)/r
        return r,degrees(atan2(x,y))%360,degrees(asin(z/r)),rate

    @property
    def vmax(self):
        return self.wavelength*self.prf/4

    def pulse(self):
        n = round(self.width*1e-6*FS)
        u = (np.arange(n) - (n-1)/2)/FS
        k = self.bandwidth*1e12/self.width if self.waveform == "LFM chirp" else 0
        return np.exp(1j*pi*k*u*u)

    def dump(self):
        return json.dumps(dict(version=1, scenario=asdict(self)), indent=2, allow_nan=False)

    @classmethod
    def load(cls, data):
        doc = json.loads(data)
        if doc["version"] != 1:
            raise ValueError("Unsupported scenario version")
        d = doc["scenario"]
        d["targets"] = [Target(**x) for x in d["targets"]]
        return cls(**d)


def received(s, r, rcs):
    return 10*log10(1000*s.power*s.wavelength**2*rcs/((4*pi)**3*(1000*r)**4))+2*s.gain-s.loss


def obscured(s,x,y,z,t=0):
    ox,oy,h=s.platform(t)
    if not s.terrain or x==ox:return False
    u=(4-ox)/(x-ox)
    return 0<u<1 and abs(oy+u*(y-oy))<=2 and h+u*(z-h)<.85


def kernel(s):
    p = s.pulse()
    return p, np.fft.fft(p,1024), np.conj(np.fft.fft(p,1024))/len(p)


def process(raw, filt):
    compressed = np.fft.ifft(np.fft.fft(raw,1024)*filt)[:,:BINS]
    window = np.hanning(PULSES)
    rd = np.fft.fftshift(np.fft.fft(compressed*window[:,None],axis=0),axes=0)/window.sum()
    return 20*np.log10(np.maximum(1e-10,abs(rd)))


def limits(profile,s):
    if not s.adaptive:
        return np.full(BINS,float(s.threshold))
    weights = np.ones(41)
    weights[16:25] = 0
    local = np.convolve(np.pad(10**(profile/10),20,mode="edge"),weights/32,"valid")
    return 10*np.log10(local)+s.margin


def peaks(profile, limit, gap):
    idx = np.where((profile>limit)&(profile>=np.roll(profile,1))&(profile>np.roll(profile,-1)))[0]
    found = []
    for i in idx[np.argsort(-profile[idx])]:
        if i and all(abs(i-j)>=gap for j in found):
            found.append(int(i))
        if len(found)==32:
            break
    return found


class Simulation:
    def __init__(self,s,start=0):
        self.s = s
        self.tick = start-1
        self.history = []
        self.tracks = {}
        self.counter = self.false = self.hits = self.opportunities = 0
        self.error = self.links = self.same = 0
        self.previous = {}
        self.step()

    def step(self):
        self.tick += 1
        s = self.s
        t = self.t = self.tick*DT
        az = self.az = (34+t*6*s.rpm)%360
        rng = np.random.default_rng([s.seed,self.tick])
        p,tx,filt = kernel(s)
        tau = np.arange(PULSES)/s.prf
        echoes = np.zeros((PULSES,1024),complex)
        truth = {}
        self.state = {}
        for obj in s.targets:
            r,a,e,v = s.measure(obj,t)
            delta = (a-az+180)%360-180
            self.state[obj.name] = "Outside" if r>=10 else "Masked" if obscured(s,*obj.position(t),t) else "Idle"
            if self.state[obj.name] != "Idle" or abs(delta)>s.beam/2 or abs(e-s.tilt)>s.vertical/2:
                continue
            self.state[obj.name] = "In beam"
            attenuation = 24*((delta/s.beam)**2+((e-s.tilt)/s.vertical)**2)
            power = received(s,r,obj.rcs)-attenuation
            i = min(BINS-1,round(r/DR))
            echoes[:,i] += 10**(power/20)*np.exp(-4j*pi*(r*1000+v*tau)/s.wavelength)
            truth[obj.name] = (r,a)
        # Stationary speckle persists in each azimuth sector.
        static = np.random.default_rng([s.seed,round(az/5)%72,91])
        clutter = (static.normal(size=BINS)+1j*static.normal(size=BINS))/sqrt(2)
        # Stationary surface returns acquire the projected velocity of the aircraft.
        ranges=np.arange(BINS)*DR
        horizontal=np.sqrt(np.maximum(0,ranges**2-s.flight_height**2))
        projection=s.flight_speed*cos(radians(az-s.course))*horizontal/np.maximum(ranges,DR)
        phase=np.exp(4j*pi*tau[:,None]*projection/s.wavelength) if s.flight_speed else 1
        echoes[:,:BINS] += phase*(ranges>=s.flight_height)*clutter*10**(s.clutter/20)/(1+np.arange(BINS)/90)**2
        noise = (rng.normal(size=echoes.shape)+1j*rng.normal(size=echoes.shape))*10**(s.noise/20)/sqrt(2)
        self.raw = np.fft.ifft(np.fft.fft(echoes)*tx)+noise
        self.rd = process(self.raw,filt)
        self.profile = self.rd.max(axis=0)
        self.limit = limits(self.profile,s)
        gap = max(2,ceil(s.resolution/(1000*DR)))
        self.indices = peaks(self.profile,self.limit,gap)
        self.opportunities += len(truth)
        self.matched = {}
        self.tracks = {k:v for k,v in self.tracks.items() if t-v[2] < 1.6*60/s.rpm}
        available = set(self.tracks)
        for i in self.indices:
            r = i*DR
            vr = (self.rd[:,i].argmax()-PULSES//2)*2*s.vmax/PULSES
            name = min(truth,key=lambda k:abs(truth[k][0]-r),default=None)
            if name and abs(truth[name][0]-r)<=gap*DR:
                real,angle = truth.pop(name)
                self.matched[i] = name
                self.state[name] = "Detected"
                self.hits += 1
                self.error += (r-real)**2 + 2*r*real*(1-cos(radians(az-angle)))
            else:
                self.false += 1
                name = ""
            # Slant-plane alpha-beta tracker. No truth input to association.
            pos = complex(sin(radians(az)),cos(radians(az)))*r
            best = None
            dist = inf
            for k in sorted(available):
                x,v,last,count = self.tracks[k]
                dt = t-last
                d = abs(pos-x-v*dt)
                if d < dist and d < .1+r*sin(radians(s.beam/2))+.15*dt:
                    best,dist = k,d
            if best is None:
                self.counter += 1
                best = self.counter
                self.tracks[best] = pos,0j,t,1
            else:
                available.remove(best)
                x,v,last,count = self.tracks[best]
                dt = t-last
                pred = x+v*dt
                residual = pos-pred
                v += .08*residual/max(dt,1)
                self.tracks[best] = pred+.55*residual,v,t,count+1
            if name:
                if name in self.previous:
                    self.links += 1
                    self.same += best == self.previous[name]
                self.previous[name] = best
            self.history.append((round(t,1),round(az,2),r,vr,self.profile[i],self.limit[i],name,best))
        if len(self.history)>50000:
            del self.history[:-50000]

def airborne_scene(**options):
    s=Scenario(flight_height=1,flight_speed=100,course=90,tilt=0,**options)
    for target in s.targets:target.altitude+=1
    return s

def lab_scene(values):
    scene=Scenario.load(values['_scene']) if '_scene' in values else airborne_scene(adaptive=True,margin=12)
    for key in ('noise','clutter','seed','margin'):
        if key in values:setattr(scene,key,values[key])
    return scene

