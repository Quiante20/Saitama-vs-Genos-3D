"""Last setup: a continuous dolly-lens pullback revealing the scoured rock corridor."""
import numpy as np
from math import sin,cos
import world as W

_a=.586
F=np.array([sin(_a),-cos(_a),0.])
R=np.array([-cos(_a),-sin(_a),0.])
Z=np.array([0.,0.,1.])
E=-63.*F+R*2.45+4.2*Z
_t=.1765
B=np.stack([R,cos(_t)*Z-sin(_t)*F,-F*cos(_t)-sin(_t)*Z],1)

def pose(c):
    if c.key==5775:
        u=np.clip((c.f-5775.)/200.,0.,1.)
        c.E=E-.98*F*(u-1.)
        c.B=B.copy()
        c.mm=27.07-1.77*(.15*u+.85*u*u*(3.-2.*u))
        c.focus=65.
        c.dust=[]
    return c

def valley_mesh():
    rng=np.random.default_rng(5903)
    def coords(x,y,z):
        return E+np.asarray(x)[...,None]*R+np.asarray(y)[...,None]*F+(np.asarray(z)[...,None]-E[2])*Z
    def noise(shape,sx,sy):
        m,n=shape
        x=np.linspace(0.,1.,n)
        y=np.linspace(0.,1.,m)
        u=np.linspace(0.,1.,sx)
        v=np.linspace(0.,1.,sy)
        D=np.array([np.interp(x,u,w) for w in rng.normal(size=(sy,sx))])
        return np.array([np.interp(y,v,w) for w in D.T]).T
    def elevation(x,y):
        p=coords(x,y,0)
        a,b=p[...,0],p[...,1]
        footing=np.minimum(np.hypot(a,b)*.48,np.hypot(a+.239*b,b-np.clip(b,19.,26.)))
        return (1-W.smooth(.95,3.6,footing))*W.ground(a,b)+(.062*np.sin(.659*x+.413*y)+.035*np.sin(1.3*x-.815*y)+.017*np.sin(1.751*x-2.865*y))*W.smooth(.95,3.6,footing)
    world=[]
    # Follow existing sole heights exactly on both character paths.
    x,y=np.meshgrid(np.r_[np.linspace(-120,-16,33,endpoint=False),np.linspace(-16,3,193,endpoint=False),np.linspace(3,120,54)],
                    np.r_[np.linspace(11,35,58,endpoint=False),np.linspace(35,65,243,endpoint=False),np.linspace(65,337,95)])
    world.append(W.mesh(coords(x,y,elevation(x,y)),W.grid(*x.shape),0))
    # Each survey station describes the actual setback and crest elevation of a wall
    # along the valley. Inverse projection keeps the skyline on model at the end.
    left=[(29,-.22,.35),(44,-.03,.30),(48,.035,.257),(52,.080,.248),(55,.093,.169),
          (60,.132,.147),(65,.16,.156),(68,.186,.141),(75,.241,.078),(79,.256,.086),
          (87,.286,.172),(94,.329,.286),(100,.368,.375),(108,.385,.441),(115,.420,.512),
          (125,.456,.552),(138,.491,.579),(154,.538,.627),(161,.54,.653),(165,.532,.686),
          (172,.505,.76),(182,.444,.81)]
    right=[(20,1.16,-.2),(32,.94,-.23),(41,.851,-.188),(52,.770,-.043),(61,.771,.069),
           (73,.78,.182),(84,.773,.267),(95,.762,.345),(102,.731,.433),(111,.711,.508),
           (126,.669,.595),(142,.664,.673),(157,.655,.708),(177,.632,.729),(199,.635,.78)]
    def profile(points,side):
        m,n=99,397
        d,uv,vv=np.transpose(points)
        y,h=np.meshgrid(np.linspace(d.min(),d.max(),n),np.linspace(0.,1.,m))
        h=np.clip(h+rng.uniform(-.0036,.0036,(m,n)),0.,1.)
        u=np.interp(y,d,uv);v=np.interp(y,d,vv)
        scar=W.smooth(88,145,y)
        v+=(.007*noise(h.shape,42,1)+.0029*noise(h.shape,134,1)+.0018*noise(h.shape,298,1))*(1.-.651*scar)
        slope=(.5-v)*20.25/25.3
        top=(sin(_t)+slope*cos(_t))/(cos(_t)-slope*sin(_t))*y+E[2]
        z=-1.6+(top+1.6)*h
        depth=y*cos(_t)+(z-E[2])*sin(_t)
        x=(u-.5)*36./25.3*depth
        # A concave foot, smoothed by the pressure front. The fresh face retains
        # longitudinal fluting and distinct fracture shelves at the outer lips.
        tooth=(.51*noise(h.shape,34,4)+.292*noise(h.shape,62,7)+.17*noise(h.shape,101,11)+.11*noise(h.shape,211,27))
        tooth+=.25*noise(h.shape,26,9)*np.sin(.47*z-.15*y)+.042*noise(h.shape,389,66)
        relief=(.51+.49*W.smooth(161,91,y))*(1.1 if side>0 else .59)
        foot=np.exp(-h*13.)*.093+.032*(1.-h)**4
        x+=side*(relief*tooth-y*foot)
        if side>0:
            x+=W.smooth(103.,57.,y)*y*(.004+.236*(1.-h)**1.65)
            x+=W.smooth(113.,60.,y)*(.50+1.33*(1.-h))*noise(h.shape,46,9)
            x+=1.36*noise(h.shape,23,4)*W.smooth(134.,76.,y)*h*(1.-h)
            x-=1.68*W.smooth(112.,79.,y)*np.exp(-((h-.245)/.13)**2)*np.sin(y*.562+.46)
            x+=.477*W.smooth(131.,91.,y)*np.sin(.411*y+.14*z)*np.exp(-((h-.461)/.42)**2)
        else:
            x+=W.smooth(125.,70.,y)*(.21+.44*h)*noise(h.shape,31,4)
        
        y+=.28*noise(h.shape,48,11)+.103*noise(h.shape,185,15)
        world.append(W.mesh(coords(x,y,z),W.grid(m,n,rev=side>0),1))
    profile(left,-1)
    profile(right,1)
    for k in range(3):
        # Receding mesas across the valley mouth.
        x,h=np.meshgrid(np.linspace(-55.,126.,213),np.linspace(0.,1.,16))
        y=205+52*k+noise(x.shape,40,2)*2.-7.*h
        z=-1.5+h*((6.6+1.36*k)+1.3*noise(x.shape,20,1)+.58*noise(x.shape,107,1)+1.81*np.sin(.143*x+.32*k)+1.31*np.tanh(3.8*np.sin(.42*x))-9.9*np.exp(-((x-35.-9.*k)/18.5)**2))
        world.append(W.mesh(coords(x,y,z),W.grid(*x.shape),1))
    # A few broken foreground seams and dislodged slabs at the margins.
    for xx,yy,sx,sy,count in [(-14.4,24.5,2.3,1.3,110),(6.4,18.8,2.5,1.5,138),(9.1,35.,3.1,2.2,97),
                                (20.,63.,4.,4.,66),(36.,76.,5.,9.,120),(-26.,54.,4.,6.,42),(29.4,60.,4.2,8.,126)]:
        rings=8
        theta=np.arange(rings)*2.*np.pi/rings
        face=W.grid(4,rings,loop=True,rev=False)
        vert=[]
        for j in range(count):
            x=xx+rng.normal()*sx;y=yy+rng.normal()*sy
            r=rng.uniform(.44,1.48)*(.07+1.12*(j/count)**2.4)*(yy/22.)**.41
            r*=1.66 if xx>29. else (.64 if yy>26 else 1.18)
            if -14.3<x<-7.5 and 34<y<49:continue
            p=rng.uniform(-.53,.53)
            z=elevation(x,y)
            jitter=rng.uniform(.71,1.24,(4,rings))*np.array([1.,.93,.65,.017])[:,None]
            ax=r*(1.56*np.cos(theta)*cos(p)-.84*np.sin(theta)*sin(p))*jitter
            ay=r*(1.56*np.cos(theta)*sin(p)+.84*np.sin(theta)*cos(p))*jitter
            az=r*(np.array([-.53,.15,.43,.55])[:,None]+rng.uniform(-.121,.121,(4,rings)))+.12*ax
            vert.append(coords(x+ax,y+ay,z+az))
        world.append(W.mesh(np.stack(vert),np.concatenate([face+i*4*rings for i in range(len(vert))]),2))
    return W.combine(world)
