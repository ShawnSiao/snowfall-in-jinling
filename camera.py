"""One 24 Hz camera negative for both WebGL preview and high bitrate offline render.
Screen-space marks expressed in sensor fractions, origin bottom left. Lens is
the width of the world frame in front of a 1.20 m bamboo lantern.
"""
import math
from math import sin,cos,pi
import numpy as np
FPS=24
N=1440
def clamp(x):return min(max(x,0.),1.)
def ease(x):
    x=clamp(x)
    return x*x*(3.-2.*x)
def curve(t,start,end):return ease((t-start)/(end-start))
def mix(a,b,u):return a+(b-a)*u
def mat(x,y,s,yaw,pitch,roll,anchor=0):
    a,b,c=[k*pi/180 for k in (yaw,pitch,roll)]
    Y=np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])
    X=np.array([[1,0,0],[0,cos(b),-sin(b)],[0,sin(b),cos(b)]])
    Z=np.array([[cos(c),-sin(c),0],[sin(c),cos(c),0],[0,0,1]])
    R=Z@X@Y
    # Longer lens for the eye inserts, shorter as the subject recedes.
    d=2.75/max(.018,s)**.55
    pin=np.array([.361,.0422,.1244])*anchor
    view=np.eye(4);view[:3,:3]=R
    view[:3,3]=-R@pin-[0,0,d]
    P=np.array([[2*d*s,0,1-2*x,0],[0,4*d*s,1-2*y,0],
                [0,0,-1.01005,-.40201],[0,0,-1.,0]])
    M=P@view
    eye=pin+R.T@[0,0,d]
    # Project center and eye into same frame. These marks also locate spill & hot spot.
    def at(pt):
        v=M@[*pt,1.]
        return (.5+.5*v[:2]/v[3]).tolist()
    return [*M.T.ravel(),*eye,*at([.053,.005,0]),s,*at([.361,.0422,.1244])]
def frame(t):
    # lens = horizontal / vertical center shift, optical scale, perspective travel
    # cue = wave progress, diffusion/bokeh (mip bias), snow density, snow speed
    lit=.012+.988*curve(t,2.22,2.82)
    if t<0: # live cover
        k=0;lit=.91;lens=(.013,-.02,1.19,.06);cue=(.37,3.15,.82,.74)
        pose=(.717,.51,.408,-23,6,6)
    elif t<5:
        k=0;q=t/5;a=curve(t,2.26,5.08)
        lens=(-.06+.025*q,.01+.002*q,1.34-.238*q,.04-.04*q);cue=(0.,4.1-1.3*a,.12+.88*a,.96)
        pose=(.58-.11*q-.105*a,.505+.023*q,2.07-.49*q-1.089*a,-33+21*q,9-18*q,3.,1-a)
    elif t<12:
        k=0;u=(t-5)/7;lens=(-.035+.061*u,.012-.042*u,1.102+.09*u,.21*u)
        cue=(curve(t,5.2,12.1),2.8-1.75*curve(t,5,8.9),1.,.96)
        pose=(.365+.35*u+.078*sin(5*u),.528+.064*sin(u*7.1)+.22*u,.397*(1-u)**2+.094,
              -12+98*curve(t,5.4,11.8),-9+21*u,-4+11*u+7*cos(u*7.1))
    elif t<21:
        k=1;u=(t-12)/9;q=curve(t,12,21)
        lens=(-.066+.13*u,-.065+.115*u,1.29-.13*u,.13-.10*u)
        cue=(curve(t,11.8,21),0.,1.,1.08)
        pose=(.153+.722*u,.46+.135*sin(u*5.8)+.135*u,.29-.211*q,
              12+39*sin(2.85*u),-8,9*cos(u*5.8)+3)
    elif t<32:
        k=2;u=(t-21)/11;q=curve(t,21,32);r=curve(t,25.1,30.3)
        lens=(.055-.073*u,.093-.143*u,1.29-.204*u,.069+.03*u)
        cue=(curve(t,21.7,31),1.75*(1-curve(t,21.,23.5)),.96,.93)
        pose=(.222+.56*curve(t,20.,27.2)-.28*r,.420+.016*sin(u*13)+.046*u+.113*r,
              .31-.11*q-.167*r,2+158*curve(t,24.3,29.6)-44*curve(t,29.7,32.6),-5+18*r,
              5*cos(u*13)+8*sin(u*3.14))
    elif t<42:
        k=3;u=(t-32)/10
        lens=(.178-.157*u,.125-.161*u,1.48-.394*u,.127-.122*u)
        cue=(curve(t,31.5,41.4),0.,.87,.80)
        pose=(.853-.69*u,.36+.38*u+.068*sin(u*8),.184-.136*u,157+16*sin(u*6),12,-16-6*cos(u*8))
    elif t<54:
        k=4;u=(t-42)/12;v=1-(1-u)**2
        lens=(.087-.07*v,.14-.137*v,1.69-.638*v,.117-.078*v)
        cue=(curve(t,41.15,52.2),0.,.61,.64)
        pose=(.346+.40*u,.17+.58*v+.06*sin(u*8),.089*(1-curve(t,44.,50.5)),59+18*v,-8,23-9*v)
    else:
        k=0;u=(t-54)/6
        lens=(.025-.061*u,.025,1.2,.01)
        cue=(1.,3.3,.48,.57)
        pose=(.733+.025*u,.51+.017*sin(4*u),.401-.035*u,-30+25*u,5,6.)
    return [k,*lens,*cue,lit,*mat(*pose)]
def sparks(frames):
    """Inertial release from the silk knot at the tail, with scene-local history."""
    trail=np.zeros((len(frames),40,4),'f4')
    last=-1
    for i,frame in enumerate(frames):
        if last!=frame[0]:
            start=i
            last=frame[0]
        if frame[0] in (0,4) and (i<120 or i>=1296):continue
        for delay in range(min(40,i-start+1)):
            j=i-delay; key=frames[j]
            mvp=key[10:26].reshape(4,4).T
            v=mvp@[-.303,-.012,.04*sin(3.45*j/24.-3.816),1]
            uv=.5+.5*v[:2]/v[3]
            trail[i,delay]=[*uv,key[31],curve(j/24,5.,5.63)*(1-curve(j/24,49.5,51.))]
    return trail
def motion():
    return np.array([frame(i/FPS) for i in range(N)]+[frame(-1)],'f4')
if __name__=='__main__':
    print(motion().shape)
