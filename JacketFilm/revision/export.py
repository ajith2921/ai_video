from pathlib import Path
import subprocess as sp,json
target=Path('../My Jacket, Her Jacket - Golden Cut.mp4')
def probe(name):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(name)]))
def check(n):
    f=Path(f'cuts/c{n:02d}.mp4')
    x=probe(f)['streams'][0]
    assert x['r_frame_rate']=='30/1' and x['width']==1080 and x['height']==1920
    return f,int(x['nb_frames'])
cuts=[check(i) for i in range(15)]
assert sum(n for f,n in cuts)==750
Path('combine.txt').write_text(''.join("file '"+str(f.as_posix())+"'\nduration %.8f\n"%(n/30) for f,n in cuts),encoding='ascii')
sp.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i','combine.txt','-i','soundtrack.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata','title=My Jacket, Her Jacket','-t','25',str(target)],check=True)
s=probe(target)
print(s['format']['duration'],s['format']['size'])
for x in s['streams']:print([x.get(k) for k in ['codec_name','nb_frames','r_frame_rate','duration','channels']])
r=sp.run(['ffmpeg','-nostdin','-nostats','-hide_banner','-xerror','-i',str(target),'-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,check=True)
print(r.stderr.decode(errors='ignore')[-650:])
