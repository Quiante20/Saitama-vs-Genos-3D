import numpy as np
def poseTime(t):
 if 416.75<=t<442:return np.interp(t,[416.75,428,433,437,439,440,441.99],[428,430,433,436.7,437.6,439.7,441.5])
 return t
def ramp(a,b,v):
 x=np.clip((v-a)/(b-a),0.,1.)
 return x*x*(3.-2.*x)
def frame24(c,t):
 if not (297<=t<384 or 399<=t<442 or 815<=t<840 or 886<=t<910):return
 c.f=round(2.*t)*.5 if 352.1<=t<357.6 or 379.<=t<383.7 else t
 def cam(j,xyz=(0.,0.,0.)):
  return ((c.bones[j]@np.array([*xyz,1.]))[:3]-c.E)@c.B
 def project(q):return q[:2]*c.mm/(-q[2]*20.25)
 def adjust(P,goal,weight=1.):
  c.E+=c.B[:,:2]@((project(P)-goal)*(-P[2]*20.25/c.mm)*weight)
 if t>=815:
  c.lines=[];c.flares=[]
  if t<840:
   load=1.-ramp(816.,829.,t)
   c.mm*=1.-.218*load
   adjust(cam(22),np.array([-.14,-.414+.521*ramp(815.,820.,t)+.139*ramp(824.,831.,t)]),1.-ramp(828,839,t))
  else:
   push=ramp(893,907,t)
   # Orbit around the nozzle to read the raised leg and the opposing thrust.
   a=.52*(1.-ramp(894.,902.,t))+.04
   co,si=np.cos(a),np.sin(a)
   c.B=c.B@np.array([[co,si,0.],[-si,co,0.],[0.,0.,1.]])
   c.mm*=.463+.327*push
   adjust(cam(27,(0.,0.,-.064)),np.array([-.108-.076*push,-.094-.009*push]))
   if c.S.on:
    from rig import ground
    # Forced perspective for the distant ground figure. Apply the same transform to
    # the cape bone. Its texture holds local points and must not be translated twice.
    target=np.array([.374+.068*push,-.146+.108*push,-c.mm/20.25])
    ray=c.B@target
    point=c.E-c.E[2]*ray/ray[2]
    for _ in range(3):
     point=c.E+(ground(*point[:2])+.008-c.E[2])*ray/ray[2]
    root=c.bones[21,:3,3].copy()
    root[2]=0.
    z=abs((point-c.E)@c.B[:,2])
    scale=.223*z/c.mm*20.25
    scale*=.209*(1.-.55*ramp(900.,907.,t))
    c.bones[:22,:3,3]=point+(c.bones[:22,:3,3]-root)*scale
    c.bones[:22,:3,:3]*=scale
  return
 if t<384:
  c.lines=[];c.flares=[];c.dust=[]
  a=ramp(299,312,t)
  def iris(j):return cam(j,(0.,.104,.010))
  d=project(iris(30))-project(iris(39))
  r=(np.arctan2(d[1],d[0])-.113)*a
  co,si=np.cos(r),np.sin(r)
  rot=c.B@np.array([[co,si,0.],[-si,co,0.],[0.,0.,1.]])@c.B.T
  body=c.bones[22:44,:3]
  root=(c.bones[30,:3,3]+c.bones[39,:3,3])*.5
  body[:,:,:3]=rot@body[:,:,:3]
  body[:,:,3]=(body[:,:,3]-root)@rot.T+root
  # Shoulder mount stays in front of the back, independent of the camera roll.


  c.mm*=1.+a*(np.clip(.656/np.linalg.norm(d),.91,1.15)-1.)
  adjust((iris(30)+iris(39))*.5,np.array([.04-.033*ramp(330,364,t),-.035+.022*ramp(326,348,t)-.078*ramp(356,383,t)]),a)
  # Leave the spectator and cape in world space. Orbit the foreground around
  # its centre, easing out before the blast. No screen-space character constraint.
  yaw=.069*ramp(297.,312.,t)*(1.-ramp(318.,360.,t))
  co,si=np.cos(yaw),np.sin(yaw)
  turn=np.array([[co,-si,0.],[si,co,0.],[0.,0.,1.]])
  c.E=root+turn@(c.E-root)
  c.B=turn@c.B
  body[:,:,:3]=turn@body[:,:,:3]
  body[:,:,3]=(body[:,:,3]-root)@turn.T+root

 elif t<416.75:
  c.mm*=.785
  adjust(cam(24),np.array([.015,-.154]))
  # Load on the left foot and drive torso forward before the takeoff.
  dip=ramp(409.,416.65,t)
  co,si=np.cos(.53*dip),np.sin(.53*dip)
  rot=c.B@np.array([[1.,0.,0.],[0.,co,-si],[0.,si,co]])@c.B.T
  inds=list(range(22,24))+list(range(25,31))+list(range(34,40))
  root=c.bones[24,:3,3]
  c.bones[inds,:3,:3]=rot@c.bones[inds,:3,:3]
  c.bones[inds,:3,3]=(c.bones[inds,:3,3]-root)@rot.T+root
 else:
  k=np.interp(t,[417,429,433,437,439,440,441.99],[.73,.83,.95,1.02,.91,1.05,1.05])
  c.mm*=k
  x=np.interp(t,[417,432,437,440,441.99],[.11,.17,.18,.086,.046])
  y=np.interp(t,[417,432,437,439,440,441.99],[-.188,-.141,-.124,-.112,-.055,-.033])
  adjust(cam(22),np.array([x,y]))
  # Bank into the thrust. Carry both boots back under the silhouette.
  a=.32*(1.-ramp(430.,438.,t))
  co,si=np.cos(a),np.sin(a)
  rot=c.B@np.array([[co,-si,0.],[si,co,0.],[0.,0.,1.]])@c.B.T
  pivot=c.bones[22,:3,3].copy()
  body=c.bones[22:44,:3]
  body[:,:,:3]=rot@body[:,:,:3]
  body[:,:,3]=(body[:,:,3]-pivot)@rot.T+pivot
