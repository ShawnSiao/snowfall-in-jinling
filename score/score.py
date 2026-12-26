"""雪落金陵 · 灯有回声 | One Light, Ten Thousand Windows
60 s at 48 kHz. python -B score.py [output] [VSCO note folder] [ambience folder]
Derived the sampler and mix utilities from the prior Huizhou project.
Original cue, drum and paper designs, dynamics, melodic gestures and orchestration.
The sample set is itemized in sources.json. Use its local names after downloading.
"""
from pathlib import Path
from hashlib import sha256
from functools import lru_cache
from io import BytesIO
import json, warnings, subprocess as sp, re, sys
import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parent
STORE = ROOT.parent/'input'
OUT = Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent/'work'/'score'
BANK = Path(sys.argv[2]) if len(sys.argv)>2 else STORE/'samples'
FIELD = Path(sys.argv[3]) if len(sys.argv)>3 else STORE/'field'
OUT.mkdir(parents=True,exist_ok=True)
DATA = json.loads((ROOT/'sources.json').read_text(encoding='utf-8-sig'))
FS = 48000
N = 60*FS
P = np.pi*2

rng = np.random.default_rng(261226)
u = rng.uniform
events, src = [], set()
def tvec(d): return np.arange(round(FS*d))/FS
def soft(x):
    x = np.clip(x,0,1)
    return x*x*(3-2*x)
def ramp(t,a,b): return soft(t/a)*soft((t[-1]-t)/b)
def rms(x): return np.sqrt(np.mean(x*x))
def filt(y,lo,hi,sr=FS,n=2):
    return signal.sosfilt(signal.butter(n,[lo,hi],'bandpass',fs=sr,output='sos'),y,axis=0)
def haze(t,a,b):
    n = filt(rng.normal(size=len(t)),a,b)
    return n/n.std()
def buf(): return np.zeros((N,2),np.float32)
score, fx, large, small, valley = [buf() for _ in range(5)]
def add(at,x,g,p=0,h=.25,b=.11,*,amb=False,measure='moment'):
    i = round(FS*at)
    if i<0: x=x[-i:]; i=0
    x=x[:N-i]
    if not len(x): return
    if measure=='moment':
        a = x**2 if x.ndim==1 else np.mean(x*x,axis=1)
        amp = np.sqrt(uniform_filter1d(a,min(round(.042*FS),len(x)),mode='constant').max())
    else: amp=rms(x)
    x = x if x.ndim==2 else x[:,None]
    y = (x*(.001*g/amp)*np.sqrt([1-p,1+p])).astype('f')
    a = slice(i,i+len(y))
    if amb: fx[a]+=y; valley[a]+=y*h
    else: score[a]+=y; large[a]+=y*h; small[a]+=y*b

# Independent concert-pitch offsets and register names in the source bank.
ids={
'p':{i*2+21:f'{i:03d}' for i in [10,12,14,16,18,20,22,24,26,28]},
'h':{45:'A2',52:'E3',55:'G3',59:'B3',62:'D4',65:'F4',69:'A4',72:'C5',79:'G5'},
'c':{36:'C1',40:'E1',43:'G1',47:'B1',50:'D2',53:'F2',57:'A2',60:'C3'},
'a':{55:'G2',59:'B2',62:'D3',65:'F3',69:'A3'},
'v':{62:'D3',66:'Fs3',69:'A3',72:'C4',76:'E4',79:'G4',83:'B4',86:'D5'},
'V':{69:'A3',72:'C4',76:'E4',79:'G4',83:'B4',86:'D5'},
'z':{55:'G2',59:'B2',62:'D3',65:'F3'},
'f':{64:'E3',69:'A3',72:'C4',76:'E4',81:'A4',84:'C5'}}
correction={'h':{45:.05,52:.05,55:.11,59:.13,62:.12,65:.01,69:.10,72:.11,79:.06},
            'p':{41:.07,45:.10,49:.01,53:.02,57:0,61:-.01,65:-.02,69:-.02,73:-.05,77:-.05,81:-.06,89:-.13},
            'z':{55:.1,59:.06,62:-.08}}
@lru_cache(None)
def load(k,n):
    name=next(s for s in DATA['instruments'] if s.startswith(k+'-') and '_'+ids[k][n]+('.' if k=='p' else '_') in s)
    raw=(BANK/name).read_bytes()
    assert sha256(raw).hexdigest()==DATA['instruments'][name]['sha256'], name
    src.add(name)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',wavfile.WavFileWarning)
        sr,x=wavfile.read(BytesIO(raw))
    x=x.astype(float)
    x=filt(x/abs(x).max(),min(175,440*2**((n-69)/12)*.54),15600,sr,3)
    j=max(0,np.argmax(abs(x).max(axis=1)>.017)-round(sr*.004))
    x=x[j:]
    # Correct inter-mic delay on solo notes with a weak mono fundamental.
    if k in 'hfp' and np.corrcoef(x[:sr].T)[0,1]<.30:
        c=signal.correlate(x[:sr,0],x[:sr,1])
        lag=int(c[sr-97:sr+96].argmax())-96
        if lag>0: x=np.c_[x[lag:,0],x[:-lag,1]]
        if lag<0: x=np.c_[x[:lag,0],x[-lag:,1]]
    x=x/(x[:sr].std(axis=0)**.58)
    return sr,x.astype('f')

def note(k,at,n,d,g,p,*,shift=0,shine=1.,rise=0.,swell=0.,send=None):
    bow=k in 'cavV'
    tap=k in 'phz'
    base=min(ids[k],key=lambda m:abs(m-n))
    sr,x=load(k,base)
    t=tvec(d)
    rate=sr/FS*2**((n-base+correction.get(k,{}).get(base,0)+u(-.011,.011))/12)
    if k=='f':
        pitch=shift*np.exp(-(t/.049)**2) - .09*soft((t-d+.09)/.09)
        pitch+=.026*np.sin(P*(u(4.7,5.5)*t+u(0,.4)))*soft((t-.10)/.18)
        pos=np.cumsum(rate*2**(pitch/12))+sr*u(.052,.116)
    elif shift:
        pitch=shift*soft((t-.1)/.26)*np.exp(-np.maximum(0,t-.36)*2.3)
        pitch+=.052*np.sin(t*P*4.83)*soft((t-.27)/.27)
        pos=np.cumsum(rate*2**(pitch/12))
    else:
        pos=t*FS*rate+(sr*u(.12,max(.121,min(2.2,len(x)/sr-d*rate*FS/sr-.04))) if bow else 0)
    if pos[-1]>=len(x)-1:
        end=np.argmax(pos>=len(x)-1)
        pos=pos[:end];t=t[:end];d=len(t)/FS
    j=pos.astype(int)
    w=x[j]+(x[j+1]-x[j])*(pos-j)[:,None]
    hi={'p':3400,'h':6800,'f':5750,'v':4500,'V':4950,'a':3550,'c':2850,'z':3700}[k]
    w=filt(w,30,hi*shine)
    width={'p':.66,'h':.48,'f':.23,'v':.69,'V':.74,'a':.74,'c':.62,'z':.55}[k]
    w=width*w+(1-width)*w.mean(axis=1,keepdims=True)
    attack=rise or (.001 if tap else .24 if bow else .04)
    release=.34 if bow else .095 if k=='f' else .38
    env=ramp(t,min(attack,d*.39),min(release,d*.36))
    if k in 'ph':env*=np.exp(-t*(.13 if k=='p' else .22))
    if bow:env*=1+.052*np.cos(P*((t+at)/u(1.67,2.52)-.23))
    if k=='f':
        w+=.024*w.std()*haze(t,1750,5600)[:,None]*(1+1.8*np.exp(-t/.041))[:,None]
    env*=1+swell*soft((t-.08)/(d*.83))
    send=send if send is not None else (.32 if bow else .43 if k=='f' else .33)
    add(at,w*env[:,None],g,p,send)
    events.append((round(at,4),k,n,round(d,4),round(g,3)))

def silk(at,n,g,p=.13,bend=0,d=2.2):
    # Pressed zither doubling a real pluck, with a softly damped bridge.
    note('h',at,n,d,g*.83,p,shift=bend,shine=1.18,send=.45)
    t=tvec(d)
    f=440*2**((n-69)/12)
    slide=bend*soft((t-.1)/.26)*np.exp(-np.maximum(0,t-.36)*2.3)
    slide+=.098*np.exp(-t/.046)+.062*np.sin(t*P*4.83)*soft((t-.27)/.27)
    ph=P*f/FS*np.cumsum(2**(slide/12))
    pos=u(.107,.183)
    y=sum(np.sin(ph*j*np.sqrt(1+.000048*j*j))*np.sin(np.pi*pos*j)/j**1.15*
          np.exp(-t*(1.82+.21*j+.012*j*j+f/785)) for j in range(1,min(16,int(16000/f))))
    y+=.036*haze(t,980,6850)*np.exp(-t*94)
    add(at+.002,y*ramp(t,.001,.24),g*.49,p+.055,.46)


def bell(x,n,g,p=.23,d=4.,amb=False):
    t=tvec(d); f=440*2**((n-69)/12)
    y=np.zeros_like(t)
    for m,a,k in [(1.,.93,1.18),(2.004,.83,1.38),(2.382,.15,2.1),(3.01,.46,2.3),
                  (4.035,.35,3.4),(5.49,.21,4.1),(6.91,.11,4.93),(8.66,.066,6.21)]:
        if m*f>15500:continue
        y+=a*np.exp(-k*t*4/d)*(np.sin(P*t*f*m)+.82*np.sin(P*t*(f*m+.68*m**.5)))
    y+=.19*haze(t,max(92,f*.61),min(14300,f*4))*np.exp(-63*t)
    add(x,y*ramp(t,.006,.7),g,p,.62,.09,amb=amb)
def river_wind():
    def field(name,x,a,d,g,pan,lo,hi,att,rel):
        m=DATA['field'][name]
        assert sha256((FIELD/name).read_bytes()[:m['prefix_bytes']]).hexdigest()==m['sha256']
        raw=sp.check_output(['ffmpeg','-v','quiet','-i',str(FIELD/name),'-ss',str(a),'-t',str(d),
                             '-ar',str(FS),'-ac','2','-f','f32le','-'])
        w=np.frombuffer(raw,dtype='<f4').reshape(-1,2)
        t=np.arange(len(w))/FS
        assert len(w)>=round((d-.035)*FS)
        w=filt(w,lo,hi)*ramp(t,att,rel)[:,None]
        add(x,w,g,pan,.051,amb=True,measure='rms')
    # The early wind recording carried a distant human conversation.
    # Shape air from filtered noise excited by slowly wandering gusts.
    def wind(x,phase,d,g,p,lo,hi,att,rel):
        t=tvec(d)
        # Use an independent stream so the melody retains its microtiming.
        local=np.random.default_rng(round(phase*1e5))
        def gust(a,b):
            wave=filt(local.standard_normal(t.shape),a,b)
            return wave/wave.std()
        body=.76*gust(lo,lo*2.07)+.31*gust(230,670)
        flutter=1+.24*np.sin(t*1.21+phase)+.17*np.sin(t*2.75+phase*.54)
        for side in (-1,1):
            gusts=.55*gust(88,330)+.25*gust(416,1120)+.21*gust(1120,hi)
            hiss=gust(2650,6700)*(.075+.045*np.sin(t*3.11+side))
            windbed=(.47*body+gusts+hiss)*flutter*ramp(t,att,rel)
            add(x,windbed,g*.60,p+side*.72,.11,amb=True,measure='rms')
    wind(0,8.14,8.3,4.6,-.06,105,3200,.23,1.76)
    wind(4.28,11.18,15.5,6.4,.14,88,5600,1.44,2.17)
    wind(17.06,3.82,12.3,4.7,-.14,150,2900,1.48,2.97)
    field('water.mp3',20.22,.98,12.38,9.8,.18,127,7540,.94,2.56)
    field('water.mp3',24.85,32.73,4.1,5.9,-.38,262,5400,1.65,1.26)
    wind(27.22,15.1,11.36,6.1,-.09,80,4520,1.75,2.7)
    wind(35.57,1.2,20.,7.98,.13,82,3920,2.,3.69)
    wind(53.21,20.36,6.63,4.,.01,184,3150,.94,1.44)
    # A few water beads bridge the hard cuts. Their pitch curves point up as cavities close.
    for x in (21.87,23.52,26.59,29.48):
        for _ in range(14):
            t=tvec(.154)
            f=u(350,1360)
            z=np.sin(P*f*t*(1+t*u(.76,2.13)))*np.exp(-t*u(35,76))
            z+=.42*haze(t,410,4300)*np.exp(-t*136)
            add(x+u(.0,.81)**2,z*ramp(t,.0017,.055),u(1.35,5.7),u(-.78,.78),.26,amb=True)

def paper(x,d,g,p):
    # A broad sheet brushes a bamboo frame, followed by sparse little snaps.
    t=tvec(d)
    rub=(.36*haze(t,353,965)+.6*haze(t,1380,5230)+.19*haze(t,5320,12300))
    rub*=ramp(t,d*.46,d*.52)*(.82+.21*haze(t,14,53))
    add(x,rub,g*(.79 if x<5 else .48),p,.13,amb=True)
    for j in range(round(d*27)):
        at=u(.05,.96)
        t=tvec(u(.012,.079))
        f=u(570,3650)
        grit=haze(t,f,min(14300.,f*u(1.7,4.)))+.26*np.sin(f*P*t)
        grit*=np.exp(-t*u(66,152))*ramp(t,.00062,.008)
        add(x+at*d,grit,g*(.035+u(.06,.30)*np.sin(np.pi*at)),p+u(-.13,.13),.071,amb=True)

def flight():
    for args in [(.31,.82,5.6,-.36),(1.53,.62,8.4,.17),(2.26,.37,12.2,.29),
                 (3.43,.44,6.8,.25),(4.12,.83,9.,-.2),(5.52,.57,7.3,-.42),
                 (8.67,.72,6.9,-.22),(10.68,.55,8.13,.48),(14.68,.69,6.7,.17),
                 (18.39,.65,5.,-.33),(22.7,.34,6.23,.36),(25.14,.42,5.36,-.63),
                 (31.65,.81,7.4,.52),(37.88,.49,4.6,-.14),(43.36,.42,4.2,-.58),
                 (54.45,.71,5.67,-.43),(55.32,.61,6.48,.19),(57.13,.47,3.8,.21)]:
        paper(*args)
    # Air displaced by the lantern reaching a new depth, flying past camera.
    for x,d,g,s in [(1.91,1.22,11,1),(4.37,1.65,16,-1),(10.48,2.73,17,1),
                    (19.81,1.69,13,-1),(28.03,1.2,8,1),(30.85,2.12,16,-1),
                    (40.17,3.6,19,1),(46.72,2.93,13,-1),(53.6,1.44,9,-1)]:
        t=tvec(d)
        peak=.59*d
        rise=np.exp(-((t-peak)/(.294*d))**2)
        pan=.78*s*np.tanh(6*(t/d-.56))
        wave=.68*haze(t,66,219)+.41*haze(t,153,583)+.15*haze(t,713,2580)*rise
        wave+=.07*haze(t,3420,10100)*rise**3
        swell=rise*wave*ramp(t,d*.37,d*.38)
        add(x,swell[:,None]*np.sqrt(np.c_[1-pan,1+pan]),g,0,.38,amb=True)
    # The bronze resonance is first heard inside a courtyard, then across the rooftops.
    for x,n,g,p,d in [(2.4,86,18.3,.08,4.5),(6.76,81,7.6,-.54,2.9),
                      (9.58,83,6.9,.47,3.1),(12.05,74,9.2,.41,4.7),
                      (17.94,86,6.7,-.46,2.8),(24.65,81,5.4,-.32,4.6),
                      (31.97,50,31,-.36,8.4),(37.2,57,12.6,.36,5.8),
                      (42.02,62,14.9,.14,6.8),(45.,81,9.1,-.52,3.7),
                      (47.99,50,27.4,-.14,9.2),(51.06,86,9.7,.17,4.1),
                      (54.53,62,12.6,.12,5.53),(56.54,86,6.9,-.08,3.6)]:
        bell(x,n,g,p,d,True)

def drum(x,f,g,p,d):
    t=tvec(d)
    ph=P*f*(t+.021*(1-np.exp(-56*t)))
    drum=sum(a*np.sin(ph*r+u(-.5,.5))*np.exp(-t*j/d) for a,r,j in
             [(1.,1,4.7),(.48,1.51,5.81),(.61,2.08,8.3),(.22,2.49,8.87),(.14,3.72,9.2)])
    drum+=.97*haze(t,91,570)*np.exp(-t*34)+.38*haze(t,470,2900)*np.exp(-t*101)
    add(x,drum*ramp(t,.003,.28),g,p,.53)
def festival():
    for x,f,g,p,d in [(2.389,55,19,-.02,1.85),(4.99,73,19,.07,1.52),(8.46,98,13,-.28,.85),
                      (11.21,146,9,.21,.71),(11.57,98,14,-.22,.82),(11.95,73,44,.02,2.6),
                      (15.01,55,26,.09,1.64),(16.08,147,9,-.18,.86),(17.68,98,16,.31,.97),
                      (18.03,73,20,-.1,2.),(31.91,49,38,.05,2.38),(34.5,73,21,.07,1.6),
                      (36.52,138,16,-.21,.62),(37.02,98,28,-.12,1.1),(38.9,132,14,.21,1.03),
                      (39.53,55,34,.09,2.11),(40.79,146,14,.14,.84),(41.27,98,21,-.21,.8),
                      (41.58,111,28,.12,.86),(41.99,49,58,-.03,2.76),
                      (43.94,98,20,.17,.91),(44.62,111,17,-.26,.7),(45.02,55,42,.06,1.73),
                      (46.54,138,14,.05,.85),(46.96,130,18,-.12,.76),(47.23,140,22,.14,.76),
                      (47.62,108,29,-.21,.82),(47.98,73,68,.07,2.67),
                      (48.04,49,42,-.05,3.25),(49.42,114,22,-.31,1.13),(49.88,132,18,.17,.97),
                      (51.02,55,46,.03,2.86),(51.69,102,16,.11,1.11),(52.45,73,19,.21,1.67)]:
        drum(x,f,g,p,d)
    for x,g,d in [(11.97,7.,2.22),(31.97,6.1,2.17),(42.02,10.7,2.91),(47.98,13.1,3.61),(51,7,2.91)]:
        t=tvec(d)
        for p in (-.68,.68):
            shimmer=.72*haze(t,4280,13800)+haze(t,2160,5730)
            add(x-d*.40,shimmer*ramp(t,d*.435,d*.57),g,p,.73)
            add(x,shimmer*ramp(t,.014,d*.84)*np.exp(-t*2.45/d),g*.93,p,.63)

def keys(x,n,g,d=3.1):
    note('p',x,n,d,g,np.clip((n-65)*.013,-.23,.23),shine=.86 if n<61 else 1.06,send=.51)

def chords():
    # First bass and two inner voices. Durations breathe with the cut.
    spans=[(.07,2.4,47,54,62,5.9),(2.4,5,38,57,64,9),
           (5,8.45,47,54,62,13),(8.45,10.1,43,59,66,15),(10.1,12,45,57,64,13),
           (12,15,38,57,66,23),(15,18,42,57,62,21),(18,19.5,43,59,66,18),
           (19.5,21,45,57,64,12),(21,24.5,47,54,62,10),(24.5,28,43,59,66,12),
           (28,30,40,55,62,14),(30,32,45,57,64,18),(32,34.5,47,54,62,21.5),
           (34.5,37,42,57,64,20),(37,39.5,43,59,66,22.3),(39.5,42,45,57,64,26),
           (42,45,43,59,66,30),(45,46.5,42,57,64,28),(46.5,48,45,57,64,26),
           (48,51,38,57,66,35),(51,52.5,43,59,66,29),(52.5,54,45,57,64,23),
           (54,58.35,38,57,66,9)]
    for x,end,root,vi,top,g in spans:
        d=end-x
        bloom=x in (2.4,10.1,30,39.5,46.5)
        for k,n,level,pan in [('c',root,1.22,.28),('a',vi,.79,.13),('v',top,.67,-.32)]:
            n0=x-u(.11,.25) if x>1 else x
            note(k,n0,n,d+.56,g*level,pan+u(-.05,.05),rise=.31 if x>11 else .47,
                 shine=.92 if x<32 else 1.17,swell=.35 if bloom else .09)
        if 12<=x<19 or 32<=x<54:
            note('c',x-.09,root+12,d+.34,g*.61,-.22,rise=.29,swell=.36)
            note('a',x-.145,top-12,d+.45,g*.48,-.08,rise=.33,swell=.32)
        if x>=12 and (x<21 or x>=28):
            t=tvec(d+.7)
            phase=P*t*440*2**((root-12-69)/12)
            z=np.sin(phase)+.47*np.sin(phase*1.9994+.12)+.17*np.sin(phase*3.002+.5)
            add(x-.12,z*ramp(t,.32,.88),g*1.14,0,.083)
        if x in (2.4,5,8.45,12,15,18,21,24.5,28,30,32,34.5,37,39.5,42,45,48,51,54):
            keys(x+.012,root,g*.92,3.3)
        if x in (5,8.45,12,15,18,28,32,34.5,37,39.5,42,45,48,51):
            # The bright side of the river answers with viola plucks.
            for delay,k,m in [(0,vi,.73),(.52,top,.53),(.77,vi,.31)]:
                note('z',x+delay+u(-.027,.025),k,.79,m*g,.32)
        if 32<=x<54 or 12<=x<19:
            shape=[root+12,vi,top,vi+12,top+5,vi+12] if x>=42 else [root+12,vi,top,vi+12]
            for j,n in enumerate(shape):
                if j*d/len(shape)>=d-.04:continue
                # Avoid parallel extensions at the exposed major third.
                if n==top+5:n={66:74,64:71,62:69}[top]
                note('h',x+j*d/len(shape)+u(-.028,.031),n,min(1.83,d),g*u(.50,.76),-.21,shine=1.12)
    # Violins run on a second arc, carrying the same idea into a wider register.
    for x,n,d,g in [(11.68,69,.39,10),(12,74,1.41,17),(13.48,76,.63,15),(14.22,78,.75,16),
                    (15,76,1.55,15),(16.48,74,1.43,14),(18,71,1.18,13),(19.31,69,1.69,12),
                    (30.22,69,1.74,10),(32,71,2.51,14),(34.5,69,2.45,15),(37,71,1.41,16),
                    (38.29,74,1.16,19),(39.44,76,2.39,21),(41.48,81,.44,17),
                    (42,83,1.84,24),(43.86,81,.73,22),(44.59,78,.39,19),(45,76,1.42,23),
                    (46.44,81,1.55,25),(47.96,86,1.93,29),(49.91,83,.39,23),(50.29,81,.74,24),
                    (51,78,.85,22),(51.8,76,.56,18),(52.5,69,1.47,19),(54,74,2.67,9.4)]:
        note('V',x-.147,n,d+.359,g*.92,-.33,rise=.242,swell=.24,send=.53)
        if x>=41.47 and x<54:
            note('a',x-.105,n-12,d+.344,g*.91,.26,rise=.235,swell=.18)

def song():
    # D pentatonic. A rising fourth and two close steps, as if a wick were catching.
    keys(.53,47,11,4.25)
    keys(1.27,69,14.7)
    keys(2.408,74,21.8,3.9)
    silk(3.38,76,16.1,.18,.29)
    silk(3.91,78,15.2,.29,.23)
    silk(4.47,76,13,.33)
    for x,n,g,b in [
        (5,74,28,.33),(6.21,69,20,0),(6.73,71,23,.24),(7.44,66,17,.47),(8.04,64,14,.19),
        (8.48,62,24,.14),(9.57,66,16,.35),(10.12,69,21,.44),(11.19,71,18,0),
        (12.03,74,24,.14),(13.1,69,18,.35),(15.39,74,17,.35),(16.9,66,16,.27),
        (18.04,71,22,.12),(19.54,69,16,.19),(22.29,66,12,.7),(23.77,69,14,0),
        (24.57,71,19,.36),(25.49,69,13,0),(26.92,64,12,.17),(28.03,66,19,.54),
        (29.15,62,14,.23),(30.68,69,17,.31),(31.19,71,14,.26),(32.09,74,24,.17),
        (33.35,71,19,.38),(34.57,69,23,.32),(35.19,66,16,.28),(35.77,64,19,.14),
        (36.41,62,13,0),(37.02,66,21,.17),(38.21,69,17,.32),(39.56,74,23,.14),
        (40.17,76,14,.26),(41.21,81,18,.34),(44.15,78,16,.14),(46.62,76,21,.42),
        (49.08,81,18,0),(50.13,78,17,.17),(51.96,74,16,.12),(54.61,69,17,.11),
        (56.52,74,14,.24)]:
        silk(x,n,g,u(.09,.34),b)
    # A breath between phrases avoids the impression of a flute glued to every frame.
    for x,n,d,g,glide in [
        (6.76,71,.475,11,-.41),(7.42,69,1.39,13,-.15),(9.4,66,.72,10,-.28),
        (10.59,69,.46,12,-.46),(11.15,71,.57,14,-.25),
        (11.99,74,1.38,24,-.38),(13.45,76,.48,19,-.12),(13.99,78,.91,22,-.22),
        (15.09,76,.58,21,-.29),(15.72,74,1.12,20,-.08),(17.12,69,.58,15,-.26),
        (17.87,71,1.17,17,-.37),(19.21,69,1.21,15,-.11),(20.48,64,.49,12,-.27),
        (24.63,66,.84,12,-.44),(25.56,69,.55,13,-.24),(26.12,71,.91,15,-.16),
        (27.17,69,.46,10,-.08),(27.97,64,1.58,16,-.49),
        (30.44,69,.85,14,-.28),(31.33,71,.53,16,-.32),
        (32,74,.92,20,-.41),(33.08,71,.68,18,-.18),(33.84,69,.53,16,-.08),
        (34.51,66,1.14,16,-.44),(35.84,64,.52,13,-.12),(36.42,66,.43,14,-.24),
        (36.99,71,1.04,19,-.58),(38.19,74,.78,21,-.33),(39,76,.37,16,-.25),
        (39.5,81,1.42,23,-.46),(41.16,78,.52,17,-.33),
        (42.07,74,1.39,21,-.25),(43.6,76,.69,20,-.19),(44.33,78,.49,17,-.09),
        (45,81,1.31,24,-.33),(46.52,76,.56,20,-.15),(47.22,81,.65,25,-.38),
        (48.07,86,1.7,21,-.28),(49.97,83,.37,20,-.1),(50.39,81,.48,22,-.22),
        (51.03,78,.65,20,-.08),(51.87,76,.53,17,-.19),(52.56,74,.54,16,-.23),
        (53.16,69,.73,15,-.09),(54.09,74,1.84,13,-.38)]:
        note('f',x-.034,n,d+.061,g*1.21,-.08,shift=glide,rise=.071,send=.52,swell=.11)
    # Reflections are answered in the piano's upper register.
    for x,n,g in [(5.03,62,16),(6.13,66,13),(8.5,71,16),(10.18,64,13),
                  (12.02,74,18),(15.04,69,15),(18,66,11),(21,59,19),
                  (21.26,69,21),(22.32,74,20),(23.08,76,13),(23.73,78,15),
                  (24.67,74,13),(26.03,71,12),(27.1,69,12),(28.04,64,15),
                  (29.46,66,14),(30.03,69,18),(32.07,62,17),(36.99,71,18),(39.51,76,19),
                  (41.97,83,29),(43.78,81,21),(45.03,78,24),(46.59,76,19),
                  (48.01,74,33),(48.05,86,19),(49.87,83,24),(51.02,81,26),(52.58,76,17),
                  (54.01,62,18),(54.73,69,13),(55.77,76,12),(56.55,74,15),(57.74,50,6)]:
        keys(x,n,g,3.68)
    for at,ns,g,d in [(4.68,[54,57,62,66,69],10,.37),(11.47,[45,50,54,57,62,66,69,74],16,.58),
                      (20.73,[76,74,71,69,66],9,.48),(31.46,[47,54,59,62,66,69,71,74],13,.57),
                      (36.96,[55,59,62,66],14,.26),(41.39,[43,50,55,59,62,66,69,71,74,78,81,83],18,.66),
                      (47.31,[38,45,50,54,57,62,64,66,69,71,74,76,78,81,86],22,.76),
                      (50.68,[55,59,62,66,71,74,78],17,.42),(53.89,[50,57,62,66,69],11,.49)]:
        for j,n in enumerate(ns):
            note('h',at+j*d/len(ns)+u(-.01,.011),n,2.13,g*u(.72,1.21),
                 -.52+.92*j/len(ns),shine=1.11,send=.62)

# Measure the finished WAV and export aligned stems.
def room(bus,rt,delay,hi):
    t=tvec(rt)
    z=buf()
    for j in [0,1]:
        ir=haze(t,147,hi)*np.exp(-6.93*t/rt)
        ir+=.5*haze(t,2340,11400)*np.exp(-13.35*t/rt)
        ir*=soft((t-delay)/.036)
        ir/=np.linalg.norm(ir)
        for x,g in [(.011,.24),(.022,.15),(.031,.13),(.062,.08)]:
            ir[round((x+delay+u(-.004,.004))*FS)]+=g
        send=bus[:,j]*.64+bus[:,1-j]*.36
        z[:,j]=signal.oaconvolve(send,ir.astype('f'))[:N]
    return z
fmt=['-f','f32le','-ar',str(FS),'-ac','2','-i','pipe:0']
def meter(y):
    p=sp.run(['ffmpeg','-hide_banner','-nostats',*fmt,'-af','ebur128=peak=true:framelog=verbose','-f','null','-'],
             input=y.astype('<f4').tobytes(),stderr=sp.PIPE,check=True)
    summary=p.stderr.decode(errors='ignore').rsplit('Summary:',1)[-1]
    return dict(zip(['LUFS','dBTP','LRA'],[float(re.search(label+r':\s*([-\d.]+)',summary)[1])
                 for label in ('I','Peak','LRA')]))
def save(name,y):
    sp.run(['ffmpeg','-v','error','-y',*fmt,'-c:a','pcm_s24le',str(OUT/name)],input=y.astype('<f4').tobytes(),check=True)
def master():
    t=tvec(60)
    mus=score+.85*room(large,3.76,.038,4550)+.96*room(small,.67,.008,7900)
    nat=fx+.79*room(valley,2.16,.069,3300)
    mus=filt(mus,30,18200,n=3)
    mus+=.17*filt(mus,2800,12400)
    nat=filt(nat,39,16700)
    fader=np.interp(t,[0,2.4,5.,10,12,15,19,21,23,26,30,32,36,40,42,45,48,51,53,54.5,56,60],
                    [1.27,1.23,1.16,1.06,1.,1.,1.,.95,1.15,1.14,1.1,1.,1.,.97,.96,.92,.96,.97,1.,1.22,1.3,1.26])
    gain=ramp(t,.052,1.75)
    mus*=(fader*gain)[:,None]
    nat*=(.78*gain)[:,None]
    z=mus+nat
    # Slow bus compressor; stems retain their relative gains through the peak stage.
    energy=uniform_filter1d(np.mean(z*z,axis=1),round(.11*FS))
    comp=(1+energy/.005)**(-.224)
    comp*=10**((-15.97-meter(z*comp[:,None])['LUFS'])/20)
    peaks=maximum_filter1d(abs(z).max(axis=1)*comp,size=round(.037*FS))
    limiter=np.minimum(1.,.769/(peaks+1e-8))
    limiter=uniform_filter1d(limiter,round(.019*FS))
    comp*=limiter
    mus*=comp[:,None];nat*=comp[:,None]
    y=mus+nat
    check=meter(y)
    check['stems']={'score':meter(mus),'atmos':meter(nat)}
    check['seconds']=len(y)/FS
    check['sample_frames']=len(y)
    check['sample_rate']=FS
    check['stereo_correlation']=round(float(np.corrcoef(y.T)[1,0]),4)
    check['verified_samples']=sorted(src)
    check['averages_dB']=np.round(10*np.log10((y.reshape(60,-1)**2).mean(axis=1)),1).tolist()
    check['min_limiter_dB']=round(float(20*np.log10(limiter.min())),3)
    print(check)
    assert np.isfinite(y).all() and y.shape==(2880000,2)
    assert check['dBTP']<=-1.6 and -16.25<=check['LUFS']<=-15.8
    for name,a in [('score.wav',mus),('atmos.wav',nat),('light.wav',y)]:save(name,a)
    check['mix_sha256']=sha256((OUT/'light.wav').read_bytes()).hexdigest()
    (OUT/'audio-check.json').write_text(json.dumps(check,indent=1),encoding='utf8')
    (OUT/'events.json').write_text(json.dumps(sorted(events),indent=1),encoding='utf8')

if __name__=='__main__':
    river_wind()
    flight()
    festival()
    print('Foley printed',flush=True)
    chords()
    song()
    print(len(events),'notes printed',flush=True)
    master()

