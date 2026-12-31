from scipy.io import wavfile
from scipy import signal
import numpy as np
from pathlib import Path
sr=48000
def clip(name):
    fs,a=wavfile.read(next(Path('audio').glob('*'+name+'*.wav')))
    assert fs==sr
    return a.astype(float)/32768
def db(x):return 10**(x/20)
score,park,wind,pour,tea=map(clip,["9075ad","cc228","404e72","e53b1f","e4005b"])
def level(points):
    t,y=zip(*points)
    return np.interp(np.arange(len(score))/sr,t,y)[:,None]
def place(a,start,stop,at,gain,fade=.1):
    x=a[int(sr*start):int(sr*stop)].copy()
    w=np.minimum(1,np.arange(len(x))/(sr*fade))[:,None]
    x*=w*w[::-1]
    j=round(sr*at)
    mix[j:j+len(x)]+=x*db(gain)
mix=score*level([(0,1.02),(5,1),(7.2,1.32),(9.5,1.34),(12,.94),(15,1),(18,1),(20,1.18),(23,1.1),(25,.97)])
air=signal.sosfilt(signal.butter(2,100,'high',fs=sr,output='sos'),wind,axis=0)
mix+=air*db(24)*level([(0,.4),(2,.6),(3,1.45),(4.6,1.25),(6,.7),(9,.4),(10.5,1.4),(13,1.1),(15,.42),(18,.32),(20,.57),(23,.85),(25,0)])
place(park,0,4.7,0,10,.36)
place(park,6.85,9.7,4.8,6,.45)
place(park,.3,3.65,10,9,.25)
place(park,4,5.7,13.45,8,.2)
place(tea,0,3.2,14.91,-2,.2)
place(pour,0,2,15.16,11,.03)
place(park,4.3,6.4,17,8,.16)
place(park,19.8,22.2,19.6,13,.29)
place(park,2.2,5.2,22,7,.42)
mix*=level([(0,0),(.08,1),(24.2,1),(24.95,0)])
print('max and rms',np.max(abs(mix)),np.std(mix))
mix*=min(1.65,.88/np.max(abs(mix)))
wavfile.write('work/mix.wav',sr,(mix*32767).astype(np.int16))
