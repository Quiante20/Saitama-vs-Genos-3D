"""Aerial pursuit. Camera and actor positions in metres, before projection.
The splines come from marked changes of direction in the supplied overlook."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from rig import *

def spline(keys):
    a=np.array(keys,dtype=float)
    return PchipInterpolator(a[:,0],a[:,1:],axis=0,extrapolate=True)

# Camera follows the second arc. Actors traverse the volume at different depths.
drift=spline([(744.,.0,.0),(757.,.0,.0),(776.,-1.4,.44),(782.,-.47,.35),
              (791.,3.43,-5.76),(797.,3.13,-7.12),(812.,-.58,-7.27),(817.,-.77,-7.99)])
optical=np.array([.0,-.484,.875]);optical/=np.linalg.norm(optical)
up=np.cross(optical,X)
d0=54.7
focal9=47.
def lookout(t):
    a=drift(t)
    return np.stack([a[...,0],a[...,1],np.zeros_like(a[...,0])+1.2],-1)
def unproject(t,px,py,height):
    q=lookout(t)
    a=(px-103.)/206.*36./focal9
    b=(58.-py)/206.*36./focal9
    ray=X*a+up*b-optical
    return q+optical*d0+ray*((height-q[2]-d0*optical[2])/ray[2])
marks9=[
    (744,118,76,1.5),(748,106,61,2.7),(750,97,53,3.24),(754,87,43,4.37),
    (757,78,42,4.98),(760,73,46,5.83),(765,71,63,4.74),(770,81,75,2.63),
    (772,82,79,1.73),(774,94,67,3.13),(778,134,47,3.91),(781,153,42,5.21),
    (785,164,42,5.76),(787,172,52,6.33),(790,164,55,5.41),(793,149,76,4.56),
    (796,110,95,3.07),(799,81,84,1.61),(802,79,73,1.35),(805,80,59,2.67),
    (808,85,43,4.86),(811,95,19,8.93),(814,104,-5,14.72),(816,109,-17,18.51)]
aerial=spline([(t,*unproject(t,x,y,h)) for t,x,y,h in marks9])
# Bank through the reversal; distribute heading over the anticipation and recovery.
from scipy.ndimage import gaussian_filter1d
sample9=np.arange(745.,818.,.125)
v9=aerial(sample9+.321)-aerial(sample9-.321)
course9=gaussian_filter1d(np.unwrap(np.arctan2(v9[:,0],-v9[:,1])),10.)
pitch9=gaussian_filter1d(v9[:,2]/np.maximum(.001,np.linalg.norm(v9,axis=1)),9.)
def chase9(c):
    f=c.f;g=c.G;s=c.S
    c.fx=None;c.flares.clear();c.dust.clear();c.lines.clear()
    c.shake=.0;c.blast=.0;c.speed=.171;c.light=.834
    p=aerial(f)
    d=norm(aerial(f+.241)-aerial(f-.241))
    yaw=np.interp(f,sample9,course9)
    d[2]=np.interp(f,sample9,pitch9)
    rw=.363*sin(.267*f)
    g.set(p[0],p[1],yaw,.9,1.116-.56*d[2],rw,.211*cos(f*.327))
    g.p=p
    g.look(-.136*rw,-.427-.34*d[2],-.133*rw)
    g.absA.clear();g.absL.clear();g.arms.clear();g.feet.clear()
    g.solve()
    for n in (-1,1):
        g.arm(n,.216*n,-.274+.081*n,-.346-.097*n,0,.411*n)
        g.absL[n]=(p+g.flat@V(n*.166,.347+n*.167,-.561+.241*n),g.flat@Rx(.967+.336*n))
    s.set(2.29,.0,-.627,.934,.042,.0,.016)
    s.look(-.196+.264*sin(f*.078),-.131-.381*ramp(803.,812.,f),.004)
    s.wind=.34+.53*ramp(798.,812.,f);s.sway=.56*sin(.113*f)
    c.frame(lookout(f),optical,d0*36./focal9,focal9)
    c.fx=lambda:c.glow(g.p-.441*d,.346,.75)
