"""Couple the shoulder cap, bicep split, cuff and articulated fingertips."""
import numpy as np
from rig import *
from hands10 import curl,rotation
from scipy.spatial.transform import Rotation
from pathlib import Path
def orient(c):
    B=c.bones
    R=B[23,:3,:3]
    for j in (25,34):
        s=1 if j>30 else -1
        for k in (j,j+1):
            if B[k,3,3]<.5:continue
            A=B[k,:3,:3]
            z=norm(A[:,2])
            # Light spline on the outside. The shoulder frame remains the pole.
            ref=norm(R[:,1])
            x=norm(np.cross(ref,z))
            if np.linalg.norm(np.cross(ref,z))<.039:continue
            C=np.stack([x,np.cross(z,x),z],1)
            B[k,:3,:3]=(C@Rz(-s*(.112 if k==j else .349)))*np.linalg.norm(A,axis=0)
def guide(c):
    t=c.f;B=c.bones
    def point(g):return norm(c.B@np.array(g))
    for j in (25,34):
        k=next(q for q in (j+2,j+3) if B[q,3,3]>.5)
        H=B[k,:3,:3].copy()
        a=B[j,:3,3].copy()
        U=norm(-B[j,:3,2]);F=norm(-B[j+1,:3,2])
        D=norm(-H[:,2]);P=norm(H[:,1])
        if j==25:
            guard=1.-ramp(4.,10.,t)
            guardSwing=ramp(4.3,8.7,t)*(1.-ramp(10.,14.,t))
            F=norm(mix(F,point([.944,.295,.134]),guard*.71))
            D=norm(mix(D,point([.943,.29,.169]),guard*.842))
            F=norm(mix(F,point([.934,-.009,.326]),guardSwing*.898))
            D=norm(mix(D,point([.815,-.161,.442]),guardSwing*.838))
            weight=ramp(3.8,9.,t)*(1.-ramp(55.,72.,t))
            arc=ramp(12.6,33.,t)
            U=norm(mix(U,point([-.389-.269*arc,-.859+.18*arc,.218-.197*arc]),weight))
            F=norm(mix(F,point([-.232,-.527,.831]),weight*ramp(10.4,19.,t)))
            D=norm(mix(D,point([-.431,-.491,.72]),weight*ramp(10.,19.,t)))
        else:
            start=ramp(0.,7.,t)
            cross=ramp(11.,22.,t)
            roll=ramp(22.,29.7,t)
            close=ramp(38.3,44.4,t)
            pull=ramp(43.5,52.,t)
            new=track(t,(0,.258,-.945,-.152),(11,.102,-.962,-.139),(21,.092,-.982,.172),(29,.248,-.96,-.085),(38,.261,-.964,-.094),(44,.21,-.96,-.138),(52,-.022,-.742,-.68),(71,-.048,-.741,-.68))
            # Advance the elbow before crossing the shirt. Leave room for both flanges.
            new=new+np.array([.026,0.,.131])*ramp(5.,11.,t)*(1.-ramp(12.,19.,t))
            U=point(new)
            fwd=track(t,(0,-.61,-.659,.456),(11,-.64,-.602,.472),(16,-.771,-.071,.672),(22,-.82,.341,.51),(29,-.728,.39,.612),(38,-.713,.42,.61),(44,-.203,.521,.822),(52,.156,.188,.984),(71,.203,.188,.983))
            F=point(fwd)
            D=point(track(t,(0,-.527,-.738,.479),(13,-.716,-.48,.453),(21,-.96,.23,.29),(24,-.87,.21,.392),(30,-.402,.041,.911),(37,-.294,.022,.927),(44,-.091,.801,.636),(52,.731,.479,.51),(71,.713,.392,.585)))
            P=point(track(t,(0,-.327,.08,-.919),(18,-.322,.06,-.924),(23,-.332,.12,-.931),(29,-.104,.957,-.21),(37,-.128,.98,-.193),(44,-.43,.513,-.755),(52,-.352,.861,-.397),(71,-.321,.837,-.421)))
            if 20.<t<46.:
                weights=[]
                for i,v in enumerate((.43,.478,.516,.139)):
                    latch=ramp(38.6-.66*i,43.8-.17*i,t)
                    weights.append(mix(v*ramp(24.-.42*i,30.6-.51*i,t),1.,latch))
                c.drive[k,10]=ramp(24.7,32.1,t)*(1.-ramp(37.,41.5,t))
                curl(c,k,weights,.067*roll+.933*ramp(39.,45.,t))
        # Keep the wrist in its socket while the blade of the hand turns.
        N=norm(np.cross(U,F))*(1. if j==34 else -1.)
        ang=np.arccos(np.clip(F@D,-1,1))
        if ang>.741:D=Rotation.from_rotvec((ang-.741)*norm(np.cross(D,F))).apply(D)
        Q=rotation(D,P)
        G=norm(N-(N@D)*D)
        phi=np.arctan2(D@np.cross(G,Q[:,1]),G@Q[:,1])
        cap=1.51
        if abs(phi)>cap:
            diff=(abs(phi)-cap)-.289*np.tanh((abs(phi)-cap)/.289)
            Q=Rotation.from_rotvec(-np.sign(phi)*diff*D).as_matrix()@Q
        elbow=a+.316*U;w=elbow+.283*F
        B[j]=tr(a,axis(a,elbow,N))
        B[j+1]=tr(elbow,axis(elbow,w,N))
        B[k]=tr(w,Q)
        for n in (j,j+1,k):c.G.pose[bones[n]]=B[n].copy()
        c.G.hands['RWrist' if j==25 else 'LWrist']=w
    c.heat=ramp(4.6,18.,t)
    c.E+=c.B@V(0.,.015*(1.-ramp(5.,12.,t)),.031)
    c.focus+=.031

def apply(c):
    if not c.G.on:return c
    f=c.f;B=c.bones
    if c.key==0:guide(c)
    if c.key in (0,72,106,182,297,363,1454,1529,4520,4566,5093,5267):orient(c)
    if c.key in (4520,4566,5093,5267):c.heat=max(.792,c.heat)
    if c.key>=5400:c.heat=max(.47,c.heat)
    if c.key in (106,182):
        R=c.B
        w=ramp(109.,149.,f)
        x=B[34,:3,3].copy()
        if B[36,3,3]>.5:
            d=norm(-B[35,:3,2])
            aimGuide=norm(R@V(.781,.093,.633))
            aim=norm(mix(d,aimGuide,.63*w))
            ptr=rotation(aim,R@V(-.591,.701,-.286))
            B[36,:3,:3]=ptr

    for j,s in ((25,-1),(34,1)):
        amp=sat(c.heat)
        activate=ramp(4.3+.97*s,15.+.76*s,f) if f<72 else amp
        step=ramp(7.+s,18.+s,f) if f<72 else amp
        lower=ramp(10.,21.7,f) if f<72 else amp
        x=sat(.6*c.unfold+.443*c.sail)
        for piece in (j,j+1,j+5):c.drive[piece,:]=0.
        c.drive[j+5,:4]=activate*.77+x*.23,step,sat(.31*step+.62*x+.701*ramp(294.,324.,f)*(1.-ramp(347.,398.,f))),activate
        c.drive[j,:2]=step,.66*activate+.34*x
        c.drive[j+1,:2]=lower,.54*lower+.46*x
    return c
def surface(s):
    path=Path(__file__).parent
    s=s.replace('if(k==31&&character==1){','if(false){').replace('if(k==31&&shot<=182.){','if(false){')
    s=s.replace('    if(k==64){',(path/'enamel16.inc').read_text('utf8')+'\n    if(k==64){')
    return s.replace('    col=vec4(c,category);',(path/'torso16.inc').read_text('utf8')+'\n    col=vec4(c,category);')
