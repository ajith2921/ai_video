from pathlib import Path
import sys
sys.path.insert(0,'../work/lib')
import numpy as np,time,moderngl as gl,subprocess as sp
def read(file):return Path(file).read_text(encoding='utf8')
exec(read('act.py').split('# x and y')[1].split('composition')[1].split('def infer')[0])
ctx=gl.create_standalone_context(require=330)
frag=read('../scene.frag').replace('void main()',read('light.glsl')+'\nvoid main()').replace('float lum=',"""c=act(c,masks[0],lids1,half1,blink.x);
    c=act(c,masks[1],lids2,half2,blink.y);
    c=fall(c);
    float lum=""").replace('color=vec4(c,','color=vec4(light(c),')
main=ctx.program(vertex_shader=read('motion.vert'),fragment_shader=frag)
leaf=ctx.program(vertex_shader=read('../leaf.vert'),fragment_shader=read('../leaf.frag'))
source=read('../render.py')
exec(source[source.index('def program'):source.index('main=program')]+source[source.index('finish=program'):source.index('# in and out frame')].replace('finish.frag','../finish.frag').replace('fps=24','fps=30'))
exec('steam='+source.split('steam=')[1].split('def sample')[0])
for idx,nm in enumerate(['lids1','half1','lids2','half2']):main[nm]=idx+4
# The times are absolute frames, keeping each story beat fixed within its original duration.
# Each camera pose is a lens magnification and optical centre in the original shot.
edits=[
(0,0, (1.045,.50,.493),(1.31,.50,.414)),
(56,1,(1.066,.521,.488),(1.23,.566,.444)),
(111,1,(1.76,.342,.308),(1.88,.352,.298)),
(150,2,(1.21,.547,.425),(1.048,.507,.49)),
(203,3,(1.65,.53,.487),(1.58,.53,.415)),
(243,3,(1.086,.507,.483),(1.34,.516,.399)),
(300,4,(1.146,.487,.457),(1.32,.432,.411)),
(354,4,(1.84,.713,.343),(1.93,.718,.332)),
(388,5,(1.24,.418,.44),(1.094,.523,.48)),
(450,6,(1.137,.467,.51),(1.429,.414,.539)),
(507,7,(1.086,.5,.481),(1.32,.51,.393)),
(570,8,(1.198,.49,.468),(1.08,.502,.487)),
(614,9,(1.082,.495,.476),(1.26,.523,.423)),
(660,10,(1.298,.501,.402),(1.093,.5,.475)),
(701,11,(1.367,.498,.46),(1.018,.5,.499)),
(750,0,None,None)]
beats={0:(.46,1.23),1:(4.25,0),2:(0,5.86),3:(8.61,7.89),4:(10.76,12.14),5:(13.61,0),7:(17.64,0),8:(19.66,0),9:(21.21,0),10:(22.67,0)}
glows={0:((.33,.302,.787,.356),(.14,1.01)),3:((.352,.454,.722,.519),(6.93,1.02)),8:((.507,.507,.167,.426),(19.09,.94))}
def faceData(i):
    rect=[bounds(i,j) for j in range(len(faces[i]))]
    while len(rect)<2:rect.append((0,0,0,0))
    main['masks'].write(np.array(rect,'f').tobytes())
    return rect
def action(i,t,p,at,d,rect):
    head=[]
    weights=[]
    for j,box in enumerate(rect):
        l,u,w,h=box
        if not w:
            weights.append(0)
            head.append([0,0,0,1.2])
            continue
        hit=beats.get(i,(0,0))[j]
        offset=at-hit
        weight=np.interp(offset,[-.105,-.057,-.016,.036,.094,.162],[0,.5,1,.98,.48,0]) if hit>0 else 0
        if preview and not Path('performances/%d_%d_1.rgb'%(i,j)).exists():weight=0
        weights.append(weight)
        x,y=int((l+w*.5)*434),int((u+h*.5)*770)
        z=1.95-.95*np.median(d[y-10:y+11,x-10:x+11])
        r=np.sin(2.95*t+j*1.82)
        lean=2*p-1
        a=.022*r
        b=.015*np.sin(t*2.73+1.29)
        c=.023*r
        if i==0:c+=.038*lean*(1-2*j)
        if i in (1,2,3,4,8,9):c+=.052*lean*(1-2*j)
        if i in (1,4):a+=.025*np.cos(t*13.1+.2*j)
        if i==5:b+=.061*lean
        if i==10:c+=.022*lean
        head.append([a,b,c,z])
    main['poses'].write(np.array(head,'f').tobytes())
    main['blink'].value=tuple(weights)
def shot(n,preview):
    start,i,cam1,cam2=edits[n]
    count=edits[n+1][0]-start
    rect=faceData(i)
    chapter=min(e[0] for e in edits if e[1]==i)
    end=max(edits[r+1][0] for r,e in enumerate(edits[:-1]) if e[1]==i)
    data=np.load('../work/%d.npz'%i)
    d=data['dep']
    rgb=data['rgb']
    buffers=[texture(rgb),texture(d)]
    buffers[0].use(0)
    buffers[1].use(1)
    for j in range(2):
        for k in [2,1]:
            name=Path('performances/%d_%d_%d.rgb'%(i,j,k))
            if name.is_file():
                buffers.append(texture(np.fromfile(name,'u1').reshape(512,512,3)))
                buffers[-1].use(4+2*j+2-k)
            else:
                if not preview and beats.get(i,(0,0))[j]>0:raise RuntimeError(name)
                buffers[0].use(4+2*j+2-k)
    main['link'].value,main['cue'].value=glows.get(i,((-1.,-1.,0.,0.),(0.,1.)))
    main['shot']=i
    main['steam'].value=steam.get(i,(0,0,0))
    frames=range(start,start+count) if not preview else [start+count//2]
    if not preview:
        outpath=f'cuts/c{n:02d}.mp4'
        proc=sp.Popen(['ffmpeg','-y','-nostdin','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-threads','4','-preset','veryfast','-crf','15','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',outpath],stdin=sp.PIPE)
    for frame in frames:
        at=frame/30
        t=(frame-chapter)/30
        p=(frame-chapter)/(end-chapter)
        u=(frame-start)/(count-1)
        ease=(.73*u+.27*u*u*(3-2*u)) if i!=11 else 1-(1-u)**1.65
        mag,cx,cy=(1-ease)*np.array(cam1)+ease*np.array(cam2)
        z=.028+.042*ease if mag>=1.075 else .012
        layer.use()
        layer.clear(.084,.045,.036,1,depth=1.)
        ctx.enable_only(gl.DEPTH_TEST)
        action(i,t,p,at,d,rect)
        main['t']=t
        main['phase']=p
        main['clockTime']=at
        main['camera'].value=(0.,0.,z,mag)
        main['aim'].value=((cx-.5)*mag/(mag-1),(cy-.5)*mag/(mag-1))
        scene.render()
        ctx.enable_only(gl.DEPTH_TEST|gl.BLEND)
        ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        leaf["t"].value=at
        leaf["seed"].value=4.712
        leaf["density"].value=.34 if i in [6,8,9] else .94
        layer.depth_mask=False
        leaves.render(gl.TRIANGLE_STRIP,instances=68)
        layer.depth_mask=True
        ctx.enable_only(0)
        out.use()
        g.build_mipmaps(0,6)
        g.use(3)
        finish["t"].value=at
        finish["fade"].value=1.-.15*max(0.,(at-24.55)*2.22)**2
        final.render(gl.TRIANGLE_STRIP)
        target.write(out.read(components=3)) if preview else proc.stdin.write(out.read(components=3))
    if not preview:
        proc.stdin.close()
        assert proc.wait()==0
    for b in buffers:b.release()
    print(n,ctx.error,flush=True)
preview='test' in sys.argv
if preview:target=open('edit.raw','wb')
for n in (range(15) if preview else map(int,sys.argv[1:])):shot(n,preview)
if preview:target.close()
