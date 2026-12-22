"""Source and render clocks. Pose is evaluated at 1/60 s; the shutter stays inside the cut."""
from cuts import stage,marks,codes
import numpy as np
from cinema import poses
from bisect import bisect_right
# Release duplicate drawing exposures, keeping timed arrests and reaction poses in the rig.
poses[:]=np.arange(len(poses))
def clock(t): # t in 30 Hz source units
    i=max(0,min(len(marks)-2,bisect_right(marks,t)-1))
    if 441.45<t<442.:return 441.45
    return min(max(t,marks[i]),marks[i+1]-.501)
def build(t):
    c=stage(clock(t))
    if c.key==663 and c.f>684.:
        # Follow-through past the foreground shoulder. Match the diagonal
        # at ignition. Transport all joints including the cape as one unit.
        def rise(x,y):
            a=max(0.,min(1.,(c.f-x)/(y-x)));return a*a*(3.-2.*a)
        m=rise(684.,699.7)
        n=rise(690.,699.)
        for lo,hi,shift in ((22,len(c.bones),(1.576*m,-.076*m,-.277*m)),(0,22,(.166*n,-.509*n,-.072*n))):
            c.bones[lo:hi,:3,3]+=c.bones[lo:hi,3,3:4]*(c.B@np.array(shift))
    if c.key==1969 and c.f>=2001.:
        from scipy.spatial.transform import Rotation
        # Roll around the lens axis as the two fliers peel out of their turns.
        # Keep the cape and the head in the same rigid frame as the spine.
        def ease(a,b):
            k=min(1.,max(0.,(c.f-a)/(b-a)))
            return k*k*(3.-2.*k)
        for lo,hi,r in [(0,22,-2.58*ease(2001.,2008.)+.336*ease(2008.,2011.)),(22,len(c.bones),-2.57*ease(2004.,2012.)+1.33*ease(2013.,2018.))]:
            if abs(r)<1e-6:continue
            T=Rotation.from_rotvec(c.B[:,2]*r).as_matrix()
            b=c.bones[lo:hi]
            root=b[2,:3,3].copy()
            b[:,:3,:3]=T@b[:,:3,:3]
            b[:,:3,3]=(b[:,:3,3]-root)@T.T+root
    if c.key==5093:
        from recoil13 import apply
        c=apply(c)
    return c
