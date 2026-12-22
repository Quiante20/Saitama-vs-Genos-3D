"""Frame-registered propulsion, disappearance, foot plant and pass-by, version 10."""
from eighth import lens
from rig import *
from terrain6 import touch
echoes=[(.38,5.9),(-.31,0.),(-.8,.0),(-.8,.0),(-1.05,6.216)]
def dash(c):
    s,g,i,t=c.S,c.G,c.key,c.f
    if i==1829:
        # The 1873 pose stays on its exposure for two beats. The following
        # echoes are independent poses along a zigzag with a different heading.
        if 1873.5<=t<1881.5:
            g.on=True
            c.dust.clear(); c.lines.clear(); c.flares.clear();c.fx=None
            c.debris=.0; c.arc=.0; c.blast=.0
            if 1875.5<=t<1876.5:g.on=False  # empty exposure between echoes
            if t>=1876.5:
                n=min(4,max(0,int(t+.5)-1877))
                x,y,z,angle,phase=[(-1.56,.1,.9,.04,2.81),(1.61,.19,1.31,-.46,3.77),
                  (.78,.28,1.2,-.902,4.61),(.49,.02,1.17,-1.31,5.56),(.28,.04,1.22,-1.4,6.33)][n]
                angle,phase=echoes[n]
                g.absA.clear();g.absL.clear();g.knees={}
                g.set(x,y,angle,z,1.023,.0,-.12).run(phase,.99).look(.08,-.71)
        if t<1873.5:
            g.lean-=.047*ramp(1867.,1873.,t)
    if i==1902:
        def hit(a,b):return ramp(a,b,t)
        l=hit(1910.27,1911.)*.249+hit(1912.18,1913.39)*.385+hit(1913.,1915.)*.854
        s.p=V(-l,-.043*l,.948-.126*hit(1910.39,1911.)-.226*hit(1912.,1914.))
        s.lean=.014+.176*hit(1912.,1914.);s.bank=.046+.119*hit(1912.,1914.)
        s.aim[0]=1.31+.084*hit(1904.,1907.);s.wind=.316+hit(1911.,1914.)
    if i==4475:
        # Both soles stay fixed. A small shift of the pelvis compresses the leather.
        u=ramp(4483.,4501.,t);d=pulse(t-4506.,4.35)
        s.p=V(.008+.013*u,.053-.023*u,.974-.012*u-.011*d)
        s.wind=.54
        s.absL[-1]=touch(s,-1,V(-.145,-.058,0.),-.421)
        s.absL[1]=touch(s,1,V(.162,.061,0.),-.277)
    if i in (4520,4566) and t>=4563.45:
        a=ramp(4563.,4566.23,t); b=ramp(4566.,4569.6,t)
        s.set( .456-.247*a+.028*b,-.972+.062*b,3.04,.658+.221*a+.027*b,.406-.288*b,.073,.081*(1.-b))
        s.look(.152-.081*b,-.118+.137*b,.0);s.wind=1.017-.518*b
        s.arm(-1,-.075,-.119,-.478).arm(1,.082,-.124,-.477)
def finish10(c):
    t=c.f;i=c.key
    if i==1829:
        lens(c,V(.0,.0,.907),[-.036,-1.,-.188],5.28-.129*ramp(1860.,1873.,t),25.,-.106)
    elif i==1902:
        lens(c,V(.018,.0,1.618),[-.15,-1.,-.167],.749,52.,.002)
    elif i==4475:
        lens(c,V(-.01,-.098,.143),[.951,-.343,.082],.661,65.,-.003)
    elif i==2178:
        # Nonuniform taper peaks just before full extension. Give the eye
        # a clean closed fist on the contact drawing instead of a blur.
        for side,j in ((-1,25),(1,34)):
            _,u,z,d=c.reach7[side]
            surge=(.825*pulse(d+1.3,1.34)+.327*pulse(d-.47,1.41))*u
            h=c.bones[j+2]
            c.bones[j+1,:3,:2]*=1.+.102*surge
            h[:3,:2]*=1.+.174*surge
            h[:3,2]*=1.+.26*surge
    return c
