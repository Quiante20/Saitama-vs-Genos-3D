"""Source-frame choreography, in metres. All changes precede skin and cloth solves."""
from rig import V,Rx,Ry,Rz,sat,ramp,pulse,norm
from seventh import hits
from math import pi, sin
import numpy as np

# Slip under the high attacks, rise outside the two low crosses. The hand
# targets have already been solved, so there is a finite miss distance.
def slip(c):
    f,M,s=c.f,c.bones,c.S
    j=min(range(9),key=lambda k:abs(f-hits[k]))
    t=f-hits[j];side=1 if j%2==0 else -1
    high=(.89,.47,1.13,1.28,-.84,1.09,1.42,-.73,1.54)[j]
    live=ramp(2178.,2180.,f)*(1.-ramp(2258.,2261.85,f))
    # Torso sweeps on an arc. A rigid chest, neck and shoulders share the
    # same pivot at the belt. No translation of the soles or the wrist alone.
    anticipation=pulse(t+2.06,1.38)
    drive=pulse(t+.75,2.06)
    through=pulse(t-.64,2.19)
    trail=pulse(t-2.12,1.52)
    dip=high*(.086*drive+.063*through-.044*trail)
    yaw=side*(.12*through+.069*trail-.071*anticipation)
    tilt=-side*(.113*drive+.024*through-.028*trail)
    pivot=M[2,:3,3].copy()+V(0.,0.,.052)
    Q=Rz(yaw)@Ry(-dip)@Rx(tilt)
    for k in (0,1,3,4,5,6,7,8,12,13,14,15,16,17,21):
        if M[k,3,3]>.5:
            M[k,:3,3]=pivot+Q@(M[k,:3,3]-pivot)
            M[k,:3,:3]=Q@M[k,:3,:3]
    M[0,:3,:3]=Rz(-.67*yaw)@Ry(.59*dip)@Rx(-.56*tilt)@M[0,:3,:3]
    s.HR=M[0,:3,:3].copy();s.head=M[0,:3,3].copy()
    s.anchor=M[1,:3,3].copy();s.axes=M[1,:3,:3].copy()
    # Whip the mass of the forearm behind the driving knuckles, curving
    # the centre line only. Opposite bias on recovery. Never skew an elbow.
    m=34 if side==1 else 25
    arc=pulse(t+.98,.81)-.46*pulse(t-1.28,.94)
    for b,r in ((m,.017),(m+1,.031)):
        uv=M[b,:3,:2].T@V(.0,-.63*side,.81*high)*r*arc/.117
        a=c.drive[b,:4]
        x,y=uv+[a[0]-a[1],a[2]-a[3]]
        a[:]=max(x,0.),max(-x,0.),max(y,0.),max(-y,0.)
    # Short perspective recoil, slightly trailing the strike. Keep the
    # camera outside the knuckles, and the gaze clear of the punch line.
    cam=.032*pulse(t-.67,.939)-.014*trail
    c.E+=c.B@V(-.02*through+cam,.009*high*trail-.021*high*through,.103*drive+.055*live)
    c.B=c.B@Rz(.027*side*arc+.012*through)
    dip_cam=.353*pulse(f-2182.,4.69)+.173*pulse(f-2198.9,3.37)
    c.E-=dip_cam*c.B[:,1]
    c.B=c.B@Rx(.59*dip_cam)
    return j,t

def load_muscles(c,w):
    # Joint angles after IK and smear scaling. The two sides of the chest
    # follow their own humerus instead of a shared time oscillator.
    D,M=c.drive,c.bones
    for p in (0,22):
        if M[p+1,3,3]<.5:continue
        torso=M[p+1,:3,:3];ch=D[p+1]
        ch[1]=sat(.70*ch[1]+.30*w)
        for side in (0,1):
            j=p+3+9*side
            up=norm(M[j,:3,2]);lo=norm(M[j+1,:3,2])
            flex=sat(.58*(1.-up@lo))
            reach=sat(up@torso[:,1]);raise_=sat(1.-up@torso[:,2])
            co=sat(.08+.85*reach+.19*raise_)
            ch[2+2*side]=sat(.42*ch[2+2*side]+.43*co+.15*w)
            ch[3+2*side]=sat(.56*ch[3+2*side]+.29*(1.-co)+.15*raise_)
            ch[8+2*side]=sat(.356*ch[8+2*side]+.507*co+.137*w)
            if not p:
                D[j,:4]=.28*D[j,:4]+.72*V(flex*(.65+.35*w),(.21+.79*w)*(1.-flex),
                                            .107+.51*raise_+.303*w,flex)
                D[j+1,0]=sat(.13+.44*flex+.24*w+.105*reach)
                D[j+1,2]=sat((.25+.62*w+.11*flex)*M[j+2,3,3])
            k=j+6
            knee=sat(.62*(1.-norm(M[k,:3,2])@norm(M[k+1,:3,2])))
            press=1.-ramp(.115,.233,M[k+2,2,3])
            D[k,:4]=.49*D[k,:4]+.51*V(sat(.34*press+.416*w+.26*(1.-knee)),
                knee*(.67+.29*w),.29*knee+.66*w*(1.-knee),knee)
            D[k+1,0]=.5*D[k+1,0]+.5*(.09+.21*w+.48*press+.16*knee)

def prep(c):
    if c.key!=486:return
    s=c.S;f=c.f
    a=ramp(486.,489.,f)
    s.p[2]+=a*(.102-.042*pulse(f-490.,2.33)-.019*ramp(516.,530.,f))
    s.lean-=a*(.106+.093*pulse(f-491.,3.27)-.044*ramp(519.,532.,f))
    s.knees[1]=V(.84,.289,.299)
    for side in (-1,1):
        p,B=s.absL[side]
        s.absL[side]=(p+V(.174 if side==1 else -.081,.073*side,0.)*a,B)

def pose(c):
    f,i=c.f,c.key
    if i==570:
        from eighth import lens
        # Retain the line from cheek to shoulder as the forearm swings high.
        a=ramp(571.,580.8,f)
        aim=c.G.head+V(.096-.139*a,-.047,-.107-.031*a)
        lens(c,aim,[-.55+.08*a,-1.,-.33+.153*a],.847+.423*a,44.,.176-.267*a)
    elif i==3743:
        from eighth import lens
        a=ramp(3720.,3882.,f)
        lens(c,V(.015,.0,1.347),[.088,-1.,.062],1.898-.14*a,55.,.006)
    if i in (106,182):
        c.light=.76814-.03638*ramp(164.,203.,f)
    if i==2178:
        j,t=slip(c)
        w=.26+.71*pulse(t+.35,2.14)
    elif i in (486,650,663,815,840,886,4609):
        peaks=(490,512,529,656,666,677,695,834,852,892,4619)
        w=.41+.54*max(pulse(f-h,4.6) for h in peaks)
        if i==663:
            c.E-=c.B[:,0]*.032*pulse(f-664.5,4.25)
        if i==486:
            # Hold the open arc long enough to read the near boot against the sand.
            c.E+=c.B@V(-.039*pulse(f-494.,8.),-.017*pulse(f-492.,5.),.071*pulse(f-492.,7.))
    elif i==4895:
        w=.26+.38*(1.-ramp(4909.,4945.,f))+.36*pulse(f-4898.6,2.7)
        c.E+=c.B@V(.014*pulse(f-4899.3,1.15),-.004*pulse(f-4900.,1.68),.032*pulse(f-4899.9,1.26))
    elif 2574<=f<2816 or 1922<=f<2069 or 1829<=f<1886:
        w=.58+.246*sin(pi*f/5.7)
    else:return c
    load_muscles(c,w)
    return c
