"""A single moving, planted sprint links shots 67 and 68. World units are metres."""
from eighth import lens
from sixth import stroke,curve
from terrain6 import touch
from rig import *
from functools import lru_cache

# 4 strides per second in the reference. Left hand forward on 2720, 2735, 2750, 2765.
period=7.5
mark=2720.-.272*period
speed=.292
radius=3.47
width=2.235
def runcloth(f,u,x,A):
    # Wind across the spine. Preserve panel width and compensate the chest rotation.
    p=2*pi*(f-mark)/period
    bend=ramp(2657.,2665.,f)*(1.-ramp(2693.,2702.,f))
    roll=pulse(f-2766.,5.1)
    wake=np.sin(7*u-1.85*p+x*.9)
    scallop=np.cos(3.1*x+4.4*u-.35*p)
    if f<2713:
        return np.stack([.189*x+u*(.38*x-.26*np.sin(p-4.*u)+.29*bend+.052*wake),
                         .089+u*(1.29+.051*wake+.064*scallop),
                         -.162-.046*x*x+u*(-.665+.163*wake+.098*scallop)],-1)
    # The lower corner lags at the turn. A short pressure pulse follows the pass.
    return np.stack([.189*x+u*(.25*x-.182*np.sin(p-1.36*u)-.069+.064*scallop),
                     .089+u*(1.156+.16*x+.077*scallop+.025*wake),
                     -.162-.046*x*x+u*(-1.12+.37*x+.058*wake+.063*scallop+.211*roll)],-1)

def route(f):
    d=(f-2574.)*speed-25.16
    a=max(0.,min(pi,d/radius))
    x=-1.98-radius*cos(a)
    y=14.55+radius*sin(a)+min(0.,d)-max(0.,d-pi*radius)
    return V(x,y,0.),pi-a

@lru_cache(512)
def landing(n,index):
    pt,ang=route(mark+period*.5*index)
    pos=pt+Rz(ang)@V(.114*n,0.,0.)
    return touch(Person(0,0.),n,pos,ang+.061*n,.121)

def sprint(s,f):
    base,heading=route(f)
    F=Rz(heading)
    dt=(f-mark)/period
    bend=ramp(2657.,2665.,f)*(1.-ramp(2693.,2702.,f))
    sway=cos(dt*2*pi)
    reach=sin((dt-.015)*2*pi)
    shock=pulse(f-2764.,4.1)
    # A quiet head rides the much larger counter-rotation in the thorax.
    s.absL.clear();s.absA.clear();s.girdle={};s.press={};s.contacts={}
    s.set(*base[:2],heading,.868-.045*cos(dt*4*pi),
        .424+.042*cos(4*pi*dt)-.023*shock,-.218*reach,-.047*sway-.223*bend)
    s.p+=.019*sway*F[:,0]
    s.look(-.29*s.twist-.118*bend+.219+.054*shock,-.535*s.lean+.138-.099*shock,.022*sway)
    s.wind=.946+.059*shock
    s.sway=-.22*s.twist-.08*sin(2*pi*dt)-.49*bend
    for n in (-1,1):
        phase=(dt+(.5 if n==-1 else 0.))%1.
        swing=(phase+.5)%1.-.5
        index=round((dt-swing)*2)
        B,M=landing(n,index)
        forward,alt,pitch=stroke(phase)
        position=s.p+F@V(n*(.138+.023*sin(pi*phase)**2),-forward*.906,alt-.884)
        plant=1.-ramp(.092,.188,abs(swing))
        turn=heading+n*(.073+.073*sin(pi*phase))
        if plant>=.99999:
            s.absL[n]=(B,M);s.contacts[n]=index
        else:
            A=mix(position,B,plant)
            yaw=mix(turn,route(mark+period*.5*index)[1]+.061*n,plant)
            pitch=mix(pitch,.121,plant)
            if A[2]<ground(*A[:2])+.325:
                sole,_=touch(s,n,A,yaw,pitch)
                A[2]=max(A[2],sole[2]+.002*(1.-plant))
            s.absL[n]=(A,Rz(yaw)@Rx(pitch))
        s.press[n]=pulse(swing-.024,.084)
        s.girdle[n]=V(0.,-.021*n*reach,.015*(1.-sway*sway))
    s.solve()
    for n,tag in [(-1,'RShoulder'),(1,'LShoulder')]:
        # The elbow leads the return. Never sweep the wrist through the ribcage.
        q=.5+.5*reach*n
        # The glove clears the advancing knee. Maintain world-space lateral clearance
        # even when the bank moves the inside shoulder toward the centre of the suit.
        lead=ramp(.683,.986,q)
        lateral=n*float((s.hands[tag]-s.p)@F[:,0])
        elbow=.334-.071*lead
        hand=.329-.163*lead+.023*pulse(q-.622,.163)
        ux=min(.23,max(.028,elbow-lateral))
        wx=hand-elbow
        arm=norm(V(0.,.322-.389*q,-.181-.144*q))*sqrt(.316**2-ux**2)+V(n*ux,0.,0.)
        fore=norm(V(0.,.011-.313*q,-.241+.337*q))*sqrt(.283**2-wx**2)+V(n*wx,0.,0.)
        wrist=s.hands[tag]+F@(arm+fore)
        s.reach(n,wrist,0,roll=-n*(.73+.157*reach*n),pole=F@arm)

def track_eye(s,f):
    k=ramp(2636.,2689.,f)
    lock=ramp(2660.,2699.,f)
    side=ramp(2612.,2637.,f)*(1.-ramp(2657.,2682.,f))
    yaw=.79+.099*sin(.053*f)+1.001*side
    # A drifting search with a short whip, then the subject catches up to the reticle.
    offset=V((4.78*sin((f-2576.)*.088)+1.43*sin(.139*f)+2.1)*(1.-k),
            (2.94*cos(.093*f)+1.61)*(1.-k),.061)
    offset+=V(.542*sin(.108*f),.31*cos(.117*f),.06*sin(.143*f))*(1.-lock)
    offset=mix(offset,V(1.2+.9*sin(.137*f),.926*cos(.115*f),.13),side)
    aperture=25.91-5.07*k-9.883*lock-10.79*side
    return s.p+offset, [sin(yaw),-cos(yaw),1.52-.826*lock-.925*side], aperture, 56.,.094*(1.-lock)*cos(.079*f)

def cheek(c):
    f=c.f;s=c.S
    # Keep the eye just above the screen centre. Rolling this low camera opens room
    # for two pumping arms, the free corner of the cape and the passing silhouette.
    l=V(.768,-.754,-.684)
    t=s.head+V(.0,.0,-.164)
    lens(c,t,l,width,32.,-.368)
    q=(s.head-c.E)@c.B
    uv=.51+.006*sin(.083*f);v=.599+.012*cos(4*pi*(f-mark)/period)
    c.E+=c.B[:,0]*(q[0]+(uv-.5)*q[2]*36./c.mm)+c.B[:,1]*(q[1]+(v-.5)*q[2]*20.25/c.mm)
    c.focus=-q[2]

arc=curve((2712.,536.,236.,24.),(2750.,352.,129.,21.),(2754.,250.,90.,20.),
          (2757.,178.,62.,19.),(2760.,115.,40.,19.),(2762.,91.,29.,19.),
          (2765.,77.,19.,18.),(2770.,52.,15.,17.),(2776.,24.,19.,15.),(2788.,-98.,46.,13.))

def run10(c):
    if c.key not in (2574,2713):return
    s,g,f=c.S,c.G,c.f
    c.scar=0.;c.scan=0.;c.speed=0.;c.shake=0.;c.fx=None;c.flash=0.
    c.dust.clear();c.flares.clear();c.lines.clear()
    sprint(s,f)
    if c.key==2574:
        # Puffs stay on the previous support marks, not on the following camera.
        idx=math.floor(2.*(f-mark)/period)
        for j in range(6):
            tick=idx-j;t=f-mark-.5*tick*period
            if f-t<2570.:break
            n=1-2*(tick%2)
            P=landing(n,tick)[0].copy()
            P[2]+=.017*t
            P[:2]+=(Rz(route(f-t)[1])@V(.012*t*n,.037*t,0.))[:2]
            c.fog(*P,.124+.079*t,(1.-ramp(3.,22.,t))*(.74+1.13*ramp(.2,3.4,t)))
    else:
        s.solve();cheek(c)
        x,y,d=arc(f)
        P=c.E+c.B@V((x-176.)*36.*d/(352.*c.mm),(99.-y)*36.*d/(352.*c.mm),-d)
        t=ramp(2761.,2771.,f)
        g.set(P[0],P[1],-.71+pi*t,0.,1.36+1.86*t,-.163+.41*t,.23+.63*t)
        g.p=P
        g.absL.clear();g.absA.clear()
        g.look(.17,-.892+.57*t)
        for n in (-1,1):
            g.arm(n,.117*n,-.18-.37*t,-.495+.42*t)
            g.absL[n]=(P+Rz(g.yaw)@Rx(g.lean)@V(.113*n,-.17*n*t,-.767+.121*n*t),
                    Rz(g.yaw)@Rx(g.lean+.42))

def finish10run(c):
    if c.key==2574:
        lens(c,*track_eye(c.S,c.f))
    elif c.key==2713:
        cheek(c)
        f=c.f
        c.lookS=(.29-.986*pulse(f-2765.,5.4),-.21+.911*pulse(f-2764.,6.7),.0,-.127)
        c.drive[0,0]=.05;c.drive[0,5]=-.127
        # The hand and wrist swell together on the crossing exposure.
        for j,n in ((3,-1),(12,1)):
            ph=(f-mark)*2.*pi/period
            w=abs(cos(ph))**3
            c.bones[j+1,:3,:2]*=1.+.117*w
            c.bones[j+2,:3,:3]*=1.+.182*w
            c.bones[j+6,:3,:2]*=1.+.101*w
    return c
