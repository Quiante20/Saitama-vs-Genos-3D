"""V24. Make the glance lead the head. All times use the project's 30 Hz clock."""
from world import Rx,Ry,Rz
import numpy as np
from math import sin,exp

def ramp(a,b,t):
    u=min(1.,max(0.,(t-a)/(b-a)))
    return u*u*(3.-2.*u)

def turn(c,j,pitch,yaw,tilt):
    bone=c.bones[j]
    R=bone[:3,:3]
    A=R@Rz(yaw)@Rx(pitch)@Ry(tilt)
    bone[:3,3]+=(R-A)@(0.,.005,-.083)
    bone[:3,:3]=A

def stage(c,t):
    s=lambda a,b:ramp(a,b,t)
    if 263<=t<297:
        c.mm*=.915
        c.E=c.E+c.B[:,1]*.016
        turn(c,0,.016,-.014,.057*s(271,290))
    elif 1341<=t<1454:
        # The shirt matters to him more than the crater.
        check=s(1383,1394)-s(1406,1417)
        turn(c,0,.24*check,.125*check,-.072*s(1412,1435))
        c.E=c.E+c.B[:,1]*(.046*s(1352,1384)+.016*s(1400,1453))
    elif 3743<=t<3849:
        # His student keeps insisting. The second look should land late.
        listen=s(3763,3779)-s(3804,3820)
        turn(c,0,.064*listen-.033*s(3820,3836),-.053*listen,.074*s(3781,3815))
        c.mm*=1.+.048*s(3766,3846)
        c.E=c.E+c.B[:,1]*(.046+.048*s(3766,3846))
    elif 4379<=t<4475:
        ready=s(4422,4467)
        turn(c,0,.111*ready,.027*ready,.235*ready)
        c.mm*=1.+.072*ready
        c.E=c.E+c.B[:,1]*(.016+.008*ready)
    elif 4475<=t<4520:
        # The rear heel loads against the toe before the cut. Re-solve the shin.
        push=s(4486,4503)
        b=c.bones
        ankle=b[11,:3,3]
        old=b[11,:3,:3].copy()
        rot=old@Rx(.16*push)
        ankle+=(old-rot)@np.array([0.,-.148,-.096])
        b[11,:3,:3]=rot
        shin=b[10,:3,:3]
        v=ankle-b[10,:3,3]
        n=v/np.linalg.norm(v)
        z=shin[:,2]
        if z@n<0:n=-n
        x=np.cross(shin[:,1],n);x/=np.linalg.norm(x)
        shin[:]=np.stack((x,np.cross(n,x),n),axis=1)
        c.mm*=.97+.034*push
    elif 5267<=t<5400:
        out=s(5312,5340)
        turn(c,22,.047*out-.041*s(5372,5398),.034*out,-.052*out)
    elif 5400<=t<5633:
        # Unwind the camera, leave the distance between them in the frame.
        c.B=c.B@Rz(.145+.054*s(5425,5595))
        turn(c,22,.036*s(5520,5624),-.039*s(5458,5578),0.)

def acting(c,t):
    s=lambda a,b:ramp(a,b,t)
    if 1341<=t<1454:
        dart=s(1379,1383)-s(1404,1408)
        slot,x,y=0,.95*dart,-2.05*dart
        blink=.87*(s(1402,1404)-s(1405,1408))
    elif 3743<=t<3849:
        shift=s(3756,3760)-s(3802,3805)
        blink=s(3799,3801)-s(3802,3805)
        slot,x,y=0,-1.58*shift,-1.03*shift
    elif 4379<=t<4475:
        blink=s(4417,4419)-s(4420,4423)
        slot,x,y=0,.79*s(4420,4423),-.58*s(4420,4423)
    elif 5267<=t<5400:
        blink=.79*(s(5356,5358)-s(5359,5363))
        slot,x,y=22,-1.18*s(5360,5364),-.82*s(5308,5313)+.61*s(5361,5365)
        c.drive[22,0]*=1.-.66*s(5308,5356)
    else:return
    who=c.G if slot else c.S
    vals=c.drive[slot]
    vals[1]=max(float(vals[1]),blink)
    who.blink,who.talk=float(vals[1]),float(vals[0])
    look=list(c.lookG if slot else c.lookS)
    look[0]+=x;look[1]+=y
    if slot:c.lookG=tuple(look)
    else:c.lookS=tuple(look)
