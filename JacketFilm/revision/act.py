from models import *
from scipy.special import softmax
from scipy.spatial.transform import Rotation
import subprocess as sp,sys
from pathlib import Path
# x and y eye line and size of square aligned in the original 300 wide composition
faces=[[(105,96,105),(221,132,94)],[(105,122,158),(222,192,152)],
 [(102,143,149),(235,182,151)],[(111,151,155),(201,189,150)],
 [(93,133,143),(222,159,135)],[(87,168,246)],[],[(148,87,110)],
 [(84,155,171),(239,193,154)],[(106,164,175),(226,190,167)],[(122,124,150),(190,170,152)],[]]
def bounds(i,j):
    x,y,w=faces[i][j]
    x=(x-(1.8 if i%2 else .45))*300/297.75
    y=(y-1.8)*1.007
    return (x-w*.5)/300,(y-w*.44)/(1600/3),w/300,w/(1600/3)
def infer(i,j,params):
    x,y,w,h=bounds(i,j)
    rgb=np.load('../work/%d.npz'%i)['rgb']
    index=lambda start,size,n:np.clip(((np.arange(256)+.5)/256*size*n+start*n).astype(int),0,n-1)
    inp=rgb[index(y,h,1536)[:,None],index(x,w,864)].transpose(2,0,1)[None]/255.
    pitch,yaw,roll,t,exp,scale,kp=motion(inp)
    feat=app(inp)[0]
    angles=[float((softmax(d)@np.arange(66))[0]*3-97.5) for d in (pitch,yaw,roll)]
    def pose(da):
        R=Rotation.from_euler('xyz',np.add(angles,da),degrees=True).as_matrix().T
        pts=(kp.reshape(1,21,3)@R+exp.reshape(1,21,3))*scale
        pts[:,:,:2]+=t[:,None,:2]
        return pts
    src=pose([0]*3)
    def eyeclose(a):
        return eye(np.r_[src.ravel(),.34,.34,a][None])[0].reshape(1,21,3)
    close=eyeclose(0)-eyeclose(.34)
    for pitch,yaw,roll,blink in params:
        dst=pose([pitch,yaw,roll])+close*blink
        delta=stitch(np.r_[src.ravel(),dst.ravel()][None])[0]
        dst+=delta[:,:63].reshape(1,21,3)
        dst[:,:,:2]+=delta[:,None,63:]
        f=spade(feat,src,dst)[0]
        yield np.clip(f[0].transpose(1,2,0)*255,0,255).astype('u1')
if __name__=='__main__':
    start=time.time()
    for i,j in [(3,1),(4,0),(5,0)]:
        for k,f in enumerate(infer(i,j,[(0,0,0,0),(4,-6,3,0),(2,1,1,1)])):
            print(i,j,k,f.shape,time.time()-start,flush=True)
            Path('trial.raw').open('ab').write(f.tobytes())
