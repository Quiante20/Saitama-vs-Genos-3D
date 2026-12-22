"""Retakes in the latter half. q=(x,y) is measured in picture heights."""
from rig import V, Rz, Rx, Ry, norm, axis, tr, ramp, pulse, X, Z, bones
from scipy.spatial.transform import Rotation
from joints11 import swing
from scipy.interpolate import PchipInterpolator
from functools import lru_cache
from acting12 import _turn,_commit
import numpy as np

def camera(c,x,y,z,roll=0.):
    back=norm(V(x,y,z))
    right=norm(np.cross(Z,back))
    c.B=np.stack([right,np.cross(back,right),back],1)@Rz(roll)
    return c.B
def tangent(c,slot,x,y,z):
    return c.bones[slot,:3,3]+c.B@V(-x*z*20.25/c.mm,-y*z*20.25/c.mm,z)
def pin(c,j,x,y,z):
    return c.E-tangent(c,j,x,y,z)
def orth(m):
    return m/np.linalg.norm(m,axis=0)
def move(c,lo,hi,O,Q,D):
    M=c.bones[lo:hi]; idx=M[:,3,3]>.5
    M[idx,:3,3]=(M[idx,:3,3]-O)@Q.T+O+D
    M[idx,:3,:3]=Q@M[idx,:3,:3]
def align(c,actor):
    m=c.bones;h=c.G if actor else c.S
    h.head=m[actor,:3,3].copy();h.HR=m[actor,:3,:3].copy()
    h.axes=m[actor+1,:3,:3].copy();h.anchor=m[actor+1,:3,3].copy();h.p=m[actor+2,:3,3].copy()
    for i in range(actor,actor+22):
        if m[i,3,3]>.5:h.pose[bones[i]]=m[i]
    for side,j,k in [('R',actor+3,-1),('L',actor+12,1)]:
        h.hands[side+'Shoulder']=m[j,:3,3].copy()
        for u in range(j+2,j+5):
            if m[u,3,3]>.5:
                h.hands[side+'Wrist']=m[u,:3,3].copy()
                h.hands[k]=m[u,:3,3]-.121*m[u,:3,2]
def head(c,j,R):
    p=c.bones[j]
    p[:3,3]+=(p[:3,:3]-R)@V(.0,.005,-.083)
    p[:3,:3]=R
def switch(c):
    m=c.bones;f=c.f
    q=ramp(3195.1,3199.1,f); u=ramp(3196.,3210.,f);k=ramp(3248.,3257.6,f)
    back=ramp(3255.2,3258.96,f)
    B=camera(c,.025,-1.,-.129,.005)
    R=B@Rx(-np.pi/2)
    c.mm=48.6-5.2*u
    _turn(c,c.S,0,.119,.237,-.034)
    c.E=tangent(c,0,.113+.199*u,.069+.026*q,.856+.193*u)
    c.focus=.867-.469*q
    # The left index follows its forearm, with the elbow below the visible crop.
    A=m[0,:3,3].copy()
    move(c,0,22,A,Rz(-.469),V(.0,.0,.0))
    head(c,0,R@Rz(-.259)@Rx(.033)@Ry(-.026))
    a=m[12,:3,3].copy()
    e=a+.316*norm(B@V(.236,-.671,.702))
    w=e+.283*norm(B@V(-.263,.961,-.042))
    m[12]=tr(a,axis(a,e,X))
    m[13]=tr(e,axis(e,w,X))
    m[16]=tr(w,R@Rz(-.788)@Ry(-.062)@Rx(np.pi+.031))
    c.drive[0,5]=.327
    _commit(c,0,-.847-.412*q,.114)
    # Genos enters at extreme foreground. First his jaw, then the shoulder turns through.
    Q=R@Rz(2.469+.152*k+.707*back)@Rx(.016+.099*k)@Ry(.329-.237*back)@orth(m[23,:3,:3]).T
    move(c,22,len(m),m[22,:3,3].copy(),Q,V(0.,0.,0.))
    head(c,22,R@Rz(1.521-.061*k+1.599*back)@Rx(.284+.241*k-.476*back)@Ry(-.149))
    dg=.516+.032*u-.089*back
    D=pin(c,22,-1.624+.815*q+.112*k+.416*back,.257-.049*u-.016*k+.199*back,dg)
    move(c,22,len(m),m[22,:3,3].copy(),np.eye(3),D)
    d=c.drive[22];d[0]=.168+.059*k;d[2]=.838;d[4]=.963
    _commit(c,22,1.108,-.347)
    align(c,0);align(c,22)
    return c
def armcut(c):
    f=c.f
    t=ramp(3849.53,3852.46,f)
    B=camera(c,-.113,-1.,.398-.112*t,.092)
    c.mm=52.-16.*t
    c.E=tangent(c,30,-.096-.174*t,1.11-1.047*t,.451+.208*t)
    c.focus=.343+.239*t
    return c
def reaction(c):
    f=c.f
    t=ramp(5272.,5344.,f)
    u=ramp(5311.,5319.,f)
    _turn(c,c.G,22,-.024+.068*t,.016-.055*t,.065+.044*t)
    d=c.drive[22]
    d[0]=.268-.082*t+.061*pulse(f-5323.,14.)
    d[1]=.314*pulse(f-5325.,2.5)
    d[2]=.138+.211*t;d[3]=.36-.281*t
    d[4]=.083;d[5]=-.111
    _commit(c,22,-.48-.97*u,-.21-.44*t)
    c.mm*=1.071
    c.E+=c.B[:,1]*.017
    return c
def watch(c):
    f=c.f; m=c.bones
    u=ramp(5400.,5633.,f)
    B=camera(c,.122,-1.,.11,-.339)
    c.mm=34.+.118*u
    # Align the foreground head on the same line as the walking figure.
    c.E=tangent(c,22,.319-.033*u,.129+.023*u,.553-.027*u)
    c.focus=.926-.107*u
    turn=ramp(5624.,5630.3,f)
    _turn(c,c.G,22,.036*turn,1.496*turn,-.104*turn)
    return c
def eye(c):
    f=c.f
    k=ramp(5652.,5702.,f)
    c.B=camera(c,.793,-.887,.107,-.322)
    a=c.bones[22]
    v=orth(a[:3,:3])@V(.047,-.078,-.006)
    c.mm=62.41
    d=.231-.018*k
    c.E=a[:3,3]+v+c.B@V(.076*d*20.25/c.mm,.043*d*20.25/c.mm,d)
    c.focus=d
    d0=c.drive[22];d0[1]=.146*pulse(f-5661.,4.86)
    _commit(c,22,-.944-1.365*k,1.676+.566*k)
    return c
@lru_cache(None)
def release_controls():
    from timing14 import build
    # Express the passing wrist in the same local frame as its moving shoulder.
    data=[]
    for f in [5179.,5180.,5181.,5182.,5183.,5186.5,5187.5,5188.,5189.,5190.]:
        m=build(f).bones
        data.append([f,*-m[12,:3,2],*-m[13,:3,2]])
    data=np.array(data)
    return PchipInterpolator(data[:,0],data[:,1:],axis=0)
def release(c):
    f=c.f;m=c.bones
    j=16 if m[16,3,3]>.5 else 14
    if 5179.<=f<=5190.:
        z=release_controls()(f)
        for i,u in ((12,norm(z[:3])),(13,norm(z[3:]))):
            m[i,:3,:3]=swing(-norm(m[i,:3,2]),u)@m[i,:3,:3]
            m[i+1 if i==12 else j,:3,3]=m[i,:3,3]+u*(.316 if i==12 else .283)
    if 5116.<=f<5191.:
        a,e,w=m[[12,13,j],:3,3]
        U=norm(e-a);F=norm(w-e)
        n=norm(np.cross(U,F)); h=m[j]
        turn=ramp(5116.,5120.,f)*(1.-ramp(5188.,5191.,f))
        # Continuous pronation about the same axis, including through changes
        # between a closed glove and the extended index.
        t=ramp(5117.,5127.,f)
        fall=ramp(5178.,5184.,f)
        angle=(-.13+1.473*t-.31*fall+.102*ramp(5185.,5189.,f))
        palm=Rotation.from_rotvec(F*angle).as_matrix()@n
        dir=norm(F+V(.23,.34,.29)*t*(1.-fall))
        H=axis(w,w+dir,np.cross(palm,-dir))
        Q=Rotation.from_matrix(H@orth(h[:3,:3]).T)
        h[:3,:3]=Rotation.from_rotvec(turn*Q.as_rotvec()).as_matrix()@h[:3,:3]
        align(c,0)
    return c

def kick(c):
    # A counter-swing from the shoulder clears the silhouette of the lifting knee.
    m=c.bones; f=c.f; B=c.B
    t=ramp(4613.,4619.,f); tail=ramp(4617.,4641.,f)
    P=m[23,:3,3]-.393*norm(m[23,:3,2])
    Q=Rotation.from_rotvec(norm(m[23,:3,2])*(1.442*t)).as_matrix()
    for lo,hi in [(22,24),(25,31),(34,40)]:
        move(c,lo,hi,P,Q,V(0.,0.,0.))
    head(c,22,m[22,:3,:3]@Rx(.518*t)@Rz(.289*t))
    for joint,arc in [(25,-.062+.374*tail),(34,.194+.172*tail)]:
        Q=Rotation.from_rotvec(B[:,2]*arc*t).as_matrix()
        move(c,joint,joint+3,m[joint,:3,3].copy(),Q,V(0.,0.,0.))
    v=ramp(4615.5,4622.,f)
    Q=Rotation.from_rotvec(v*(-B[:,1]*(.362-.155*tail)+B[:,2]*(.029+.188*tail))).as_matrix()
    move(c,40,43,m[40,:3,3].copy(),Q,V(0.,0.,0.))
    # Push the lens past the shoulder while retaining the position of the eyes.
    move(c,22,len(m),m[22,:3,3].copy(),np.eye(3),B@V(.055,-.073,.177)*v)
    align(c,22)
    return c

def apply(c):
    if c.key==4609:return kick(c)
    if c.key==5093:return release(c)
    if c.key in (3172,3256):return switch(c)
    if c.key==3849:return armcut(c)
    if c.key==5267:return reaction(c)
    if c.key==5400:return watch(c)
    if c.key==5633:return eye(c)
    return c
