"""Pack the complete film, runtime, stereo master and WebGL meshes into one local page."""
from film import *
import base64,json,sys
def encoded(b):return base64.b64encode(b).decode('ascii')
def data(f,mime='image/png'):return f'data:{mime};base64,'+encoded(f.read_bytes())
def bundle(skip=False):
    work.mkdir(parents=True,exist_ok=True)
    out.mkdir(parents=True,exist_ok=True)
    v,ids=fish.mesh()
    points=camera.motion()
    soundtrack=work/'sound.mp3'
    sp.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(assets/'score/light.wav'),'-b:a','224k',str(soundtrack)],check=True)
    clip=work/'portable.mp4'
    if not skip:
        hd=out/'Snowfall-in-Jinling-HD.mp4'
        if not clip.exists() or hd.stat().st_mtime>clip.stat().st_mtime:
            sp.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(hd),'-c:v','libx264','-preset','veryfast','-crf','20','-maxrate','5800k','-bufsize','11000k','-threads','5','-c:a','copy','-movflags','+faststart',str(clip)],check=True)
    table=dict(plates=[data(assets/f'plate{i}.jpg','image/jpeg') if channel==0 else data(assets/f'depth{i}.png') for i in range(5) for channel in range(2)],title=data(assets/'title.png'),brush=data(assets/'mark.png'),cover=data(assets/'light-1.jpg','image/jpeg'),points=encoded(v.tobytes()),faces=encoded(ids.tobytes()),glsl=sources(),motion=encoded(points.tobytes()),sparks=encoded(camera.sparks(points).tobytes()),audio=data(soundtrack,'audio/mpeg'),film=None if skip else encoded(clip.read_bytes()))
    page=(here/'screen.html').read_text(encoding='utf8').replace('__ASSETS__',json.dumps(table,ensure_ascii=False,separators=(',',':'))).replace('__JS__',(here/'screen.js').read_text(encoding='utf8'))
    target=out/'Snowfall-in-Jinling.html' if not skip else work/'preview.html'
    target.write_text(page,encoding='utf8')
    print(target,target.stat().st_size,flush=True)
if __name__=='__main__':bundle('--proof' in sys.argv)
