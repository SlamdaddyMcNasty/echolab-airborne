"""Portable CSV capture and replay for the range receiver."""
import csv
import numpy as np
from radar import Simulation, airborne_scene

HEADER=['time_s','true_range_km','measured_range_km','speed_mps']
def capture(path):
    m=Simulation(airborne_scene())
    with open(path,'w',encoding='utf-8',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(HEADER)
        for tick in range(300):
            for time,angle,r,speed,power,limit,name,track in reversed(m.history):
                if abs(time-m.t)>.001:break
                if name:
                    target=next(o for o in m.s.targets if o.name==name)
                    writer.writerow([time,round(m.s.measure(target,time)[0],6),round(r,6),round(speed,2)])
            m.step()

def read_trace(path):
    with open(path,encoding='utf-8-sig',newline='') as stream:
        rows=csv.reader(stream)
        if next(rows,None)!=HEADER:raise ValueError('Expected '+','.join(HEADER))
        data=[]
        for row in rows:
            if len(row)!=4 or len(data)>=5000:raise ValueError('Use four columns and at most 5000 rows.')
            data.append([float(v) for v in row])
    if len(data)<2 or not np.isfinite(data).all() or np.any(np.diff(np.array(data)[:,0])<0):
        raise ValueError('At least two finite samples in time order are required.')
    return data

def replay(d):
    data=np.array(d.get('_trace',DEFAULT_TRACE))
    count=1+round((d['frame']-1)*(len(data)-1)/58)
    t,real,reported,speed=data[:count].T
    error=(reported-real)*1000
    return (f"{d.get('_source','Simulated scan')}   •   {count}/{len(data)}   •   {t[-1]:.2f} s   •   RMS {np.mean(error**2)**.5:.2f} m",
       [('line','Range samples','Time · s','km',[('Reference',t,real),('Measured',t,reported)]),
        ('line','Range residual','Time · s','m',[('Error',t,error)])])

from pathlib import Path
DEFAULT_TRACE=read_trace(Path(__file__).with_name('examples')/'scan.csv')


