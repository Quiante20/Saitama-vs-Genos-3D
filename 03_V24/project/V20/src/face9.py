"""Facial staging in local millimetres. Drive order is defined in muscles.shape_set."""
import math
import numpy as np

def direct_face(c):
    f=float(c.f)
    if 4474.5<=f<5092.5:
        return c
    def rise(a,b):
        t=min(1.,max(0.,(f-a)/(b-a)))
        return t*t*(3.-2.*t)
    def beat(t,s):
        return math.exp(-((f-t)/s)**2)
    for idx,h in ((0,c.S),(22,c.G)):
        if not h.on:continue
        d=c.drive[idx]
        gaze=list(c.lookG if idx else c.lookS)
        if idx:
            # Keep the irises visible beneath the inner brow. Focus shifts precede head turns.
            d[8]*=.73
            d[10]*=.84
            if 181.5<=f<262.5:
                glance=rise(188.,192.)-.47*rise(218.,221.)
                gaze[0]+=-1.48*glance
                gaze[1]+=-.94*glance
                d[7]+=.31*rise(223.,234.)
                d[4]+=.21*rise(197.,212.)
                d[9]+=.24*rise(198.,207.)
            elif 533.5<=f<552.5:
                lock=rise(534.,541.)
                d[3]=.26+.29*lock
                d[7]+=.51*lock
                gaze[0]-=1.8*lock
                gaze[1]+=.76*lock
                d[4]*=.4
            elif 869.5<=f<885.5 or 1592.5<=f<1676.5:
                d[4]=min(1.,d[4]+.22)
                d[5]=-.22
                d[11]+=.23
                d[7]+=.24*beat(1630.,11.)
            elif 2410.5<=f<2518.5:
                # He loses sight of the opponent, scans once, then locks on.
                hunt=rise(2424.,2428.)-rise(2450.,2454.)
                snap=rise(2470.,2474.)
                gaze[0]+=3.22*hunt-2.76*snap
                gaze[1]+=1.31*rise(2412.,2416.)-2.08*snap
                d[3]+=.49*rise(2411.,2421.)+.21*beat(2474.,8.)
                d[7]-=.45*snap
                d[4]=min(1.,d[4]+.11)
                d[11]=.55-.32*rise(2465.,2484.)
            elif 2518.5<=f<2573.5:
                lock=rise(2534.,2543.)
                gaze[0]+=2.65*(1.-lock)
                gaze[1]+=.53-.96*lock
                d[3]=.91-.39*lock+.14*beat(2550.,3.)
                d[8]=.025
                d[7]=.11
            elif 3315.5<=f<3410.:
                d[4]=max(.86,d[4])
                d[11]=.49
                d[5]=-.19
                gaze[1]+=1.83
            elif 3854.5<=f<3990.:
                d[7]+=.29*rise(3863.,3873.)
                gaze[0]+=-1.83*rise(3863.,3867.)
            elif 4285.5<=f<4378.5:
                t=rise(4286.,4291.)-.28*rise(4321.,4326.)
                d[4]=max(d[4],.94*t)
                d[0]=max(.016,d[0]*(1.-.81*t))
                d[11]=.44*t
                d[5]=-.08*t
                d[7]+=.31
                d[3]=.12*t
                gaze[1]+=.83*t
            elif 5266.5<=f<5400.:
                air=rise(5266.,5274.)-.62*rise(5312.,5346.)
                d[0]+=.12*air
                d[3]=.38+.48*air
                d[5]=-.13
                d[8]=.04
                d[7]=.094*air
                gaze[1]+=.72*air
            elif 5632.5<=f<5774.5:
                up=rise(5635.,5643.)
                gaze[1]+=4.35*up-.68*rise(5685.,5689.)
                gaze[0]+=1.26*up
                d[2]=.41+.23*rise(5658.,5702.)
                d[3]=.35
                d[8]=.04
                d[7]=-.29
        else:
            # Quiet, slightly vacant eyes. The flashback opens into a full shout.
            if 446.5<=f<476.5 or 4378.5<=f<4474.5:
                d[0]*=.26
                d[5]=-.055
                d[6]*=.28
                d[7]*=.58
                d[8]*=.39
                gaze[1]+=.35
            elif 4126.5<=f<4186.5:
                cry=beat(4144.,7.)+.69*beat(4168.,9.)
                d[0]=min(1.17,d[0]+.11*cry)
                d[3]=1.16+.08*cry
                d[7]=.76-.38*beat(4162.,5.)
                d[5]=-.63-.11*cry
                d[11]+=.15
                gaze[0]+=.84*beat(4146.,3.)-.77*rise(4155.,4159.)
                gaze[1]+=1.86
        # Additive shape keys must not push the lower lid above the upper at full closure.
        opened=1.-min(1.,max(0.,float(d[1])))**1.42
        d[2]*=opened
        d[3]*=opened
        d[8]*=opened
        d[10]*=opened
        gaze[2]=float(d[4]);gaze[3]=float(d[5])
        h.talk,h.blink,h.anger,h.pupil=map(float,d[:4])
        if idx:c.lookG=tuple(gaze)
        else:c.lookS=tuple(gaze)
    return c

def recut_head(who,material,v,rgb):
    """Re-sculpt rest vertices before the area-weighted normals and all 12 face keys."""
    gen=who=='G'
    p=v.astype('f',copy=True)*1000.
    x,y,z=p.T.copy()
    a=abs(x)
    def ramp(lo,hi,d):
        t=np.clip((d-lo)/(hi-lo),0.,1.)
        return t*t*(3.-2.*t)
    def bell(t):return np.exp(-np.minimum(72.,t*t))
    front=ramp(24.,73.,-y)
    if material in ('Hair','Fiber','Root'):
        fore=ramp(68.,104.,-y)
        fringe=fore*(1.-ramp(30.,109.,z))
        # Angular locks over the brow leave a gap directly above each iris.
        p[:,2]-=fringe*(11.7+7.7*bell(a/12.)+3.7*np.sin(x*.168)-9.4*bell((a-33.)/10.))
        p[:,0]+=(5.*np.sin(z*.044+x*.047)-3.5)*fringe
        p[:,1]-=fringe*1.4
        crown=ramp(70.,180.,z)
        p[:,2]-=10.*crown
        p[:,0]*=1.-.042*crown
        lum=rgb@np.array([.26,.65,.09])
        rgb=(.82*rgb+.18*lum[:,None])*(.79+.22*ramp(20.,107.,z)[:,None])
        if material=='Root':rgb*=.76
    else:
        # Plane changes at the bridge, orbit, zygoma and jaw travel with the skin.
        nose=bell(x/(7.1 if gen else 9.4))*bell((z+30.)/21.)
        nostril=bell((a-6.)/5.)*bell((z+38.)/5.)
        cheek=bell((a-43.)/16.)*bell((z+20.)/18.)
        philtrum=bell(a/14.)*bell((z+51.)/9.)
        temper=bell((a-11.)/12.)*bell((z-10.)/18.)
        p[:,1]+=front*((1.06 if gen else 4.25)*nose+1.81*nostril
                       -(2.27 if gen else .68)*cheek-.48*philtrum-.74*temper)
        if gen:
            p[:,0]*=1.+.037*bell((z+17.)/25.)-.034*bell((z+62.)/21.)
            p[:,1]-=front*2.43*bell(a/4.3)*bell((z+26.)/16.)
            if material in ('Eyes','Ink','Shade','Brow'):
                orbit=((a>11.)&(y<-36.)&(z>-19.)&(z<24.5))
                if material in ('Eyes','Ink'):
                    # Broaden both corners and flatten the slash into a faceted, open eye.
                    u=np.clip((a-12.8)/45.4,.0,1.)
                    mid=-5.793+13.41*u
                    w=4.*u*(1.-u)
                    dz=(z-mid)
                    p[:,2]+=(.21*dz+.093*dz*(1.-w)-1.18*w+.059*(a-34.))
                    p[:,1]-=.87
                elif material=='Brow':
                    p[:,2]-=1.2+2.5*bell((a-16.)/13.)
                    p[:,1]-=1.44
                else:
                    p[:,2]-=orbit*(1.28+1.73*(z<0.))
                    p[:,1]-=orbit*.64
        else:
            p[:,0]*=1.+.056*bell((z+46.)/38.)+.019*bell((z-66.)/53.)
            p[:,2]+=3.83*ramp(30.,109.,-z)
            p[:,1]-=.98*front*bell((a-20.)/30.)*bell((z+80.)/26.)
            if material=='Mouth':
                p[:,0]*=.95
                p[:,2]+=.63*bell(x/8.)
            if material in ('Eyes','Ink','Shade'):
                # Upper lid forms a flatter shelf above his blank stare.
                m=(a>11.7)&(z>-16.)&(z<16.)
                p[:,2]+=m*(1.12-.21*np.maximum(z,0.)+.071*(a-33.))
                p[:,1]-=m*.69
                if material=='Shade':
                    m=(a>11.7)&(z>16.)
                    p[:,2]-=m*(2.3+1.61*bell((a-17.)/17.))
                    p[:,1]-=m*.71
    return p*.001,rgb
