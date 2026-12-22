"""Opening at 30 fps. Two logical scene IDs share a continuous camera rise."""
import math
from rig import V, ramp, pulse
from eighth import lens

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation, RotationSpline
from hands10 import put, curl
from rig import norm, bones, Rz

def _guide(poses):
    # Frame, elbow & wrist guides in mm, palm quaternion WXYZ (x1000).
    # Guides may overshoot a little. Only the rotations are handed to the rig.
    a=np.array(poses,dtype=float)
    line=CubicSpline(a[:,0],a[:,1:7]*.001,bc_type='clamped')
    roll=RotationSpline(a[:,0],Rotation.from_quat(a[:,[8,9,10,7]]))
    return line,roll

# Separate arcs for the guard sweeping open, the other palm crossing the chest,
# and the fist snapping back. Fingers still follow the articulated glove drive.
_RIGHT=_guide([
    (0,-295,-250,1182, -48,-275,1318, -548,270,780,136),
    (4,-298,-252,1191, -48,-285,1328, -548,282,776,135),
    (7,-341,-202,1167, -96,-344,1212, -531,428,678,274),
    (10,-369,-159,1139, -166,-365,1052, -514,463,418,589),
    (14,-404,-109,1166, -335,-323,968, -343,517,209,756),
    (18,-440,-46,1218, -485,-285,1082, -276,595,163,737),
    (22,-448,-17,1230, -548,-265,1153, -276,595,163,737),
    (30,-462,-7,1224, -550,-265,1150, -276,595,163,737),
    (42,-460,-15,1229, -558,-265,1139, -276,595,163,737),
    (54,-459,-24,1228, -568,-264,1125, -276,595,163,737),
    (71,-488,-13,1209, -576,-264,1114, -276,595,163,737)])
_LEFT=_guide([
    (0,388,-13,1164, 344,-112,902, 796,-63,34,601),
    (8,423,6,1150, 345,-139,920, 888,-62,270,367),
    (12,434,23,1132, 345,-149,926, 911,-111,332,216),
    (15,418,-49,1120, 259,-263,1051, 864,-99,468,159),
    (18,375,-143,1113, 152,-322,1136, 738,-54,665,105),
    (21,304,-203,1111, 73,-345,1191, 688,-56,721,67),
    (24,293,-217,1121, 59,-343,1217, 621,-30,782,51),
    (27,332,-198,1133, 105,-349,1203, 434,144,782,433),
    (31,362,-176,1142, 140,-345,1197, 143,192,763,599),
    (37,360,-171,1142, 142,-345,1189, 149,152,782,586),
    (41,337,-140,1113, 169,-354,1204, 136,53,849,507),
    (44,279,-51,1063, 201,-268,1226, 80,16,926,368),
    (47,267,77,1082, 265,-188,1212, 85,-174,838,510),
    (50,234,110,1098, 271,-155,1190, 144,-284,736,598),
    (55,235,88,1084, 259,-174,1189, 168,-343,733,563),
    (61,229,88,1085, 248,-174,1191, 182,-352,732,553),
    (71,223,91,1090, 238,-172,1193, 192,-362,731,546)])

def _arm(c,j,path):
    line,roll=path
    t=min(71.,max(0.,c.f))
    s=c.bones[j,:3,3].astype(float)
    e0,w0=line(t).reshape(2,3)
    if j==34:
        # Let the fist lead the final brake. It remains ahead of the elbow.
        brake=ramp(42.,51.,t)
        w0+=V(.031,.011,.033)*brake
        e0+=V(.019,.013,.013)*brake
    u=norm(e0-s)
    e=s+.316*u
    d=norm(w0-e)
    # Soften the final two degrees of folding to avoid a visible hinge stop.
    theta=math.acos(float(np.clip(u@d,-1.,1.)))
    if theta>2.37:
        a=2.37+.081*math.tanh((theta-2.37)/.081)
        d=math.cos(a)*u+math.sin(a)*norm(d-u*(u@d))
    w=e+.283*d
    r=roll(t).as_matrix()
    if j==34:
        r=Rz(-.274*ramp(24.,32.,t)*(1.-ramp(38.,44.,t)))@r
    k=put(c,j,w,None,-r[:,2],r[:,1],elbow=e)
    if j==34 and t>=21.:
        # Pinky and ring curl first. Keep a distinct index and thumb silhouette.
        weights=[]
        for n,a in enumerate((.044,.102,.276,.419)):
            pre=ramp(24.-.39*n,32.-.63*n,t)
            latch=ramp(38.5-.79*n,43.75-.43*n,t)
            weights.append(a*pre+(1.-a)*latch)
        curl(c,k,weights,.09*ramp(24.,34.,t)+.91*ramp(39.,45.,t))
    for n in (j,j+1,k):
        c.G.pose[bones[n]]=c.bones[n]
    tag='R' if j==25 else 'L'
    c.G.hands[tag+'Wrist']=w
    c.G.hands[-1 if j==25 else 1]=w-.121*c.bones[k,:3,2]

def _cruise(f, start, full, brake, stop):
    # Integrated smoothstep speed. Zero acceleration both ends, no intermediate stops.
    def run(t,a,b):
        if t>=b: return t-.5*(a+b)
        u=max(0.,(t-a)/(b-a))
        return (b-a)*u**3*(1.-.5*u)
    return (run(f,start,full)-run(f,brake,stop))*2./(brake+stop-start-full)

def pose(c):
    f,i=c.f,c.key
    if i==0:
        # Follow two opposing hand arcs, anticipating the wrist and trailing the elbow.
        _arm(c,25,_RIGHT)
        _arm(c,34,_LEFT)
        u=_cruise(f,-4.,11.,50.,84.)
        reach=pulse(f-22.,11.9)
        latch=pulse(f-44.3,5.1)
        close=ramp(38.,56.,f)
        pan=.026*ramp(36.,51.,f)+.019*pulse(f-50.,6.3)
        lens(c,V(-.012+.037*u-.027*reach+.012*latch+pan,-.145,1.276-.017*reach-.014*pulse(f-13.,5.4)+.007*latch),
             [-.155+.251*u,-1.,.101-.054*u],.694+.017*reach-.009*close,61.,.013-.035*u+.011*latch)
    elif i==72:
        # Recoil goes through the contact, then decays toward the rising camera.
        q=_cruise(f,73.2,76.4,79.6,84.1)
        kick=pulse(f-81.63,1.55)-.45*pulse(f-84.64,1.95)
        dolly=_cruise(f,73.,84.,100.,117.)
        lens(c,V(.125-.217*q-.036*dolly,-.018,.224-.019*kick+.013*dolly),
             [-.326-.071*dolly,-1.,.241-.067*dolly],1.627+.100*q-.038*dolly,47.,-.049-.017*kick)
    elif i in (106,182):
        rise=_cruise(f,106.,139.,182.,214.)
        push=_cruise(f,166.,197.,252.,281.)
        z=.749+.531*rise-.003*push
        lens(c,V(-.012+.027*rise+.008*push,-.135-.063*rise,z),
             [-.136-.042*rise+.018*push,-1.,.136+.005*rise],.906+.070*rise-.051*push,55.,-.026+.015*rise)
    elif i==263:
        # Start the fast dolly before the reverse so the foreground shoulder enters in motion.
        q=ramp(293.,298.6,f)**1.52
        k=_cruise(f,256.,269.,286.,302.)
        lens(c,c.S.p+V(.342-.030*k+3.93*q,0.,-.043+.25*q),
             [-.028,-1.,.053],3.716+.077*k+15.5*q,55.,-.037+.017*k-.053*q)
    elif i in (297,363):
        g=c.G
        lock=1.-math.exp(-max(0.,f-296.1)*.322)
        load=_cruise(f,310.,322.,349.,373.)
        release=ramp(366.,391.,f)
        a=g.anchor
        lens(c,a+V(-.344+.392*lock+.001*load,-.094,-.151+.039*lock-.042*load),
             [.147-.067*lock+.074*load,-1.,.031+.079*load+.136*release],
             .610+.600*lock+.104*load+.136*release,47.,-.113+.038*lock+.174*load)
    return c
