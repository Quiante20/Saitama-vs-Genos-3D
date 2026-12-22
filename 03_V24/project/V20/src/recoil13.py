"""The release after the stop: follow through, exhale, gather and rise."""
from rig import V, norm, mix, ramp, axis, bones, Rx, Ry, armik
from joints11 import swing
from scipy.interpolate import PchipInterpolator
import numpy as np

# Preserve the exposure of the low bow, but let the wrist release and the
# hips lower independently. All times are source frames, including subframes.
def curve(*points):
    a=np.array(points,dtype=float)
    return PchipInterpolator(a[:,0],a[:,1:],axis=0)
retime=curve((5093,5093.25),(5095,5096.2),(5097,5099.2),(5100,5103.1),
             (5106,5105.4),(5111,5106.8),(5114,5107.9),(5116,5109.2),
             (5118,5112.2),(5121,5116.8),(5124,5121.3),(5128,5128),(5129,5129))
# Unit directions for upper arm and gauntlet in the plane of the release.
arc=curve((5093, .987,-.109,-.202, .972,.093,.186),
          (5094, .966,-.132,-.241, .976,.103,.219),
          (5096, .823,-.47,-.341, .875,.392,.213),
          (5097, .677,-.528,-.503, .815,.528,.171),
          (5098, -.115,-.467,-.877, .643,.407,-.651),
          (5099.5,-.928,-.234,-.155,-.031,.078,-.996),
          (5102, -.958,-.263,.211,-.093,.123,-.986),
          (5108, -.899,-.279,.264,-.186,.174,-.956),
          (5114, -.914,-.375,.169,-.017,.199,-.982),
          (5118, -.924,-.368,.095,.113,.171,-.974),
          (5121, -.973,-.076,-.086,.043,.161,-.986))
# Torso placement through the breathing beat. The hand is still closed.
settle=curve((5093,-.155,-.063),(5096,-.112,-.044),(5099,-.172,.086),
             (5104,-.163,.107),(5108,-.139,.113),(5111,-.067,.039),
             (5114,.011,-.079),(5116,.062,-.113),(5118,.069,-.048),
             (5121,.048,-.045),(5125,.005,.0),(5129,0.,0.))

def apply(c):
    f=c.f
    if c.key!=5093 or not 5093.<=f<5129.:
        return c
    from cuts import stage
    u=float(retime(f)[0])
    m=stage(u)
    c.S=m.S
    c.lookS=m.lookS
    b=c.bones
    b[:22]=m.bones[:22]
    c.drive[:22]=m.drive[:22]
    # Reframe on the two faces, then follow the rise into the next action.
    follow=1.-ramp(5114.,5129.,f)
    c.E+=c.B@V(.064,.021,.0)*follow
    c.mm*=1.+.031*follow
    g=Rx(.112*follow)
    b[22,2,3]+=.022*follow
    c.G.head=b[22,:3,3].copy()
    b[22,:3,:3]=b[22,:3,:3]@g
    c.G.HR=b[22,:3,:3].astype(float)
    c.G.pose[bones[22]]=b[22]
    x,z=settle(f)
    # The translated hip is limited by the reach of the load-bearing leg.
    for j in (9,18):
        d=m.bones[j,:3,3]-m.bones[j+2,:3,3]+V(x,.0,.0)
        limit=np.sqrt(max(.0,.8686**2-d[0]**2-d[1]**2))-d[2]
        z=.5*(z+limit-np.hypot(z-limit,.005))
    move=V(x,.0,z)
    b[:22,:3,3]+=move*b[:22,3,3:4]
    c.S.head=c.S.head+move
    c.S.p=c.S.p+move
    c.S.anchor=c.S.anchor+move
    for key in c.S.hands:
        c.S.hands[key]=c.S.hands[key]+move
    # Pin the ankles to the original terrain and preserve both bone lengths.
    for j in (9,18):
        a=b[j,:3,3].astype(float)
        k,w=armik(a,m.bones[j+2,:3,3],m.bones[j+1,:3,3]-m.bones[j,:3,3],.438,.431)
        for idx,u0,u1 in ((j,a,k),(j+1,k,w)):
            R=b[idx,:3,:3]
            b[idx,:3,:3]=swing(-norm(R[:,2]),norm(u1-u0))@R
        b[j+1,:3,3]=k
        b[j+2,:3,3]=w
    # Eyes lower with the release. Lift the hem around its collar seam as
    # he ducks, with a slight lag on the recovery.
    b[0,:3,:3]=b[0,:3,:3]@Rx(.324*follow+.131*ramp(5115.,5119.,f)*(1.-ramp(5121.,5129.,f)))
    c.S.HR=b[0,:3,:3].astype(float)
    sweep=.32*ramp(5106.,5115.,f)*(1.-ramp(5117.,5124.,f))
    root=V(.0,.076,-.156)
    cloth=b[21,:3,:3].astype(float)
    b[21,:3,:3]=cloth@Rx(sweep)
    b[21,:3,3]+=(cloth-b[21,:3,:3])@root
    # The forward bow pivots about the pelvis. Lift the chest a little
    # during the suspended breath without floating the feet.
    angle=.155*ramp(5097.,5101.,f)*(1.-ramp(5108.,5114.,f))
    if angle>0.:
        rotate=Ry(-angle)
        hip=b[2,:3,3].copy()
        for k in (0,1,3,4,5,6,7,12,13,14,15,16,21):
            if b[k,3,3]>.5:
                b[k,:3,3]=hip+rotate@(b[k,:3,3]-hip)
                b[k,:3,:3]=rotate@b[k,:3,:3]
        c.S.head=b[0,:3,3].copy()
        c.S.HR=b[0,:3,:3].astype(float)
        c.S.axes=rotate@c.S.axes
        c.S.anchor=hip+rotate@(c.S.anchor-hip)
        for key in c.S.hands:
            c.S.hands[key]=hip+rotate@(c.S.hands[key]-hip)
    # Keep arm lengths exact, transport the cuff's transverse axis and
    # avoid a pole flip when the elbow passes below the shoulder.
    if f<5121.:
        rejoin=ramp(5117.,5121.,f)
        guide=arc(f)
        a=b[3,:3,3].astype(float)
        upper=norm(mix(norm(guide[:3]),-norm(b[3,:3,2]),rejoin))
        fore=norm(mix(norm(guide[3:]),-norm(b[4,:3,2]),rejoin))
        e=a+.316*upper
        w=e+.283*fore
        for k,start,end in ((3,a,e),(4,e,w),(5,w,w+fore)):
            width=mix(V(.0,1.,.024),b[k,:3,0],rejoin)
            b[k,:3,:3]=axis(start,end,width)
            b[k,:3,3]=start
        c.S.hands['RWrist']=w
        c.S.hands[-1]=w+.121*fore
    for k in range(22):
        if b[k,3,3]>.5:
            c.S.pose[bones[k]]=b[k]
    return c
