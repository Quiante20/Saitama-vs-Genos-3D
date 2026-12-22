"""Track shot 73 from the actual wrist centres. Keep the previous assembled hands."""
from functools import lru_cache
import numpy as np
from rig import V, X,Y,Z,norm,axis,tr,ground,Rz,Rx,Ry,ramp,pulse,armik,cos,sin
@lru_cache(1)
def previous():
    from timing14 import build
    return build(2964.499).bones.copy().astype('d')

def apply(c):
    if c.key!=2965:return c
    t=c.f-2965.
    b=c.bones
    old=previous()
    # Follow through in the hips without slipping the feet on the sandstone.
    k=ramp(.0,8.,t)
    h=pulse(t-3.6,2.22)
    breathe=.0043*sin(t*.437)*np.exp(-t*.041)
    pivot=V(-2.-.039*k-.036*h,.0,.718-.039*h-.033*k+breathe)
    twist=Rz(1.571)@Rx(.17+.172*k-.083*h+breathe)
    rot=twist@old[23,:3,:3].T
    b[24]=tr(pivot,Rz(1.569))
    for i in [22,23,25,26,30,34,35,39,*range(44,74)]:
        b[i]=tr(pivot+rot@(old[i,:3,3]-old[24,:3,3]),rot@old[i,:3,:3])
    b[27:30]=0.;b[36:39]=0.
    c.G.head=b[22,:3,3];c.G.HR=b[22,:3,:3]
    for j,s in [(31,-1),(40,1)]:
        hip=pivot+V(0.,s*.088,-.004)
        foot=V(-.26*s-2.,.29*s,0.)
        foot[2]=ground(*foot[:2])+.108
        knee,ankle=armik(hip,foot,V(.78,.981*s,.71),.438,.431)
        J=Rz(1.571+s*.696)
        b[j],b[j+1],b[j+2]=tr(hip,axis(hip,knee,J[:,0])),tr(knee,axis(knee,ankle,J[:,0])),tr(ankle,J)
    from ankle12 import bend
    bend(c)
    # A receding overhead gantry. The contact has a composed screen location.
    pivot=.5*(b[44,:3,3]+b[59,:3,3])+twist@V(0.,-.164,.0)
    d=23.791+1.931*ramp(0.,53.,t)+.37*k
    back=norm(V(-.122,-1.,1.47))
    side=norm(np.cross(Z,back))
    basis=np.stack([side,np.cross(back,side),back],1)@Rz(-.37+.016*k)
    a=V(-.459-.041*k,-.105-.033*k,d)
    c.mm=42.4-.28*k
    c.B=basis
    c.focus=d
    c.E=pivot+basis@V(-a[0]*d*20.25/c.mm,-a[1]*d*20.25/c.mm,d)
    c.lines.clear();c.dust.clear();c.flares.clear()
    c.shake=0.;c.blast=.0;c.light=.46;c.speed=.0;c.flash=.0
    return c

def patch(s):
    return s.replace('if(shot==2965.){','if(false){')
def effects(src):
    return src.replace('if(shot==2965.||shot==3026.)return f13Solar','if(shot==3026.)return f13Solar')
