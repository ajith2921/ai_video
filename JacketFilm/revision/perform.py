import sys,os, time
if len(sys.argv)>1:
    sys.path.insert(0,'../work/lib')
    import openvino as ov
    start=time.time()
    core=ov.Core()
    print(core.available_devices)
    m=core.read_model('models/warping_spade.onnx')
    m.reshape({0:[1,32,16,64,64],1:[1,21,3],2:[1,21,3]})
    engine=core.compile_model(m,sys.argv[1],{'PERFORMANCE_HINT':'LATENCY'})
    print('compiled',time.time()-start)
    import models
    def run(*args):
        return [engine([models.np.ascontiguousarray(a,dtype='f') for a in args])[0]]
    models.spade=run
from act import infer,np,Path
trial='trial.raw'
frame=512*512*3
def name(i,j,k):
    return Path('performances/%d_%d_%d.rgb'%(i,j,k))
if Path(trial).stat().st_size==9*frame:
    raw=Path(trial).read_bytes()
    for z,(i,j) in enumerate([(3,1),(4,0),(5,0)]):
        name(i,j,2).write_bytes(raw[(z*3+2)*frame:(z*3+3)*frame])
# one blink + an intermediate eyelid position, on actors who are not already closing their eyes
for i,j in [(0,1),(1,0),(2,1),(3,1),(4,0),(5,0),(7,0),(9,0),(10,0),(3,0),(4,1),(8,0),(0,0)]:
    start=time.time()
    ks=[a for a in [2,1] if not name(i,j,a).exists()]
    if not ks:continue
    for k,data in zip(ks,infer(i,j,[(.65,0.,0.,k*.51) for k in ks])):
        assert data.shape==(512,512,3) and data.std()>7
        name(i,j,k).write_bytes(data.tobytes())
        print(i,j,k,round(time.time()-start,3),flush=True)
