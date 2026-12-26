"""Check film dimensions and the presentation time of every decoded frame."""
import hashlib, json, subprocess as sp
from prepare import out,work
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def check(p,w):
    info=json.loads(sp.check_output(['ffprobe','-loglevel','error','-show_entries','stream=codec_type,width,height,nb_frames,avg_frame_rate,duration,codec_name,sample_rate,channels,pix_fmt','-of','json',str(p)]))
    v,a=info['streams']
    assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(w,w//2,'24/1',1440)
    assert a['codec_name']=='aac' and a['channels']==2 and a['sample_rate']=='48000'
    assert abs(float(a['duration'])-60)<.025 and abs(float(v['duration'])-60)<.001
    pts=sp.check_output(['ffprobe','-loglevel','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','csv=p=0',str(p)]).splitlines()
    pts=sorted(float(t.split(b',')[0]) for t in pts if t.strip())
    assert len(pts)==1440 and max(abs(t-i/24) for i,t in enumerate(pts))<.00001
    sp.run(['ffmpeg','-v','error','-xerror','-threads','6','-i',str(p),'-f','null','-'],check=True)
    print(p.name,'ok',flush=True)
    return dict(name=p.name,streams=info['streams'],frames=len(pts),decoded=True,constant_rate=True)
if __name__=='__main__':
    videos=[check(out/'Snowfall-in-Jinling-HD.mp4',1920),check(work/'portable.mp4',1920),check(out/'Snowfall-in-Jinling-4K.mp4',3840)]
    result=dict(title='Snowfall in Jinling',delivery='local',videos=videos,format='Hybrid 3D and digital scenic projection',audio='Lantern Echoes',web_portable_sha256=sha(work/'portable.mp4'))
    (out/'manifest.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    (out/'SHA256SUMS.txt').write_text(''.join(sha(p)+'  '+p.name+'\n' for p in sorted(out.iterdir()) if p.is_file() and p.name!='SHA256SUMS.txt'),encoding='utf8')
