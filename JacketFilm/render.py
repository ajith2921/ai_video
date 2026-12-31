import sys,subprocess as sp, numpy as np,time
from pathlib import Path
sys.path.insert(0,'work/lib')
import moderngl as gl
ctx=gl.create_standalone_context(require=330)
print(ctx.info['GL_RENDERER'],flush=True)
def program(vert,frag):
    return ctx.program(vertex_shader=vert,fragment_shader=Path(frag).read_text())
main=program(Path('scene.vert').read_text(),'scene.frag')
leaf=program(Path('leaf.vert').read_text(),'leaf.frag')
finish=program("""#version 330
in vec2 xy;
out vec2 uv;
void main(){gl_Position=vec4(xy,0.,1.);uv=(xy+1.)*.5;}
""",'finish.frag')
W,H=1080,1920
fps=24
g=ctx.texture((W,H),4)
layer=ctx.framebuffer([g],ctx.depth_renderbuffer((W,H)))
out=ctx.simple_framebuffer((W,H))
noise=ctx.texture((256,256),1,np.random.default_rng(217).integers(0,256,(256,256),'u1').tobytes())
noise.filter=gl.LINEAR,gl.LINEAR
noise.use(2)
main['img']=0
main['depthmap']=1
main['graintex']=2
finish['scene']=3
finish['noiseTex']=2
quad=ctx.buffer(np.array([[-1,-1],[1,-1],[-1,1],[1,1]],'f').tobytes())
leaves=ctx.simple_vertex_array(leaf,quad,'corner')
final=ctx.simple_vertex_array(finish,quad,'xy')
x,y=np.meshgrid(np.linspace(0,1,245),np.linspace(0,1,433))
vbo=ctx.buffer(np.stack([x,y],-1).astype('f').tobytes())
ix=np.arange(x.size).reshape(x.shape)[:-1,:-1]
ibo=ctx.buffer((ix.reshape(-1,1)+[0,1,245,1,246,245]).astype('i4').tobytes())
scene=ctx.vertex_array(main,[(vbo,'2f','st')],ibo)
def texture(a):
    f=ctx.texture((a.shape[1],a.shape[0]),1 if a.ndim==2 else 3,a.tobytes(),dtype='f4' if a.ndim==2 else 'f1')
    f.repeat_x=f.repeat_y=False
    f.filter=gl.LINEAR,gl.LINEAR
    return f
# in and out frame, lens scale, camera truck, depth dolly, focal point
times=[0,63,120,167,240,309,360,406,456,491,528,558,600]
shots=[
 (1.032,1.13,-.008,.018,0,.079,.5,.26),
 (1.05,1.105,.017,.012,.01,.036,.60,.35),
 (1.078,1.052,.016,.008,.023,.012,.58,.34),
 (1.042,1.204,.005,.024,.015,.05,.52,.32),
 (1.127,1.073,-.022,.016,.039,.018,.43,.31),
 (1.154,1.075,-.037,.034,.052,.022,.46,.41),
 (1.095,1.248,.026,-.026,.03,.072,.42,.52),
 (1.056,1.13,-.012,.028,.01,.035,.48,.47),
 (1.117,1.061,.014,-.016,.027,.012,.49,.48),
 (1.059,1.126,-.016,.012,.015,.037,.49,.38),
 (1.129,1.073,.02,.008,.052,.015,.51,.33),
 (1.278,1.026,.0,.0,.091,.008,.5,.44)]
steam={5:(.87,.35,.19),6:(.354,.544,.565),7:(.512,.302,.193),
       8:(.509,.506,.308),9:(.333,.512,.332),
       10:(.264,.47,.246),11:(.38,.434,.148)}
def sample(shot,k):
    n=times[shot+1]-times[shot]
    t=k/fps
    u=k/(n-1)
    at=(k+times[shot])/fps
    a,b,c,d,e,f,x,y=shots[shot]
    ease=u*.64+.36*u*u*(3.-2.*u)
    if shot==11:ease=1-(1-u)**1.62
    interp=lambda a,b:a+(b-a)*ease
    layer.use()
    layer.clear(.08,.06,.08,1,depth=1.)
    ctx.enable_only(gl.DEPTH_TEST)
    main['camera'].value=(interp(c,d),.004*np.sin(ease*3.14),interp(e,f),interp(a,b))
    main['aim'].value=(x-.5,y-.5)
    main['t'].value=t
    main['shot'].value=shot
    main['steam'].value=steam.get(shot,(0,0,0))
    scene.render()
    ctx.enable_only(gl.DEPTH_TEST|gl.BLEND)
    ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
    leaf["t"].value=at
    leaf["seed"].value=4.712
    leaf["density"].value=.36 if shot in [6,8,9] else .86
    layer.depth_mask=False
    leaves.render(gl.TRIANGLE_STRIP,instances=75)
    layer.depth_mask=True
    ctx.enable_only(0)
    out.use()
    g.build_mipmaps(0,6)
    g.use(3)
    finish["t"].value=at
    finish["fade"].value=1.-.56*max(0.,(at-24.5)*2)**2
    final.render(gl.TRIANGLE_STRIP)
    return out.read(components=3)
def run(i):
    s=time.perf_counter()
    data=np.load(f'work/{i}.npz')
    img=texture(data['rgb'])
    depth=texture(data['dep'])
    img.use(0)
    depth.use(1)
    n=times[i+1]-times[i]
    p=sp.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-vf','scale=out_color_matrix=bt709,format=yuv420p','-an','-vcodec','libx264','-preset','veryfast','-crf','15','-threads','5','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'work/shot{i:02d}.mp4'],stdin=sp.PIPE)
    for k in range(n):p.stdin.write(sample(i,k))
    p.stdin.close()
    assert p.wait()==0
    img.release()
    depth.release()
    print(i,n,round(time.perf_counter()-s,2),ctx.error,flush=True)
for i in map(int,sys.argv[1:]):run(i)
