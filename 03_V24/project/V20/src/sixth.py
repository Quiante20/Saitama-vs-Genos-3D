"""Kinetic pass, time in source frames. Positions and shoe contacts are in world metres."""
from acting import *
from terrain6 import plant,touch
from scipy.interpolate import CubicHermiteSpline,PchipInterpolator

def curve(*rows):
    a=np.asarray(rows,float)
    return PchipInterpolator(a[:,0],a[:,1:],extrapolate=True)
# Single-leg cycle measured from a loaded foot, positive distances point forward.
# Peel, far extension, heel recovery, knee drive, extension, claw back to the mark.
stroke=curve((.0, .00,.128,.136),(.074,-.342,.186,.57),(.152,-.55,.331,1.05),
             (.266,-.529,.515,1.36),(.388,-.334,.635,1.48),(.493,-.035,.599,1.17),
             (.626,.259,.442,.74),(.721,.489,.371,.34),(.811,.616,.299,-.067),
             (.899,.46,.158,-.056),(.943,.271,.116,.038),(1.,.0,.128,.136))
pump=curve((0.,.039,-.382,.076),(.108,.304,-.173,.017),(.238,.421,.021,-.066),
           (.34,.355,.016,-.094),(.459,.197,-.231,.011),(.592,-.124,-.415,.125),
           (.708,-.337,-.356,.144),(.791,-.389,-.266,.162),(.898,-.244,-.364,.147),
           (1.,.039,-.382,.076))
def air(h,n,side,fore,up,pitch,turn=.0):
    Y=Rz(h.yaw)
    h.absL[n]=(h.p+Y@V(n*side,-fore,up),Y@Rz(turn)@Rx(pitch))
def shift(h,q):
    h.p+=q
    for side,(A,M) in h.absL.items():h.absL[side]=(A+q,M)
    for n,(W,hnd,r,R,P) in h.absA.items():h.absA[n]=(W+q,hnd,r,R,P)
def delta(h,n,x,y,z,turn=0.):
    if n in h.absA:
        w,kind,roll,r,p=h.absA[n]
        h.reach(n,w+Rz(h.yaw)@V(x,-y,z),kind,roll+turn,None if r is None else r@Rz(turn),p)
    else:
        v,k,r=h.arms.get(n,(V(.041*n,.002,-.575),0,.0))
        h.arms[n]=(v+V(x,-y,z),k,r+turn)
def run(h,f,base,direction,speed,period,mark):
    """Each foot has its own world mark. The hip moves over it during support."""
    F=Rz(direction)
    def route(t):
        return base-F[:,1]*(speed*(t-mark))
    dt=(f-mark)/period
    step=dt%1.;cycle=(dt+.17)% .5-.17
    x,y,_=route(f)
    # Extensor compression follows heel contact. Takeoff is quick, flight has a round apex.
    compression=exp(-((cycle-.001)/.071)**2)
    push=exp(-((cycle-.067)/.061)**2)
    sway=cos(2*pi*step)
    power=sin(2*pi*(step+.007))
    h.absL.clear();h.absA.clear();h.girdle={}
    h.set(x,y,direction,.871-.095*compression+.088*cos(4*pi*(step-.257))*.36,
       (.812 if h.b else .472)+.117*compression-.039*push,
       -power*(.33 if h.b else .463),-.083*sway)
    h.p+=.025*sway*F[:,0];h.aim=V(-.272*h.twist,-.658*h.lean-.029,.017*sway)
    h.wind=1.048+.067*push;h.sway=.177*sin(2*pi*(step-.1))
    h.press={};h.contacts={}
    for n in (-1,1):
        ph=(dt+(.5 if n==-1 else 0.))%1.
        swing=(ph+.5)%1.-.5
        t0=f-period*swing
        # Point the shoe down at push-off, close under the hip. No camera-relative feet.
        anchor=route(t0)+n*.122*F[:,0]
        yshoe=direction+n*.073
        forward,alt,pitch=stroke(ph)
        loc=h.p+F@V(n*(.132+.031*sin(pi*ph)**2),-forward,0.)
        fall=ramp(.908,.945,ph);toe=1.-ramp(.072,.144,ph);p=max(toe,fall)
        P=h.p+V(*(loc-h.p)[:2],alt-.902)
        if p>.0 or alt<.29:
            we=sat((swing+.064)/.142)
            B,M=touch(h,n,anchor,yshoe,.164)
            C=mix(P,B,p)
            C[2]=max(ground(*C[:2])+.109+max(.0,.163*sin(pitch),-.066*sin(pitch)),C[2])
            pose=mix(pitch,.164,p)
            A=mix(C,B,p)
            if p<.99999:
                sole,_=touch(h,n,A,yshoe,pose)
                A[2]=max(A[2],sole[2])
            h.absL[n]=(A,Rz(yshoe)@Rx(pose))
        else:
            h.absL[n]=(P,Rz(yshoe+n*.139*sin(pi*ph))@Rx(pitch))
        h.press[n]=pulse(swing-.024,.063)
        if p>.99999:h.contacts[n]=round(t0,3)
        forward,up,cross=pump((ph-.019)%1.)
        h.girdle[n]=V(-n*.006,-.019*forward/.421,.014*abs(forward/.421))
        # Upper arms swing with the spine, forearms catch up on a shorter arc.
        tag='L' if n>0 else 'R'
        h.arm(n,n*cross,forward,up)
    h.solve()
    for n,side in ((1,'L'),(-1,'R')):
        ph=(dt+(.5 if n==-1 else 0.))%1.
        a,b,d=pump((ph-.019)%1.)
        shoulder=h.hands[side+'Shoulder']
        if h.b:a=a*.902-.108;b-=.054
        wrist=shoulder+F@V(n*d,-a,b)
        h.reach(n,wrist,0,roll=-n*(.39+.176*sin(2*pi*ph)),pole=F@V(n*.48,.613,-.913))
def runner(h,t,studying=False):
    if h.b:run(h,t,V(1.09,1.79,0),pi-.183,.452,10.72,1932.3)
    else:run(h,t,V(-1.06,1.943,0),pi+.222,.438,11.4,1931.)
def pursuit(c):
    f=c.f;s,g=c.S,c.G
    a=ramp(1949.,1968.,f)
    for h,off,away in ((s,0.,-1.),(g,1.65,1.)):
        # Break the last stride at toe-off, then leave the ground on two tangents.
        t0=1953.8 if h is s else 1953.74
        runf=min(f,t0+1.145)
        runner(h,runf)
        if f>t0:
            dt=f-t0
            k=ramp(.15,3.4,dt);arc=dt*.267-.91*h.b
            q=V(away*(-.177*dt+.78*sin(arc)*k),.527*dt,.16*dt+.068*dt*dt)
            q[1]+=.96*away*ramp(6.1,13.1,dt)-.443*(runf-t0)
            shift(h,q)
            h.lean-=.43*k;h.twist+=away*.354*k;h.bank+=away*.327*k
            h.aim[1]-=.34*k;h.wind=1.247
            for n in (-1,1):
                A,R=h.absL[n]
                to=h.p+Rz(h.yaw)@V(n*.178,-n*.241,-.61-.149*n)
                h.absL[n]=mix(A,to,k),R@Rx(.45*k)
            h.contacts={}
    c.lines.clear();c.flares.clear();c.dust.clear()
    for h in (s,g):
        for t in (np.arange(1931.,1954.1,5.7) if not h.b else np.arange(1932.3,1954.2,5.36)):
            dt=f-t
            if -.23<dt<11.:
                a0=Rz(pi-.183 if h.b else pi+.222)
                pt=(V(1.09,1.79,0.)-a0[:,1]*.452*(t-1932.3)) if h.b else (V(-1.06,1.943,0.)-a0[:,1]*.438*(t-1931.))
                c.fog(pt[0],pt[1]-.071*dt,.064+.023*dt,.105+.079*dt,1.44*window(dt,-.3,.95,3.,11.))
    # Ground rush, widen into the Y and whip vertically into the sky.
    follow=(f-1929.)*.341
    lift=ramp(1945.,1967.,f)
    c.frame(V(-.103,1.53+follow,.846+4.871*lift),
        [.018,-1.,.583*(1.-ramp(1929.,1943.,f))-.985*lift],
        5.439+6.581*ramp(1934.,1953.,f)+6.9*lift,29.-7.*a,.09*sin(.214*(f-1929.))-.103*lift)
    c.shake=.004+.017*pulse(f-1954.,1.234)
    c.speed=.446+.267*ramp(1943,1954,f)
    def wake():
        p=g.p
        for sign in (-1,1):
            a=g.hands[('L' if sign>0 else 'R')+'Shoulder']+g.flat@V(.044*sign,.11,.069)
            c.ray(a,a+V(.079,-.882-.97*lift,.154-.548*lift),.047,.481)
    c.fx=wake

def movement(c):
    i=c.key;s=c.S;g=c.G;f=c.f;u=c.progress
    if i==1929:pursuit(c)
    elif i==1829:
        load=ramp(1828.,1841.,f);low=ramp(1855.,1865.,f)
        push=ramp(1867.1,1876.7,f);spring=ramp(1864.,1872.,f)
        rise=ramp(1868.,1876.,f)
        g.set(-.12+.055*load,2.07-.123*load-.088*low-.26*spring-10.7*push**3,
            .057-.142*spring,.771-.081*load-.109*low+.176*spring+.459*rise,
            .526+.105*load+.184*low+.446*spring,.167-.24*low-.169*push,-.064*load+.119*spring)
        g.look(-.043+.119*spring,-.393-.387*spring,-.046)
        g.press={}
        for n in (-1,1):
            off=1868.8+1.38*n
            q=ramp(off,off+3.75,f)
            A,M=touch(g,n,V(.37*n-.09,1.92-.183*n,0),.302*n,.064)
            to=g.p+V(.174*n,.396-.264*n,-.346+.026*n)
            to[2]=max(to[2],.327)
            heel=mix(A,to,q)
            if q>.001 and q<1.:heel[2]=max(heel[2],touch(g,n,heel,.302*n,.064+.963*q)[0][2])
            g.absL[n]=(heel,M@Rx(.963*q))
            g.press[n]=pulse(f-off,2.93)
            # Hands hang through the compression. Elbows trail as the torso departs.
            g.arm(n,n*(.25-.047*low+.082*spring),.101-.062*load-.357*spring,-.336+.115*low+.152*push,1,n*.19)
        c.frame(V(-.023,1.28,1.071),[-.094,-1.,-.131],4.568-.613*load+.81*push,32.,.125)
        c.dust.clear();c.flares.clear();c.lines.clear()
        def ignition():
            for n in (-1,1):
                p=g.hands['LShoulder' if n>0 else 'RShoulder']+g.axes@V(.036*n,.117,.026)
                c.ray(p,p+V(.113*n,.489+1.569*push,1.22+.69*low-.787*spring),.081+.038*low,.761+.711*push)
                c.glow(p,.137+.057*spring)
        c.fx=ignition
        for n in (-1,1):
            c.fog(n*(.81+.873*push),2.51,.15,.411+.645*push,.454+.83*push)
        c.shake=.004+.036*pulse(f-1873.,1.88)
        c.blast=.178+.406*push;c.light=.916;c.debris=.598*window(f,1868.,1874.,1881.,1886.)
        c.speed=.217+.848*push
    elif i==1902:
        strain=pulse(f-1905.8,1.422)
        s.p[2]-=.072*strain;s.bank-=.115*strain;s.aim[1]+=.073*strain
        s.wind=.37+.799*ramp(1905.,1908.,f)
        delta(s,-1,-.034,.187*strain,.072*strain)
    elif i==1922:
        p=(f-1922.)/7.
        for h,b in [(s,-1.),(g,1.)]:
            h.yaw=pi-b*.18
            h.p=V(.816*b+.99*b*p,-4.89+10.78*p-.833*b,1.02+.211*sin(pi*p))
            h.lean=1.08+.21*b;h.twist=b*(.34-.681*p);h.bank=.112*b
            h.aim[1]=-.73
            for n in (-1,1):
                q=n*b*(.98-1.27*p)
                air(h,n,.153,-.312+.319*q,-.368-.156*q,.879-.442*q)
                h.arm(n,n*.123,-.221-.249*q,-.173+.13*q)
        c.frame(V(0.,.13,1.141),[.359,-.633,1.11],12.39,32.,.585)
    elif i==1969:
        # Bank into each turn. The body follows the horizontal tangent, the gaze leads it.
        th=u*2.446*pi
        for h,a,b in ((g,th-.427,1.),(s,th,-1.)):
            d=V(6.19*cos(a),-3.689*sin(a),4.22*cos(2.04*th))
            v=atan2(d[0],-d[1]);up=math.atan2(d[2],np.linalg.norm(d[:2]))
            h.yaw=v;h.lean=1.178+.169*b-.68*up
            h.bank=-.391-.212*sin(a+.39);h.twist=.527*sin(1.32*a-.27)
            h.look(-.163-.27*h.twist,-.778-.42*up,.181)
            for n in (-1,1):
                k=.5+.5*n*sin(1.62*a+.61*b)
                air(h,n,.157+.086*k,-.659+.57*k,-.288-.19*k-.075*sin(a),1.12-.44*k)
                h.arm(n,n*(.091+.071*k),.338-.824*k,-.241+.19*k+.076*n)
            h.sway=.431*cos(a);h.wind=1.219
        shift(g,V(-.291,-.786,.112)*pulse(f-2002.19,5.28))
        centre=(g.p+s.p)*.5
        swing=ramp(1974.,1998.,f)
        track=.486+.303*pulse(f-2010.,8.63)
        camTarget=V(centre[0]*track,centre[1]*track,centre[2]-.372)
        c.frame(camTarget,[.245+.32*sin(u*5.311),-.47,-1.51],
            17.641-7.372*pulse(f-2012.,6.36),24.63,-.618+1.26*u)
        c.fx=lambda:c.ray(g.p,g.p-2.45*norm(V(6.19*cos(th-.427),-3.689*sin(th-.427),4.22*cos(2.04*th))),.103,1.02)

    elif i in (2020,2058,2069):
        # Both cross the sides of the lens then dive toward the same patch of stone.
        approach=ramp(2026.,2042.,f);out=ramp(2036.,2042.,f)
        smash=ramp(2039.,2044.,f);dust=ramp(2041.,2059.,f)
        fly=ramp(2041.,2051.,f)
        s.set(-4.314+3.279*approach-6.55*fly,-6.319+6.328*approach+6.37*fly,3.746+.39*fly,
              2.927-2.081*approach+3.193*fly,1.122-.328*fly,-.538+.914*fly,.44-.78*out)
        s.look(.462,-.657,.147);s.wind=1.203;s.sway=-.348+.42*fly
        g.set(4.121-4.032*approach,-6.315+6.451*approach,2.61-.26*smash,
              3.03-2.18*approach-.271*smash+.103*ramp(2048.,2057.,f),
              1.241-.236*smash,-.412+.892*smash,-.351+.435*smash)
        g.look(-.166,-.251-.114*smash,-.124)
        for n in (-1,1):
            air(s,n,.166,-.137+n*(.311-.583*fly),-.433+.068*n,.761)
            s.arm(n,.133*n,-.085-.389*n*(1.-1.67*fly),-.173+.17*n)
            aim=mix(g.p+Rz(g.yaw)@V(.224*n,.44,.093-.257*n),V(.102-.446*n,.143+.293*n,.132),smash)
            g.absL[n]=(aim,Rz(g.yaw)@Rx(1.12-.98*smash))
        g.arm(-1,-.046,.471-.416*smash,-.166-.251*smash)
        g.arm(1,.11,-.451+.418*smash,-.057-.311*smash)
        if f>2044:s.on=False
        c.lines.clear();c.flares.clear();c.dust.clear();c.fx=None
        if i==2020:
            c.frame(V(.0,-6.+6.*ramp(2020.,2041.,f),.959-.83*out),[.071,-1.,1.617-.734*approach],9.942-2.21*approach+3.211*dust,32.,.231-.34*approach)
            c.shake=.063*pulse(f-2042.,1.722)+.011*dust
            c.speed=.798-.473*smash
            if f<2045:c.fx=lambda:jets(c,g,V(2.422,-2.226,1.217),.671)
        else:
            c.frame(V(.131,.0,.347),[.401,-.633,.776],4.929-1.121*u,39.,-.267)
            c.flash=window(f,2055.,2059.,2065.,2071.)*.603
        for k in range(6):
            a=pi*k/3.;r=.117+(1.474+.553*sin(k))*dust
            c.fog(r*cos(a),r*sin(a),.127+.477*dust,.287+1.231*dust,1.873*smash*(1.-.891*ramp(2064.,2082.,f)))
        c.debris=.89*window(f,2040.,2044.,2070.,2085.)
    elif i==2089:
        s.aim[1]-=.107*ramp(2094.,2098.,f);s.bank+=.083*pulse(f-2099.,3.04)
    elif i in (2106,2148):
        k=ramp(2107.,2118.,f) if i==2106 else ramp(2149.,2166.,f)
        q=pulse(f-(2117. if i==2106 else 2159.),4.21)
        g.twist+=.291*(k-.5);g.aim[0]-=.09*(k-.5);g.bank+=.128*q
        for n in (-1,1):
            air(g,n,.196,n*(.211+.16*q)-.054,-.614-.162*n*(1.-2.*k),.541+.219*n)
            if i==2106:delta(g,n,.042*n*q,.127*n*q,.177*n*q,-.24*q)
            else:g.arm(n,.15*n,-.277+.491*k*n,-.194+.197*q*n)

    elif i==2178:
        # Nine photographed extensions. Frames with duplicated drawings share a pose.
        attacks=(2182.,2191.,2199.,2208.,2217.,2228.,2238.,2247.,2256.)
        closed=(.016,.004,.039,.052,.073,.067,.037,.076,.041)
        creep=ramp(2187.,2227.,f)
        closure=.262*creep
        weight=0.;thrust=0.;avoid=0.;sink=0.;lift=0.
        for j,t in enumerate(attacks):
            n=(-1)**j
            closure+=closed[j]*pulse(f-t-.1,1.602)
            weight+=n*pulse(f-t+1.436,2.092)
            thrust+=n*pulse(f-t+.21,1.33)
            avoid+=n*pulse(f-t+1.111,2.384)
            sink+=pulse(f-t+2.726,1.361)
            lift+=pulse(f-t-.292,1.439)
        shift(g,V(-closure,.025*weight,-.049*sink+.018*lift))
        # Hips steer before the torso. Elbow drops at the back of the recovery arc.
        g.yaw-=.103*weight;g.twist+=.134*weight-.042*thrust
        g.lean+=.057*sink;g.bank-=.041*weight
        g.aim+=V(.104*weight,-.061*sink,.033*thrust)
        g.girdle={};g.press={}
        for n,tag in ((-1,'R'),(1,'L')):
            rel=Rz(g.yaw)
            drive=max(.0,thrust*n);prep=max(.0,weight*n)
            g.press[-n]=sat(.537*prep+.634*drive)
            g.girdle[n]=V(-n*.006*drive,-.021*drive+.016*max(.0,-n*weight),.014*drive)
            w,mode,roll,r,p=g.absA[n]
            # Return under the next arm, open the elbow before the counter.
            recoil=sum(window(f,t+.61,t+3.19,t+4.21,t+7.21) for j,t in enumerate(attacks) if n==(-1)**j)
            w=w+V(-.039*drive+.056*recoil,-n*(.059*prep+.027*recoil),.132*recoil+.04*prep)
            r=r@Rz(-n*(.362*(1.-drive)+.122*recoil))
            g.reach(n,w,mode,align=r,pole=V(.327,-n*(.94+.181*recoil),-.489-.41*recoil))
            g.leg(n,.271,-.253*n+.136*weight,.009+.114*max(.0,n*weight),.12+.226*prep)
        # Move out of the threatened plane, with no counter-punch from Saitama.
        s.p+=V(-.024*abs(avoid),.048*avoid,-.037*sink)
        s.bank+=.09*avoid;s.lean-=.05*lift
        s.aim[0]+=.141*avoid;s.aim[1]+=.064*lift;s.aim[2]-=.068*avoid
        s.sway+=.348*avoid
        for n in (-1,1):
            delta(s,n,n*.019,-.027*lift+.067*n*avoid,-.024*avoid*n,.216*avoid)
        c.speed+=.147*abs(thrust)
    elif i==2312:
        twist=ramp(2314.,2323.,f);coast=ramp(2321.,2345.,f)
        g.lean+=.216*twist-.103*coast;g.twist+=.268*twist-.146*coast
        g.aim[0]-=.17*twist
        delta(g,-1,-.031,-.083*coast,.17*twist-.21*coast,.486*coast)
        delta(g,1,.041,.361*twist,-.045-.021*coast)
    elif i==2351:
        finish=pulse(f-2359.,4.41);coast=ramp(2360.,2404.,f)
        g.twist-=.273*finish-.264*coast;g.lean+=.114*finish-.099*coast
        g.bank+=.116*coast;g.aim[0]-=.106*coast
        delta(g,1,.132*coast,-.104*coast,-.187*coast,.219*coast)
        delta(g,-1,-.051*finish,.164*coast,.084*finish-.168*coast)
        for n in (-1,1):air(g,n,.29,-.257+.277*n,-.313-.142*n-.169*coast,.743)

    elif i==0:
        for n in (-1,1):
            q=pulse(f-(18.+3.*n),5.6)-.393*pulse(f-(25.+3.*n),4.67)
            delta(g,n,.024*n*q,.023*q,.016*q,n*.23*q)
        g.bank+=.058*pulse(f-29.,12.)
    elif i==72:
        load=pulse(f-91.,3.73)
        g.lean+=.109*load;g.bank+=.059*pulse(f-89.,5.1)
        g.p[2]-=.047*load
    elif i in (106,182,263):
        h=s if i==263 else g
        rise,drop={106:(132,158),182:(225,241),263:(274,287)}[i]
        q=ramp(rise-9,rise+3,f)-.786*ramp(drop-3,drop+5,f)
        h.aim[1]-=.048*q;h.aim[0]+=.027*q
        h.girdle={n:V(.002*n,-.006*q,.014*q) for n in (-1,1)}
        for n in (-1,1):delta(h,n,.021*n*q,-.037*q,.019*q,n*.082*q)
    elif i in (297,363):
        wind=ramp(331.,367.,f)
        recoil=pulse(f-370.,6.24)+.377*pulse(f-387.,4.44)
        g.lean+=.074*wind-.113*recoil;g.bank+=.064*recoil
        g.p[2]-=.065*wind+.075*recoil
        for n in (-1,1):
            delta(g,n,.052*n*wind,-.067*wind,.073*recoil,n*.136*wind)
            plant(g,n,V(-.293*n,.163*n,0.),-2.77+n*.251,.074)
    elif i in (395,428):
        load=pulse(f-424.7,3.16)
        fly=ramp(425.9,432.7,f);reach=ramp(433.,440.,f)
        g.p[2]+=-.106*load+.127*fly
        g.bank+=.187*load-.109*reach;g.lean+=.164*load+.103*reach
        g.aim[1]-=.086*load
        for n in (-1,1):
            delay=426.13+1.02*n
            k=ramp(delay,delay+5.36,f)
            A,M=touch(g,n,V(.413*n,3.32-.164*n,.0),.281*n,.031)
            g.absL[n]=mix(A,g.p+V(n*.166,.379+.24*n-.22*n*reach,-.291-.076*n-.146*reach),k),M@Rx(1.032*k)
            delta(g,n,.041*n*fly,.103*load-.143*fly,.126*reach-.114*load,.326*reach*n)
    elif i==450:
        lead=pulse(f-458.,3.817)
        s.aim[0]-=.104*lead;s.aim[2]+=.046*ramp(458.,469.,f)
        s.bank-=.063*ramp(461.,474.,f)
    elif i==477:
        approach=ramp(477.,485.59,f)
        g.p[1]-=2.967*approach**2;g.p[2]+=.081+.238*approach
        g.p[0]-=.24*approach
        g.twist=.302-.535*approach
        g.bank=.182-.349*approach
        for n in (-1,1):
            air(g,n,.146,-.413-.233*n*approach,-.249+.161*n*approach,.93)
            g.arm(n,.298*n,-.315,-.058-.104*n*approach)
        s.lean+=.293*approach;s.p[2]-=.136*approach
        s.aim[1]-=.161*approach;s.sway=.404*approach
    elif i==486:
        wind=pulse(f-487.,1.74);snap=ramp(487.1,490.,f)
        hold=ramp(491.,529.,f);drag=ramp(527.,533.5,f)
        g.twist+=.291*wind-.139*snap+.158*drag
        g.lean+=.154*wind-.082*drag;g.bank-=.118*hold
        A,M=g.absL[-1]
        A=A+V(.153*wind-.073*drag,.109*wind+.215*drag,.126*wind-.033*drag)
        g.absL[-1]=A,M@Rz(-.233*wind+.253*drag)
        a,Q=g.absL[1];g.absL[1]=a+V(.092*snap,.062*snap,.103*snap-.123*drag),Q@Rx(.417*snap)
        delta(g,-1,-.064*wind,.071*wind-.234*snap,.124*snap,.281*snap)
        delta(g,1,.074*snap,.136*drag,.161*snap-.177*drag,-.4*drag)
        s.bank+=.211*snap-.116*drag;s.p[2]-=.119*pulse(f-493.,4.66)+.061*hold
        s.aim[1]+=.131*snap-.167*drag
        for n in (-1,1):delta(s,n,n*.062*snap,-.072*snap,.151*snap-.095*drag,n*.132*drag)
    elif i in (535,549,570,582,604):
        # Look through a change of direction before moving the shoulders.
        for t,n in ((538,1.),(562,-1.),(578.,1.),(595.,-1.),(614.,1.),(627.,-1.)):
            head=pulse(f-t+3.57,3.19)
            body=pulse(f-t+1.184,2.735)
            follow=pulse(f-t-1.436,3.074)
            g.aim[0]+=n*.164*head-.075*n*body
            g.twist-=.193*n*body;g.bank+=.091*n*follow
            delta(g,int(n),.069*n*head,.094*body,-.067*head+.078*follow,n*.423*follow)
            delta(g,int(-n),-.053*n*body,-.091*body,-.089*follow,-.186*n*follow)
    elif i==633:
        turn=ramp(634.,646.,f);pull=ramp(641.,650.,f)
        g.yaw+=.563*sin(2.*pi*u);g.twist-=.564*sin(2.*pi*u-.724)
        g.bank+=.294*sin(pi*u);g.lean+=.138*pull
        g.aim[0]+=.473*(1.-2.*turn)
        air(g,-1,.21,-.124-.326*pull,-.441-.184*turn,.74)
        air(g,1,.221+.118*turn,.281+.292*turn,-.32+.433*turn,.39-.708*turn)
        for n in (-1,1):delta(g,n,n*.146*sin(pi*u),-.019,.151*n*sin(pi*u),n*.278*u)
    elif i in (650,663):
        reach=ramp(657.,670.,f);kick=pulse(f-683.,11.88);brace=ramp(697.,708.,f)
        g.twist+=.169*reach-.292*brace;g.lean+=.119*brace-.129*kick
        g.aim[1]-=.081*reach
        for n in (-1,1):
            delta(g,n,n*.087*reach,.131*brace,-.071*kick+.033*n*reach,n*.217*brace)
            if n in g.absL:
                a,R=g.absL[n]
                g.absL[n]=(a+V(-.051*n*brace,.089*n*kick,.089*kick+.144*brace),R@Rx(.291*brace))
        s.aim[0]+=.141*reach;s.aim[1]-=.091*kick;s.bank-=.094*brace
    elif i==710:
        s.aim[1]-=.173*ramp(718.,732.,f)-.044*ramp(738.,746.,f);s.aim[2]+=.069*ramp(712.,746.,f)
    elif i==750:
        g.bank+=.177*sin(pi*u);g.lean+=.117*pulse(f-778.,5.4)
        for n in (-1,1):
            air(g,n,.257,-.153+n*.327,-.457+.12*n,.79)
            delta(g,n,.081*n*u,.103*u,-.063*u,n*.316*u)

    elif i in (815,840,870):
        # Fold calf, lift thigh, then whip the foot to the vertical extension.
        prep=ramp(816.,824.,f);whip=ramp(824.,831.,f)
        recoil=pulse(f-833.4,2.15);curl=ramp(862.,883.,f)
        a,R=g.absL[1]
        mid=g.p+V(.294,-.194,-.112)
        k=prep*(1.-whip)
        a=mix(a,mid,k)+V(.022*recoil,.044*recoil,-.041*recoil-.086*curl)
        g.absL[1]=a,R@Rx(.316*k-.134*recoil+.247*curl)
        air(g,-1,.147,-.17-.224*whip,-.491-.154*whip+.077*curl,.682+.347*whip)
        g.twist-=.226*k-.103*whip;g.bank+=.103*k-.082*whip
        g.lean+=.206*k-.117*recoil+.079*curl;g.aim[1]-=.127*k
        delta(g,-1,-.137*whip,.231*k,-.094*k+.109*whip,.439*whip)
        delta(g,1,.09*k,-.125*k,.134*k-.17*whip,-.294*whip)
    elif i==886:
        k=ramp(886.,897.,f);fall=ramp(896.,908.,f)
        g.twist+=.392*k-.348*fall;g.lean+=.157*fall
        delta(g,-1,.137*k,.111*k,-.202*fall,.318*k)
        delta(g,1,.072*fall,-.269*k,.074*fall)
        a,R=g.absL[1];g.absL[1]=a+V(.058*k,.06*fall,.183*k*(1.-fall)),R@Rx(-.424*k)
    elif i in (910,941,989):
        hit=pulse(f-914.,3.2);settle=ramp(920.,940.,f)
        g.p[2]-=.132*hit-.026*settle
        g.lean+=.231*hit-.04*settle;g.twist-=.148*hit;g.aim[1]-=.134*hit
        for n in (-1,1):
            delta(g,n,.062*n*hit,.089*hit,.108*hit)
            plant(g,n,V(.412*n,-.287*n,0.),.331*n,.082)
    elif i==999:
        t=ramp(1001.,1023.,f);r=pulse(f-1024.,3.754)
        s.lean+=.162*t-.087*r;s.aim[1]-=.142*t
        for n in (-1,1):delta(s,n,.078*n*t,.033*t,.09*r+.057*t,.18*n*t)
    elif i in (1053,1082,1093,1136):
        q=pulse(f-1088.,5.561);r=pulse(f-1096.,3.22);br=ramp(1093.,1102.,f)
        g.lean+=.143*q-.197*r;g.bank+=.094*q-.086*r;g.p[2]-=.063*q+.057*r
        g.twist+=.193*q-.156*r;g.aim[1]-=.076*q
        delta(g,-1,-.063*br,-.148*br,.071*r,.386*br)
        if i==1093:
            for n in (-1,1):plant(g,n,V(-1.785+n*.39,n*.319,0.),1.431+n*.316,.147 if n<0 else .0)
        if i==1136:
            k=ramp(1136.,1146.,f);s.twist=.55-.76*k;s.lean-=.444*k
            for n in (-1,1):
                air(s,n,.191,.394*n-.069,-.439+.166*n*(2.*k-1.),.684+.191*n)
                s.arm(n,n*.112,-.371*n*(2*k-1.),.061+.127*n)
            s.wind=1.31;s.sway=.481
    elif i in (1298,1341,1454,1529,1593,1652,1677,1683,1787):
        h=s if i in (1341,1787) else g
        t={1298:1324,1341:1374,1454:1501,1529:1553,1593:1635,1652:1661,1677:1682,1683:1701,1787:1819}[i]
        long=i in (1298,1341,1454,1529,1593,1683)
        d=(f-t)/(2.67 if long else 1.)
        k=pulse(d,5.82);lag=pulse(d-3.73,4.291);flip=1 if i in (1298,1454,1652,1787) else -1
        h.twist+=flip*.112*k;h.lean-=.064*lag*flip;h.aim[0]-=flip*.093*pulse(d+2.4,4.78)
        h.girdle={}
        for n in (-1,1):
            lift=pulse(d-1.536*flip*n,4.8)
            h.girdle[n]=V(.0,-.016*lift,.011*k)
            delta(h,n,.041*n*lift,.037*flip*n*lag,.046*lift*flip,n*.277*lag)
        if i==1683:
            g.p[2]-=.074*lag
            for n in (-1,1):plant(g,n,V(.379*n,1.477-.198*n,0.),.163+.153*n)

    elif i in (2411,2519,2544):
        hunt=pulse(f-2481.1,3.3)-.612*pulse(f-2496.9,4.24)
        g.aim[0]+=.157*hunt;g.aim[2]+=.051*pulse(f-2502.,5.23)
        g.twist+=.163*ramp(2489.,2506.,f)
        g.aim[1]-=.055*pulse(f-2539.,3.63)
    elif i==2713:
        ready=ramp(2713.,2738.,f);hair=pulse(f-2749.,3.393)
        slip=ramp(2744.,2752.,f);release=ramp(2753.,2786.,f)
        s.lean+=.132*ready-.098*release;s.twist+=.186*ready-.39*slip
        s.aim[0]-=.192*pulse(f-2741.,4.6);s.bank-=.131*hair
        for n in (-1,1):
            k=pulse(f-2739.-3.1*n,9.11)
            delta(s,n,n*.076*k,.226*n*k,-.109*release+.129*hair,n*.177*slip)
        s.wind=.671+.46*slip;s.sway=.471+.327*hair
        g.p[0]+=1.38-.867*slip;g.lean+=.149*slip
        for n in (-1,1):
            air(g,n,.139,-.521+.131*n,-.309+.109*n,.973)
            delta(g,n,n*.083*slip,.112*n*hair,.076*slip,n*.149*hair)
    elif i==2788:
        # First boot catches the fall, then the outside knee brakes the lateral travel.
        down=ramp(2789.,2799.,f);load=pulse(f-2801.,2.87)
        catch=ramp(2795.,2801.,f);settle=ramp(2804.,2816.,f)
        g.set(.227-.182*down-.119*catch,-.181+.256*down,3.016+.121*down,
              .604+1.967*(1.-down)-.159*load-.115*settle,
              .296+.51*catch+.265*load-.15*settle,-.341+.468*catch,-.203*down+.317*catch)
        g.look(-.176,.164*catch,-.131*down)
        g.press={}
        for n in (-1,1):
            k=ramp(2792.8+n*1.71,2798.+1.1*n,f)
            p,M=touch(g,n,V(-.459*n,.058+.232*n,0.),3.119+n*.476,.028)
            start=g.p+V(-.274*n,.126*n,-.552+.211*n)
            start[2]=max(start[2],p[2]+.171)
            g.absL[n]=mix(start,p,k),M@Rx(.661*(1.-k))
            g.press[n]=pulse(f-(2799.+1.52*n),2.453)
            g.arm(n,.126*n+.162*n*down,-.311+.461*catch-.263*settle,-.052-.316*catch,0,-n*.274*catch)
        c.frame(V(.0,.113,.492+.213*(1.-down)),[.256,-1.,-.167],2.358+.411*load+.217*down,23.,-.189+.063*catch)
        c.shake=.023*pulse(f-2799.,1.11)+.014*pulse(f-2802.,1.47)
        c.dust.clear();c.flares.clear();c.lines.clear();c.fx=None
        for n in (-1,1):
            a=ramp(2796.+n,2815.,f)
            c.fog(-n*(.513+.344*a),.318,.076+.091*a,.109+.479*a,.88*window(f,2796.+n,2801.+n,2807.,2816.))
    elif i==2816:
        for n in (-1,1):
            t=ramp(2822.+n*6.,2858.+n*3.,f)
            delta(s,n,.141*n*t,-.094*t,-.233*t,n*.357*t)
        s.bank+=.143*pulse(f-2824.,6.481)
    elif i in (2862,2889):
        for n in (-1,1):
            catch=ramp(2866.+n,2883.+n,f)
            lock=sum(pulse(f-t-.351*n,1.382) for t in (2885.,2897.,2904.,2911.,2955.))
            delta(g,n,.045*n*(1.-catch),-.021*lock,.031*lock-.034*n*(1.-catch),n*(.312*(1.-catch)-.081*lock))
        g.lean+=.076*pulse(f-2884.,4.16)-.049*ramp(2955.,2964.,f)
    elif i in (2965,3026):
        jerk=pulse(f-2970.,3.093)+.396*pulse(f-3033.,5.17)
        g.lean-=.193*jerk;g.twist-=.156*jerk;g.aim[1]+=.049*jerk
        for n in (-1,1):delta(g,n,.023*n*jerk,-.056*jerk,.031*jerk,n*.178*jerk)
    elif i==3128:
        # Return to the established tangent at each tap. Withdraw on the outward normal only.
        a=window(f,3143.,3148.,3150.,3154.)+.8*ramp(3163.,3172.,f)
        W,H,r,R,p=s.absA[-1];s.reach(-1,W+g.axes[:,1]*.032*a,H,r,R,p)
        s.aim[1]+=.063*a
    elif i in (3172,3256):
        k=pulse(f-3182.,4.39);whip=ramp(3248.,3261.,f)
        g.aim[0]-=.197*k;g.aim[2]-=.097*whip;g.twist+=.139*pulse(f-3188.,6.41)
        delta(g,-1,-.093*whip,-.033*whip,.061*whip,-.314*whip)
        s.aim[0]-=.096*ramp(3192.,3212.,f)

    elif i==3262:
        take=ramp(3262.,3271.,f);b=ramp(3272.,3291.,f);planting=ramp(3280.,3291.,f)
        load=pulse(f-3291.,3.381)
        s.p[0]=-.29-4.841*(.772*take+.228*b)
        s.p[2]=.766+.461*(1.-planting)+.289*sin(pi*b)-.148*load
        s.lean=-.291+.782*b;s.twist=.421-.693*b;s.aim[1]=-.082-.269*b
        for n in (-1,1):
            A,R=touch(s,n,V(-5.154-.252*n,-.311*n,.0),-1.551+n*.266,.031)
            to=s.p+V(.173+.27*n,-.184*n,-.361+.162*n)
            s.absL[n]=mix(to,A,planting),R@Rx(.773*(1.-planting))
            s.arm(n,.118*n,-.263+.431*b*n,-.137-.219*b)
        s.wind=.94;s.sway=.641-.992*b
        g.lean+=.226*pulse(f-3266.,3.24);g.twist+=.267*take-.447*b
        for n in (-1,1):delta(g,n,.045*n*b,-.183*b,-.142*b)
    elif i==3316:
        land=ramp(3341.,3357.,f);low=pulse(f-3358.,4.913);stand=ramp(3365.,3418.,f)
        s.p[2]=.634+.867*(1.-land)-.169*low+.182*stand
        s.lean=.385+.442*land+.273*low-.526*stand
        s.twist+=.313*land-.394*stand;s.aim[1]=-.371*s.lean
        for n in (-1,1):
            A,R=touch(s,n,V(-2.143+.308*n,5.816-.244*n,.0),-.15+n*.286,.018)
            to=s.p+V(.183*n,.051-.18*n,-.612+.147*n)
            s.absL[n]=mix(to,A,land),R@Rx(.73*(1.-land))
            s.arm(n,.187*n,.13+.246*n*land-.193*stand,-.263-.157*stand)
        g.aim[1]-=.105*ramp(3326.,3347.,f);g.bank-=.061*ramp(3357.,3388.,f)
    elif i in (3461,3560,3743,3849,3855,3999,4051,4090,4127,4187,4286,4379,4641,4775,4843,5267,5633):
        # Small action, cut-specific lead, settle and breath. Don't move the POV fist.
        h=s if i in (3743,4051,4127,4187,4379) else g
        t={3461:3511,3560:3614,3743:3804,3849:3853,3855:3908,3999:4019,4051:4071,4090:4106,
           4127:4141,4187:4217,4286:4325,4379:4414,4641:4675,4775:4798,4843:4883,5267:5324,5633:5727}[i]
        hold=i in (4775,4843,5633)
        sp=2.132 if i in (3849,4090,4127,4843) else 6.77
        a=pulse(f-t+sp,sp);b=pulse(f-t,sp*1.37);z=pulse(f-t-sp*1.46,sp*1.382)
        sign=-1. if i in (3461,4051,4187,4286,4641,5267) else 1.
        h.aim[0]+=sign*(.093*a-.043*z)*(.316 if hold else 1.)
        h.aim[1]+=.046*b-.031*z
        if not hold:
            h.twist+=sign*.119*b;h.bank-=.044*a;h.lean+=.057*z
            for n in (-1,1):
                delta(h,n,.031*n*b,.043*n*sign*z,.035*b,-.141*n*z)
        if i==3849:delta(g,-1,-.063*b,.114*b,.074*b,.332*b)
        if i==4187:delta(s,1,.0,.027*b,.011*b,.134*z)
        if i==4127:s.lean-=.137*b
    elif i==4475:
        q=ramp(4484.,4504.,f)
        s.lean+=.088*q;s.bank+=.057*sin(pi*q)
        s.p[2]-=.023*pulse(f-4505.,2.48)
        s.leg(-1,.169+.018*sin(pi*q),-.126+.264*q,.103*sin(pi*q),.327*sin(2.*pi*q))
    elif i in (4520,4566):
        openup=ramp(4522.,4545.,f);shock=pulse(f-4569.,2.17)
        g.twist+=.145*(1.-openup)-.116*shock
        g.lean+=.136*(1.-openup)-.052*shock
        g.p[2]-=.064*pulse(f-4536.,8.62)
        for n in (-1,1):
            t=pulse(f-4535.-n*4.2,7.31)
            delta(g,n,.071*n*t,-.063*t,.059*t+.037*n*shock,.239*n*t)
        if i==4566:
            k=ramp(4565.8,4568.5,f);s.lean+=.173*(1.-k)
            s.p[2]-=.108*(1.-k);s.bank+=.081*shock
            s.wind+=.347*shock
            s.arm(-1,-.076,-.249+.33*k,-.366-.167*k)
    elif i==4581:
        g.aim[1]-=.071*pulse(f-4605.,2.61)

    elif i==4609:
        # Toe swivel, chamber, snap, and recoil. Preserve the glancing clearance at the apex.
        load=pulse(f-4612.9,1.86);uncoil=ramp(4612.4,4617.,f)
        snap=pulse(f-4616.,.953);finish=ramp(4624.,4639.,f)
        g.twist+=.257*load-.213*finish;g.bank+=.109*load+.151*finish
        g.p[2]-=.084*load+.03*finish
        g.lean+=.112*load-.083*finish
        A,M=g.absL[1]
        toe=pulse(f-4613.64,1.87)
        A+=V(-.082*toe-.046*finish+.028*pulse(f-4617.31,1.371),.176*toe+.093*finish+.051*pulse(f-4617.31,1.41),.149*toe-.072*finish)
        g.absL[1]=(A,M@Rx(.361*toe-.093*snap+.294*finish))
        # Ground pivot of the right foot. Rotate its heel about one forefoot mark.
        ankle=V(.055,.034,.0);yaw=.348+1.186*uncoil+.341*finish
        mp=ankle-Rz(yaw)@V(0.,-.114,.0)
        plant(g,-1,mp,yaw,.169+.267*uncoil-.159*finish)
        delta(g,-1,-.131*load,.158*load,-.131*finish,-.521*uncoil)
        delta(g,1,.047*load,-.071*load,.161*finish,.317*uncoil)
        g.press={-1:pulse(f-4615.,2.742),1:pulse(f-4618.2,2.377)}
        g.aim[0]-=.119*load-.122*finish
        s.arm(-1,-.077,.096+.137*finish,-.537+.083*finish)
        s.arm(1,.094,.039-.148*finish,-.559+.069*finish)
    elif i==4895:
        # Rotate the hips into the punch. Settle on the held shoulder matrix at the stop.
        push=1.-ramp(4895.41,4898.59,f);brake=pulse(f-4899.,1.18)
        s.twist-=.249*push;s.p+=V(-.171*push,.033*push,-.088*push)
        s.lean+=.112*push;s.bank+=.091*push;s.aim[0]+=.171*push
        w,kind,r,A,B=s.absA[-1]
        s.reach(-1,w+V(-.186*push,-.063*push,-.074*push),kind,r,A,B)
        delta(s,1,.076*push,.296*push-.126*brake,.111*push-.057*brake,-.444*push)
        s.press={-1:pulse(f-4896.178,1.245),1:pulse(f-4898.921,2.024)}
        for n in (-1,1):
            p=V(-.53+.249*n,.169+.184*n,.0)
            plant(s,n,p,1.543+.137*n,.36-.197*n)
        g.girdle={n:V(.0,.005*brake,-.014*pulse(f-4928.,4.91)) for n in (-1,1)}
    elif i==5093:
        exhale=pulse(f-5104.61,3.86)
        s.twist-=.101*exhale;s.lean+=.123*exhale;s.aim[1]-=.107*exhale
        delta(s,-1,-.044*exhale,-.091*exhale,-.062*exhale,-.244*exhale)
        if f>5169.:
            # Look back before turning. The first step is shorter than the following strides.
            s.aim[0]-=.193*pulse(f-5179.,4.12)
            go=ramp(5180.,5193.,f);walk=sat((f-5184.)/41.)
            w=max(.0,f-5184.)/13.;fade=ramp(5221.,5229.,f)
            x=-.095-.544*(min(3.,w)+.36*min(1.,max(0.,w-3.)))
            s.p[0]=x;s.p[1]=.243+.036*go+.032*go*cos(pi*w)
            s.p[2]=.948-.059*go-.017*cos(2.*pi*w)*go+ground(*s.p[:2])
            s.lean+=.114*pulse(f-5185.,3.72)-.061*go
            s.twist+=.18*go*cos(pi*w);s.bank+=.076*go*sin(pi*w-.4)
            for n in (-1,1):
                first=0. if n<0 else 1.
                p0=V(-.095+.158*n,.243-.111*n,0.)
                p=p0;y0=.136+n*.153;pitch=0.;lift=.0
                for k in np.arange(first,4.,2.):
                    start=5184.+13.*k- (4. if k==0. else .0)
                    t=ramp(start,start+(10. if k==0. else 11.877),f)
                    target=V(-.095-.544*min(k+1.071,3.373),.279-.129*n,0.)
                    p=mix(p,target,t)
                    lift+=.113*sin(pi*t);pitch+=.387*sin(2*pi*t)
                    y0=mix(y0,-1.573+.146*n,t)
                plant(s,n,p,y0,pitch,lift)
            for n,(A,M) in s.absL.items():
                H=s.p+Rz(s.yaw+s.twist*.36)@V(n*.088,0.,-.004)
                s.p[2]+=min(.0,A[2]+sqrt(max(.0,.867**2-np.sum((H[:2]-A[:2])**2)))-H[2])
            if f>=5185.:
                s.absA.clear()
                for n in (-1,1):
                    s.arm(n,n*.061,.073-.174*n*cos(pi*w+.336),-.538+.048*sin(pi*w)**2,0,n*.074)
            s.wind=.123+.419*go;s.sway=.263*sin(pi*w-.582)
    elif i in (5400,5775):
        k=(f-5400.)/30.;w=5.578*k
        s.twist=.131*cos(w-.19);s.lean=.061-.023*cos(2.*w)
        s.aim[0]-=.024*cos(w-.31);s.bank=.051*sin(w-.36)
        s.sway+=.066*sin(w-.718)
        for n in (-1,1):
            cyc=(w/(2*pi)+(.5 if n<0 else .0))%1.
            q=sat((cyc-.537)/.463)
            dx,dist,dz,pitch,toe=s.feet[n]
            s.leg(n,dx+.026*sin(pi*q),dist,.092*sin(pi*q)**1.21,.327*sin(2*pi*q),.133+.092*sin(pi*q))
            s.arm(n,n*(.043+.022*sin(w)),.051-.179*n*cos(w-.208),-.551+.039*cos(w-.208)**2,0,n*(.072-.131*cos(w)))
        g.aim[1]+=.046*pulse(f-5481.,16.6)

def after6(c):
    for h,j in ((c.S,0),(c.G,22)):
        for n,val in getattr(h,'press',{}).items():
            m=j+(9 if n<0 else 18)
            c.drive[m,3]=sat(c.drive[m,3]+.52*val)
            c.drive[m+1,2]=sat(c.drive[m+1,2]+.531*val)
    if c.key==1969:
        p=.179*pulse(c.f-1968.9,2.73)+.238*pulse(c.f-2004.2,5.31)+.087*pulse(c.f-2020.,3.68)
        c.E-=c.B[:,1]*(p*20.25*c.focus/c.mm)
        c.E[2]=max(c.E[2],ground(*c.E[:2])+.375)
        c.mm*=.912
    if c.key==2178:
        action=ramp(2184.,2219.,c.f)
        c.E+=c.B[:,0]*(-.267*action)+c.B[:,1]*(.023+.101*action)
        c.mm*=.89-.041*action
    return c
