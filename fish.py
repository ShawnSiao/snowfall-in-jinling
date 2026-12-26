"""Qinhuai festival fish. Dimensions in metres; front is +X and up is +Y.
Mesh contract: position, normal, (u,v,material); unindexed seams preserve
continuous angular coordinates on both sides of the paper envelope.
"""
import numpy as np
from numpy import pi, sin, cos, linspace as span

# paper, red binding, split cane, gilt, black lacquer, vermilion silk,
# fishtail, dorsal, pectoral, amber, seal red, knotted silk
PAPER, RED, CANE, GOLD, INK, THREAD, TAIL, DORSAL, WING, AMBER, LIP, TIE = range(12)


def unit(x):
    return x / np.maximum(1e-11, np.linalg.norm(x, axis=-1, keepdims=True))


def xyz(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z), axis=-1)


def bez(a,b,c,d,t):
    t=t[...,None]
    return (1-t)**3*a+3*t*(1-t)**2*b+3*t**2*(1-t)*c+t**3*d


def shell(x,a):
    # Cross sections taken at each hoop, slight buckling between the splints.
    xx=[-.17,-.149,-.10,-.04,.042,.11,.166,.23,.28,.33,.383,.425,.458,.48,.484]
    ry=np.interp(x,xx,[.002,.035,.046,.073,.115,.141,.148,.145,.136,.119,.097,.068,.038,.021,.001])
    rz=np.interp(x,xx,[.002,.028,.039,.061,.093,.11,.119,.117,.112,.101,.082,.063,.044,.023,.001])
    w=1-.012*(1-cos(a*16))+.0022*sin(a*8+x*107)*sin(27*x-a*4)
    return xyz(x,ry*w*sin(a)+.002*cos(x*30)-.003,rz*w*cos(a))


def mesh():
    V,F=[],[]
    count=0
    def patch(p,u,v,m,n=None):
        nonlocal count
        h,w=p.shape[:2]
        if n is None:
            n=unit(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1)))
        a=xyz(u,v,m)
        V.append(np.concatenate((p,n,np.broadcast_to(a,p.shape)),axis=2).reshape(-1,9))
        i=np.arange(h*w).reshape(h,w)[:-1,:-1].reshape(-1,1)+count
        F.append((i+np.array([0,w,w+1,0,w+1,1])).reshape(-1,3))
        count+=h*w

    def tube(p,r,m,sides=5):
        tangent=unit(np.gradient(p,axis=0))
        axis=np.eye(3)[np.argmin(abs(tangent[0]))]
        # Parallel transport the cross-section to avoid flips in eye rims.
        side=np.empty_like(tangent)
        for j,t in enumerate(tangent):
            axis=axis-np.dot(axis,t)*t
            axis=axis/max(1e-10,np.linalg.norm(axis))
            side[j]=axis
        up=np.cross(tangent,side)
        angle=span(0,2*pi,sides+1)[:,None,None]
        n=cos(angle)*side+sin(angle)*up
        patch(p+n*np.broadcast_to(r,len(p))[None,:,None],span(0,1,len(p))[None,:],angle[:,:,0],m,n)

    def ell(p,axes,r,m,ns=20,nt=9):
        a,b=span(-1.57,1.57,nt+1)[:,None],span(0,2*pi,ns+1)[None,:]
        q=xyz(cos(a)*cos(b),cos(a)*sin(b),sin(a))
        patch(p+(q*r)@axes,b,a,m,unit((q/r)@axes))

    # Main silk skin and the load-bearing framework.
    x=span(-.17,.484,97)[:,None]
    a=span(-pi/2,1.5*pi,81)[None,:]
    patch(shell(x,a),x,a,PAPER)
    for j in range(16):
        tube(shell(x[:,0][::2],j*pi/8),.00145 if j%4 else .002,CANE,5)
    for i,xc in enumerate([-.153,-.142,-.052,.068,.186,.289,.392,.454]):
        a=span(0,2*pi,65)
        xx=xc-(.026 if i in (5,6) else .006)*cos(a)**2+.003*sin(3*a+.8)
        tube(shell(xx,a),.003 if i in (0,1,4,5,6) else .0019,RED if i in (0,1,5,6) else CANE)
        if i in (1,5,6):
            tube(shell(xx+.005,a),.0014,GOLD)
        if i in (1,4,5):
            for j in range(0,16,2):
                angle=j*pi/8
                c=shell(xx[j*4],angle)
                ell(c,np.eye(3),[.004,.004,.004],TIE,7,4)

    # Split tail leaves, dorsal crest, pectoral and pelvic sails. Curved
    # boundaries control the cut pattern independently of the folds.
    def sail(kind,side=1,small=False):
        def skin(t,v):
            if kind==TAIL:
                # A narrow bamboo root opens into a pair of silk veils.
                # Their moving crests travel with the tail rather than
                # pivoting as rigid blades around the rear hoop.
                bend=np.maximum(sin(pi*t),0.)
                frill=sin(16*pi*v)*.0025*bend
                width=.045*(1.-t)+.148*bend**.88+.004*t
                width=width*(1-.145*sin(12*t+5*v)*t)
                x=-.109-.592*t+.05*bend*(.5-v)+(.8-v)*.009*cos(22*t)*bend
                y=.017+.106*t+.075*bend-.064*np.exp(-((t-.874)/.154)**2)
                y=y+.012*sin(7*t+1.5*side)*bend+width*(v-.5)+frill
                z=side*(.032*sin(t*7.-.7)+.018*sin(t*11.+3*v)+.024*cos(5*v+3*t))*t
                z+=.008*sin(14*v+6*t)*bend
                p=xyz(x,side*y,z)
            elif kind==DORSAL:
                start=shell(.277-.375*v,pi/2)-[0,.009,0]
                c1=xyz(.184-.268*v,.302-.265*v,.017*sin(5*v)*(1-v))
                c2=xyz(.041-.149*v,.312-.272*v,-.019*v*(1-v))
                tip=xyz(-.019-.119*v+.034*sin(2.1*pi*v)+.004*sin(12*pi*v),.311-.284*v**.89+.005*cos(v*14*pi),-.024*cos(5*v)*(1-v))
                p=bez(start,c1,c2,tip,t)
            else:
                start=shell((.05 if small else .29)-.026*v,-.68 if side==1 else pi+.68)*.95
                dx,dy,dz= (.162,.101,.051) if small else (.183,.112,.093)
                c1=start+xyz(-dx*.34,-dy*(1.45*v-.18),side*dz*.65)
                c2=start+xyz(-dx*.72,-dy*(1.52*v-.42),side*dz*(1.36-.42*v))
                tip=start+xyz(-dx*(1.04-.52*v+.033*sin(14*v)),-dy*(1.29-.23*v+.044*sin(16*v)),side*dz*(1.25-.42*v))
                p=bez(start,c1,c2,tip,t)
            p[...,2]+=.0027*cos(16*pi*v)*(1-.3*t)
            return p
        t,v=span(0,1,33)[:,None],span(0,1,33)[None,:]
        patch(skin(t,v),t,v,kind)
        for j in range(9):
            edge=j in (0,8)
            tube(skin(t[:,0],np.array(j/8)),(.0015 if edge else .0011)*(1-.64*t[:,0]),GOLD if edge else RED,4)
        tube(skin(np.ones_like(v[0]),v[0]),.001,GOLD,4)
    sail(DORSAL)
    for side in [-1,1]:
        sail(TAIL,side)
        sail(WING,side)
        sail(WING,side,True)
        eye=np.array([.350,.035,.093*side])
        front=unit(np.array([.35,.23,side]))
        right=unit(np.cross([0,1,0],front))
        up=np.cross(front,right)
        axes=np.stack((right,up,front))
        # Deep paper socket is pressed into the head before the lacquer
        # disk is seated. The curved lip keeps the pupil attached in profile.
        ell(eye-.011*front,axes,[.060,.058,.024],LIP,36,12)
        ell(eye+.009*front,axes,[.052,.052,.018],AMBER,44,12)
        angle=span(0,2*pi,57)[:,None]
        for radius,depth,r,m in [(.061,.002,.0016,GOLD),(.055,.007,.003,RED),(.048,.016,.0021,GOLD),(.037,.022,.0024,RED),(.034,.023,.001,GOLD)]:
            tube(eye+depth*front+radius*(right*cos(angle)+up*sin(angle)),r,m,7)
        ell(eye+.021*front,axes,[.034,.034,.013],INK,44,20)
        # Gilt gill lining and small inked nostrils
        a=span(-1.14,1.06,37)
        tube(shell(.282-.041*cos(a)**3,a if side==1 else pi-a),.002,GOLD)
        nostril=shell(.43,.46 if side==1 else pi-.46)
        ell(nostril,np.eye(3),[.008,.006,.004],RED,12,7)
        ell(nostril+[0,0,side*.003],np.eye(3),[.004,.003,.002],INK,12,7)
    # Mouth rolled from two strips of dyed paper.
    ell([.479,-.003,0],np.eye(3),[.010,.014,.032],RED,22,10)
    for sign in (1,-1):
        a=span(-pi/2,pi/2,29)
        p=xyz(.434+.055*cos(a),-.003+sign*(.003+.016*cos(a)),.051*sin(a))
        tube(p,.007+.005*cos(a),LIP,9)
        tube(p+xyz(.012*cos(a),.003*sign,.008*sin(a)),.0019,GOLD)
    # Silk braid and tassel under the front hoop.
    y=span(-.138,-.217,11)
    tube(xyz(.182,y,0),.0029,RED)
    for y,r,m in [(-.169,.010,GOLD),(-.19,.017,LIP),(-.209,.010,GOLD),(-.218,.008,TIE)]:
        ell([.182,y,0],np.eye(3),[r,r*1.16,r],m,12,7)
    for j in range(30):
        t=span(0,1,8)
        a=j*2.4
        r=.007*(.2+.8*(j/30)**.5)*(1+1.3*t)
        tube(xyz(.182+r*cos(a)-.018*t**2,-.218-(.101+.01*cos(a*8))*t,r*sin(a)),.0017*(1-.6*t),GOLD if j%9==0 else THREAD,4)
    return np.vstack(V).astype('f4'),np.vstack(F).astype('u4')
