from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
sr,base=wavfile.read('../work/mix.wav')
fxrate,fx=wavfile.read(next(Path('.').glob('music*.wav')))
assert sr==fxrate==48000
mix=base.astype(float)/32768
for at,speed,db,direction in [(.29,100,9.5,1),(6.98,110,10,1),(19.25,92,11,-1)]:
    a=resample_poly(fx.astype(float)/32768,speed,100,axis=0)
    x=np.linspace(-1,1,len(a))
    a*=10**(db/20)
    a*=np.sqrt(1+np.array([-1.,1.])*direction*np.tanh(x[:,None]*2)*.46)
    k=int(at*sr)
    mix[k:k+len(a)]+=a
print(np.max(abs(mix)),np.std(mix))
mix*=.869/np.max(abs(mix))
wavfile.write('soundtrack.wav',sr,(mix*32767).astype(np.int16))
