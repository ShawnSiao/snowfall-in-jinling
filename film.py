"""Exact 24 fps GL render, album of review frames, or UHD + H.264 deliverables."""
from prepare import *
import camera, fish, subprocess as sp, moderngl as gl, time, argparse
from PIL import ImageOps
def ground():
    xx,yy=256,128
    v=np.stack(np.meshgrid(np.linspace(0,1,xx+1),np.linspace(0,1,yy+1)),axis=-1).astype('f4')
    left=np.arange((xx+1)*(yy+1),dtype='u4').reshape(yy+1,xx+1)[:-1,:-1].ravel()
    tri=left[:,None]+np.array([0,1,xx+1,1,xx+2,xx+1],dtype='u4')
    return v,tri
def sources():
    return {p.name:p.read_text(encoding='utf8') for p in here.iterdir() if p.suffix in ('.vert','.frag')}
class Renderer:
    def __init__(self,w):
        self.frames=camera.motion()
        self.trails=camera.sparks(self.frames)
        self.size=(w,w//2)
        c=self.c=gl.create_standalone_context(require=330)
        print(c.info['GL_RENDERER'],self.size,flush=True)
        src=sources()
        def program(v,f):
            return c.program(vertex_shader='#version 330\n'+src[v+'.vert'],fragment_shader='#version 330\n'+src[f+'.frag'])
        def texture(path):
            im=Image.open(assets/path).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            t=c.texture(im.size,len(im.getbands()),im.tobytes(),alignment=1)
            t.repeat_x=t.repeat_y=False
            t.build_mipmaps()
            return t
        self.plates=[(texture(f'plate{i}.jpg'),texture(f'depth{i}.png')) for i in range(5)]
        self.title=texture('title.png')
        self.subject=c.texture(self.size,4)
        self.scene=c.texture(self.size,4)
        self.output=c.texture(self.size,4)
        for tex in (self.subject,self.scene):
            tex.repeat_x=tex.repeat_y=False
        self.fishTarget=c.framebuffer([self.subject],c.depth_renderbuffer(self.size))
        self.world=c.framebuffer([self.scene])
        self.screen=c.framebuffer([self.output])
        self.f=program('fish','fish')
        self.b=program('land','land')
        self.i=program('quad','insert')
        self.s=program('flakes','flakes')
        self.p=program('quad','print')
        v,idx=fish.mesh()
        self.fish=c.vertex_array(self.f,[(c.buffer(v.tobytes()),'3f 3f 3f','pos','normal','stuff')],c.buffer(idx.tobytes()))
        v,idx=ground()
        self.land=c.vertex_array(self.b,[(c.buffer(v.tobytes()),'2f','st')],c.buffer(idx.tobytes()))
        self.insert=c.vertex_array(self.i,[])
        self.flakes=c.vertex_array(self.s,[])
        self.final=c.vertex_array(self.p,[])
        for p in [self.b,self.s,self.i,self.p]:
            for name,num in [('plate',0),('relief',1),('subject',2),('film',3),('title',4),('look',(0.,0.)),('viewport',self.size)]:
                if name in p:p[name].value=num
    def render(self,n):
        c=self.c;f=self.frames[n];k=int(f[0]);t=n/24 if n>=0 else -1.
        for prog in [self.f,self.b,self.s,self.i,self.p]:
            for key,val in [('scene',k),('time',t),('lit',float(f[9])),('lens',tuple(f[1:5])),('cue',tuple(f[5:9])),('mark',tuple([*f[29:32],0.])),('eyeSpot',tuple(f[32:34]))]:
                if key in prog:prog[key].value=val
        self.fishTarget.use()
        self.fishTarget.clear(0,0,0,0,depth=1.)
        if f[31]>.001:
            self.f['mvp'].write(f[10:26].tobytes());self.f['eye'].value=tuple(f[26:29])
            c.enable(gl.DEPTH_TEST);self.fish.render();c.disable(gl.DEPTH_TEST)
        self.world.use()
        self.subject.build_mipmaps()
        self.world.clear(.013,.021,.031,1.)
        self.plates[k][0].use(0);self.plates[k][1].use(1);self.subject.use(2)
        self.land.render()
        c.enable(gl.BLEND)
        c.blend_func=(gl.ONE,gl.ONE_MINUS_SRC_ALPHA)
        self.insert.render(vertices=3)
        c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.s['tail'].write(self.trails[n].tobytes())
        self.flakes.render(mode=gl.TRIANGLE_STRIP,vertices=4,instances=3900)
        c.disable(gl.BLEND)
        self.screen.use();self.scene.build_mipmaps();self.scene.use(3);self.title.use(4)
        self.final.render(vertices=3)
        return self.screen.read(components=3,alignment=1)
def samples(w):
    work.mkdir(parents=True,exist_ok=True)
    r=Renderer(w);frames=[-1,24,58,96,122,172,238,291,370,465,511,612,686,757,789,870,966,1015,1080,1140,1198,1279,1328,1380]
    sheet=Image.new('RGB',(1440,240*8))
    for j,n in enumerate(frames):
        im=Image.frombytes('RGB',r.size,r.render(n)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        im.save(work/f'light{n}.jpg',quality=94,subsampling=0)
        sheet.paste(im.resize((480,240),Image.Resampling.LANCZOS),(j%3*480,j//3*240))
    sheet.save(work/'sheet.jpg',quality=93)
def master(w,cpu=True):
    work.mkdir(parents=True,exist_ok=True)
    out.mkdir(parents=True,exist_ok=True)
    r=Renderer(w)
    ff='ffmpeg'
    video=work/f'negative-{w}.mp4'
    cfg=['-pix_fmt','yuv420p10le','-c:v','libx265','-preset','fast','-crf','15','-tag:v','hvc1'] if cpu else ['-c:v','hevc_nvenc','-preset','hq','-profile:v','main10','-rc','constqp','-qp','15','-pix_fmt','p010le','-tag:v','hvc1']
    cmd=[ff,'-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{w//2}','-r','24','-i','-',
         '-vf','vflip,scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=bicubic+accurate_rnd',*cfg,'-g','96','-an',
         '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','24000',str(video)]
    start=time.time()
    with sp.Popen(cmd,stdin=sp.PIPE,bufsize=2**21) as proc:
        for i in range(camera.N):
            proc.stdin.write(r.render(i))
            if i%120==0:print(i,round(time.time()-start,2),flush=True)
        proc.stdin.close()
        if proc.wait()!=0:raise RuntimeError('encoding failed')
    mux(w)
def mux(w):
    video=work/f'negative-{w}.mp4'
    audio=assets/'score/light.wav'
    extras=['-c:a','aac','-b:a','320k','-ar','48000','-t','60','-movflags','+faststart','-metadata','title=Snowfall in Jinling | 雪落金陵','-metadata','comment=An imagined winter night in Nanjing. 3D lantern, digitally painted scenery and original music.']
    base=['ffmpeg','-v','error','-nostdin','-y','-i',str(video),'-i',str(audio)]
    if w==3840:
        sp.run([*base,'-c:v','copy','-tag:v','hvc1',*extras,str(out/'Snowfall-in-Jinling-4K.mp4')],check=True)
    sp.run([*base,'-vf','scale=1920:960:flags=lanczos,format=yuv420p','-c:v','libx264','-threads','6','-preset','veryfast','-crf','15','-g','96',*extras,str(out/'Snowfall-in-Jinling-HD.mp4')],check=True)
if __name__=='__main__':
    opt=argparse.ArgumentParser()
    opt.add_argument('action',choices=['proof','master','mux'])
    opt.add_argument('-w',type=int,default=1280)
    codec=opt.add_mutually_exclusive_group()
    codec.add_argument('--cpu',dest='cpu',action='store_true',default=True,help='use libx265 (default)')
    codec.add_argument('--nvenc',dest='cpu',action='store_false',help='use NVIDIA HEVC encoding')
    args=opt.parse_args()
    if args.action=='proof':samples(args.w)
    elif args.action=='master':master(args.w,args.cpu)
    else:mux(args.w)
