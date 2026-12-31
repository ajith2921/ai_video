import subprocess as sp, numpy as np, onnxruntime as ort, pathlib
from scipy.ndimage import gaussian_filter
from PIL import Image
P=pathlib.Path
names="walk jacket shiver kiosk cup end".split()
def frames():
    for i,name in enumerate(names):
        path=P('frames')/(name+'.png')
        if not path.exists(): continue
        w,h=Image.open(path).size
        middle=w//2
        for k in range(2):
            crop=(middle-5 if not k else w-middle-5,h,1 if not k else middle+4,0)
            yield i*2+k,path,'crop=%d:%d:%d:%d,'%crop+'scale=864:1536:force_original_aspect_ratio=increase:flags=lanczos,crop=864:1536'
if __name__=='__main__':
    so=ort.SessionOptions()
    so.intra_op_num_threads=5
    model=ort.InferenceSession("work/depth.onnx",so,providers=['CPUExecutionProvider'])
    for i,path,f in frames():
        cache=P('work')/f'{i}.npz'
        if cache.exists() and cache.stat().st_mtime>path.stat().st_mtime:continue
        data=sp.check_output(['ffmpeg','-loglevel','error','-i',str(path),'-vf',f,'-pix_fmt','rgb24','-f','rawvideo','-'])
        rgb=np.frombuffer(data,np.uint8).reshape(1536,864,3)
        x=rgb.reshape(768,2,432,2,3).mean((1,3))/255.
        x=np.pad(x,((1,1),(1,1),(0,0)),mode='edge')
        x=(x-[.485,.456,.406])/[.229,.224,.225]
        d=model.run(None,{model.get_inputs()[0].name:x.transpose(2,0,1)[None].astype('f')})[0].squeeze()
        a,b=np.percentile(d,[2,98])
        dep=gaussian_filter(np.clip((d-a)/(b-a),0,1),1.75).astype('f')
        np.savez(cache,rgb=rgb,dep=dep)
        print(i,path,dep.shape,flush=True)
