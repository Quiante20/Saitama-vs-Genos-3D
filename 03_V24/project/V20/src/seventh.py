"""Seventh pass. All cues use the supplied 30 Hz source clock and metre-space joints."""
from sixth import *
from digits import aim
from scipy.spatial.transform import Rotation
def palm(direction,thumb,turn=0.):
    z=-norm(direction)
    y=norm(np.cross(z,norm(thumb)))
    return np.stack([np.cross(y,z),y,z],axis=1)@Rz(turn)
def limit_joint(M,A,limit):
    z=A[:,2];now=M[:,2];q=math.acos(np.clip(now@z,-1.,1.))
    if q<=limit:return M
    axis=norm(np.cross(z,now))
    return Rotation.from_rotvec(axis*(limit-q)).as_matrix()@M
def opening(c):
    g,s,f,i=c.G,c.S,c.f,c.key
    if i==0:
        # Right knuckles guard the solar plexus. The left hand rolls palm up as the right clears.
        g.absA.clear();g.arms.clear();g.girdle={}
        retreat=ramp(3.3,13.,f);setback=ramp(14.,22.,f);draw=ramp(38.4,47.4,f)
        g.set(.0,.0,-.123,.928-.04*retreat,.109+.032*draw,.057+.262*retreat-.327*draw,.022)
        g.look(-.151,.121,.014)
        g.girdle[-1]=V(.0,-.027*(1.-retreat),-.02*retreat)
        g.girdle[1]=V(.0,-.024*setback+.01*draw,.013*setback-.024*draw)
        W=track(f,(-1.,-.048,-.274,1.317),(4.,-.046,-.279,1.327),(10.,-.153,-.347,1.081),
            (14.,-.337,-.316,.965),(21.,-.548,-.265,1.153),(72.,-.576,-.264,1.114))
        g.reach(-1,W,0,align=palm(V(.786-1.493*retreat,-.511,.366-.58*retreat),Z,.091),pole=V(-1.,.218,-.442))
        W=track(f,(-1.,.344,-.112,.902),(12.,.345,-.149,.926),(16.,.145,-.326,1.087),
           (21.,.069,-.346,1.219),(24.,.055,-.343,1.244),(29.,.091,-.378,1.192),(39.,.098,-.365,1.176),
           (42.,.223,-.348,1.203),(46.,.344,-.073,1.226),(54.,.328,.118,1.202),(72.,.327,.128,1.204))
        d=track(f,(0.,.056,-.123,-.864),(12.,-.51,-.39,-.783),(17.,-.807,-.395,-.144),
           (23.,-.861,-.28,.319),(28.,-.389,-.926,.172),(39.,-.33,-.926,.237),
           (42.,.089,-.89,.298),(48.,.58,-.681,.346),(72.,.62,-.717,.23))
        palmroll=track(f,(0.,.018),(16.,-.72),(22.,.099),(27.,-.696),(39.,-1.184),(48.,-1.415))[0]
        pole=mix(V(1.,.48,-.39),V(.247,.824,-.997),draw)
        g.reach(1,W,1,align=palm(d,V(.0,.114,1.),palmroll),pole=pole)
        c.frame(V(.004,-.167,1.303+.001*draw),[.0,-1.,.071],.832-.045*retreat+.036*draw,58.,-.012)
        c.heat=.091+.71*ramp(8.,22.,f)+.153*draw
        c.light=.834;c.blast=.05;c.speed=.0
    elif i==72:
        # Fixed far boot. The near boot sweeps out in a four-exposure stomp.
        k=ramp(75.6,81.05,f);load=pulse(f-83.42,3.77)
        g.p[:]=V(.326-.336*k,.0,.886-.151*k-.108*load)
        if hasattr(g,'support'):g.p[2]+=g.support[6]
        g.yaw=0.;g.twist=.093;g.bank=-.166*load;g.lean=.15+.14*k
        g.leg(1,.489-g.p[0],-.221,0.,.0,.39)
        g.leg(-1,.128+.361*k,.139,.088*sin(pi*k),.271*(1.-k)-.083*sin(pi*k),.218+.331*k)
        c.frame(V(-.213,.0,.211),[-.198,-1.,-.048],1.731,47.,-.045)
        c.shake=.026*pulse(f-81.6,1.22)+.008*pulse(f-84.,1.14)
        c.dust.clear()
        for j in range(5):
            q=ramp(78.3+j*.437,91.+2.*j,f)
            c.fog(-.491+q*(.129+j*.207),-.14-.087*j,.041+.106*q,(.073+.189*q)*(1.+j*.107),1.461*q)
        c.light=.749;c.debris*=ramp(78.,81.,f)

    elif i in (106,182):
        # Carry the pose across the edit. Eyes lead the head, then the jaw releases.
        draw=ramp(112.,182.,f);raisehead=ramp(167.,196.,f)
        breath=.009*sin(.091*f+.731)
        g.set(-.012,.0,-.081,.717-.036*draw+breath,.263+.086*draw,.196+.158*draw,-.061+.051*draw)
        g.leg(1,.47,-.204,0.,0.,.41);g.leg(-1,.476,.13,0.,0.,.525)
        g.absA.clear()
        g.girdle={-1:V(-.017,-.046-.021*draw,.025),1:V(.01,.041,-.023)}
        g.reach(-1,V(-.688-.054*draw,-.434,.924+.023*draw),1,roll=-.493,pole=V(-1.,.623,-.297))
        g.reach(1,V(.387+.041*draw,.152+.046*draw,.961+.052*draw+breath),0,roll=-1.241,pole=V(-.381,.466,-1.))
        g.look(-.238-.119*raisehead+.052*ramp(233,258,f),.115-.246*raisehead+.058*pulse(f-236.,5.62),-.048)
        z=track(f,(106.,.739),(124.,.784),(151.,1.054),(181.9,1.254),(225.,1.262),(262.,1.247))[0]
        c.frame(V(-.022,-.157,z-.014),[-.169,-1.,.032],1.146-.125*draw-.021*ramp(182.,259.,f),55.,-.017)
        c.light=.829;c.blast=.229
    elif i==263:
        s.set(.0,.0,-.093,.933,.025,-.018,-.037)
        s.look(.051,.012-.066*ramp(277,287,f),.069-.048*ramp(279,293,f))
        s.wind=.77;s.sway=1.26
        for n in (-1,1):s.arm(n,.027*n,.021,-.576);s.leg(n,.113,.026*n)
        c.frame(V(.37,.0,.914),[-.074,-1.,.032],3.688,57.,.022)
        c.light=.83
    elif i in (297,363):
        a=ramp(309.,360.,f);load=ramp(334.,364.,f);flare=ramp(367.,393.,f)
        g.lean=.513+.423*a-.243*flare;g.twist=.271-.212*load
        g.bank=.023-.206*load+.151*flare;g.aim=V(.05,-.268-.231*load,.01)
        g.girdle={n:V(n*.025,.022*load,.037*load) for n in (-1,1)}
        for n,key in [(-1,"R"),(1,"L")]:
            g.solve()
            p=g.hands[key+"Shoulder"]
            g.reach(n,p+V(-.136*n,-.303-.147*load,-.433+.153*load),pole=V(-n*.488,.473,-.879))
        s.p[:]=V(-12.3,25.3,ground(-12.3,25.3)+.942)
        a0=g.anchor
        c.frame(a0+V(-.192+.235*load,-.12,-.221+.045*load),[.149,-1.,.127+.193*load],1.268+.227*load+.073*flare,47.,-.075+.238*load)
        c.flares.clear();c.lines.clear()
        def ignite():
            for n,side in [(-1,'R'),(1,'L')]:
                start=ramp(320.+n*1.14,330.+n*1.14,f)
                if start<.0001:continue
                p=g.hands[side+'Shoulder']+.091*g.axes[:,1]+.05*g.axes[:,2]
                a=.37+.816*start+.596*flare+.105*sin(1.52*f+n)
                c.glow(p,.082*a,.68*start)
                c.ray(p,p+V(-n*.273,-.397,1.53)*start,.089*a,.759*start)
        c.fx=ignite
        c.light=.804-.534*flare;c.flash=.038*pulse(f-330.,3.77)+.844*flare
        c.shake=.002*load+.01*flare
    elif i==428:
        q=ramp(428.,440.,f)
        g.lean=1.092+.568*q;g.aim[1]=-.623-.46*q;g.bank-=.21*q
        g.girdle={-1:V(-.047,.0,-.034),1:V(.024,.051,.054)}
        for n in (-1,1):g.arm(n,n*.456,-.062+.093*q,.167*n+.173)
        if f<=440.52:
            c.frame(g.p+V(-.72+.447*q,-.387,.233),[.052,-1.,-.124],9.632-6.749*q,31.,-.157*q)
            c.light=.372-.167*q;c.shake=.023*pulse(f-434.,5.)

def faces(c):
    g,s,f,i=c.G,c.S,c.f,c.key
    if i==0:
        d=c.drive[37]
        for j in range(4):
            t=.638*ramp(24.4-.536*j,31.73-1.072*j,f)+.362*ramp(38.1-.28*j,43.36-.43*j,f)
            d[2*j:2*j+2]=min(t*2.,2.-2.*t),max(.0,2.*t-1.)
        d[8]=ramp(34.,45.,f)
        c.heat=.082+.782*ramp(7.,22.,f)+.116*ramp(38.,45.,f)
    if i in (106,182):
        fire=ramp(164.,183.,f);lock=ramp(221.,235.,f)
        o=window(f,229.,235.,256.,261.)
        talk=.013+o*max(.18+.334*pulse(f-237.,2.96)+.132*pulse(f-251.,2.76),.87*c.drive[22,0])
        g.talk=talk;g.anger=.515+.318*fire+.141*lock
        g.blink=.266*pulse(f-174.,1.43)+.236*pulse(f-216.,2.82)
        tooth=.186+.448*o
        c.lookG=(-1.1-1.7*ramp(160.,167.,f)+.621*ramp(178.,189.,f),.8+1.59*fire-.9*lock,tooth,.0)
        c.drive[22,:10]=[talk,g.blink,g.anger,.0,tooth,.0,c.drive[22,6]*o,-.255+.184*lock,.261+.311*fire-.256*o,.019]
        c.heat=.969
    elif i==263:
        c.lookS=(.074+.803*ramp(277,279,f),.631,.0,.0)
        c.drive[0,0]=.024;c.drive[0,3]=.03;c.drive[0,8]=.072
    return c

hits=(2182.,2191.,2199.,2208.,2217.,2228.,2238.,2247.,2256.)
def volley(c):
    f,g,s=c.f,c.G,c.S
    # Start the second recovery before the fully extended IK chain folds.
    # The wrists now pass the straight-arm singularity between exposures.
    f+=.21*pulse(f-2193.02,.674)+.139*pulse(f-2210.04,.671)
    def punch(j):
        a=f-hits[j]
        return ramp(-2.78,-.066,a)*(1.-ramp(.353,3.29,a))
    def lead(j):return pulse(f-hits[j]+.721,2.033)
    launch=sum((-1)**j*lead(j) for j in range(9))
    load=sum((-1)**j*pulse(f-hits[j]+2.846,1.512) for j in range(9))
    g.yaw=-1.545-.099*launch
    g.twist=-.503*launch+.206*load
    g.bank=-.129*launch+.081*load
    g.lean=.289+.129*abs(launch)-.106*abs(load)
    g.look(.219*launch-.073*load,-.194-.087*abs(launch),-.069*launch)
    g.girdle={n:V(.007*n,-.043*n*launch,.017*n*launch) for n in (-1,1)}
    s.bank+=.124*launch
    s.aim[0]+=.146*load
    g.absA.clear();g.solve();s.solve()
    c.reach7={}
    for n,tag in ((-1,'R'),(1,'L')):
        j=min(range((1-n)//2,9,2),key=lambda j:abs(f-hits[j]))
        d=f-hits[j];u=punch(j)
        retract=pulse(d-3.39,1.452)
        a=g.hands[tag+'Shoulder']
        guard=a+V(-.211+.132*retract+.071*n*load,-n*(.139+.094*retract),.021+.063*sin(.71*f+n)-.168*retract)
        # Two offset planes beside the head. The lateral overshoot is confined to a single exposure.
        z=(.092,.022,.153,.165,-.212,.161,.254,-.12,.27)[j]
        off=(.245,.301,.217,.29,.333,.245,.238,.367,.291)[j]
        end=V(s.head[0]-off,-n*(.278+.032*cos(j)),s.head[2]+z)
        end[1]=min(end[1],s.head[1]-.367) if n>0 else max(end[1],s.head[1]+.364)
        if j==7:end[1]+=.123*pulse(d-.66,1.73)
        b=mix(guard,end,u)+V(.013,-.054*n,.116*max(-1.,min(1.,-d)))*sin(pi*u)
        # The upper arm starts first, then the forearm passes the lens. Never reverse the elbow.
        pole=V(.352,-n*(.55+.53*u),-.914+.643*u)
        g.reach(n,b,roll=-.46*n+.417*n*u,pole=pole)
        c.reach7[n]=(b,u,z,d)
    c.shake=.004+.01*max(a[1] for a in c.reach7.values())
    c.speed=.477+.294*abs(launch)

def direct7(c):
    opening(c)
    i,f,g,s=c.key,c.f,c.G,c.S
    if i==450:
        # Saitama's eyes move first. His head follows a beat late.
        a=ramp(454.,467.,f)
        s.look(-.128+.069*a,.097-.096*a,.131-.116*a)
        c.portrait(s,1.987-.836*a,-.374+.134*a,.082,.187,.286-.04*a,.033,44.)
    elif i==486:
        g.knees={-1:V(.062,-.521,.918),1:V(.719,-.446,-.734)}
        tx=ramp(487.,491.,f);snap=pulse(f-489.5,2.1)
        g.aim[1]+=.115*tx;g.aim[0]+=.14*tx
        s.aim[1]-=.128*pulse(f-492.,2.71)
        c.shake=.015*pulse(f-490.,1.59)+.006*pulse(f-531.,2.91)
    elif i in (570,582):
        # Draw an arc round the outside of the shoulder instead of passing the target through it.
        g.solve()
        a=ramp(571.,581.,f);turn=ramp(577.,591.,f)
        shoulder=g.hands['LShoulder']
        w=track(f,(569.,.284,-.176,.143),(573.,.161,-.271,.036),
                (576.,-.142,-.339,-.064),(579.,-.412,-.29,.053),
                (583.,-.508,-.18,.178),(589.,-.493,-.214,.259),
                (596.,-.438,-.281,.07),(604.,-.229,-.405,-.137))
        g.reach(1,shoulder+w,1,roll=1.18-.859*a,pole=V(.511,-.526,-.852+.214*a))
        g.solve()
        if i==570:
            p=g.hands['LWrist']
            c.frame(mix(p,shoulder,.107),[.319,-1.,-.216],.531+.413*a,42.,-.21-.422*a)
        else:
            c.frame(g.head+V(-.142,-.021,-.125-.123*turn),[.691,-1.,.082],.837+.239*turn,43.,-.476+.224*turn)
        c.flares.clear();c.lines.clear()
        def heat():
            p=g.hands[1];c.glow(p,.113+.057*turn,.771)
            c.ray(p,p+V(-.266,-.038,-.06),.09,.742)
        c.fx=heat
    elif i==604:
        for n in (-1,1):
            if n in g.absA:
                w,mode,roll,R,pl=g.absA[n]
                g.reach(n,w,mode,roll,align=R,pole=V(n*.673,-.292,-.906))
    elif i in (633,650,663):
        g.knees={-1:V(-.382,-.963,.237),1:V(.286,-.885,.469)}
    elif i in (815,840,870):
        g.knees={1:V(.871,-.286,.121),-1:V(-.424,-1.,.053)}
    elif i in (1529,1593):
        g.solve()
        for n,tag in [(-1,'R'),(1,'L')]:
            if n in g.absA:
                w,mode,roll,R,pl=g.absA[n]
                # Make space between the elbow and the raised fist.
                sh=g.hands[tag+'Shoulder']
                w=w.copy();w[1]=min(w[1],sh[1]-.276)
                g.reach(n,w,mode,roll,R,V(n*.846,.434,-.964))
    elif i==2178:volley(c)
    # Restrict cervical extension in inverted and deeply crouched poses.
    for h in (g,s):
        if h.on and 450<=i<2862:
            h.aim[1]=np.clip(h.aim[1]-.349*h.lean,-.924,.85)+.349*h.lean
    keypose(c)
    inserts(c)

def inserts(c):
    f,g,s,i=c.f,c.G,c.S,c.key
    if i==428:
        g.solve()
        if f<=440.5:
            q=ramp(428.,439.98,f);k=ramp(435.,440.11,f)
            t=g.head+V(-.706*(1.-q)+.03*k,.023,.339-.416*q+.343*k)
            c.frame(t,[.071,-1.,.026+.196*k],10.21-7.068*q-2.171*k,34.-12.*k,-.179*q)
            g.lean-=.393*k;g.aim[1]=-.51-.032*k;c.shake=.006
            c.light=.28-.161*k
        else:
            c.portrait(g,.299-.052*ramp(441.,445.,f),.0,.283,.218,.501,.059,46.)
            g.lean=1.114;g.aim[1]=-.426;c.light=.147
    elif i==450:
        k=ramp(455.,468.,f)
        c.portrait(s,2.784-2.184*k,-.423+.37*k,-.033,.197,-.237+.16*k,.041,44.)
        s.aim[2]=-.21+.134*k
    elif i==477:
        u=ramp(482.,486.,f)
        shift(g,V(.0,10.83*(1.-u),.802*(1.-u)))
        c.frame(s.p+V(.757,.147,.067),[.021,-1.,.075],3.814,42.,.014)
        c.light=.43+.237*u;c.shake=.014*u
    elif i==535:
        spin=ramp(534.,551.,f)
        c.portrait(g,.42-.09*spin,-.029,-.282,.381,.59-.244*spin,.0,53.)
        g.aim[1]+=.14*spin
    elif i in (549,570,582):
        wind=ramp(554.,573.,f);letgo=ramp(573.,579.,f);down=ramp(580.,598.,f)
        q=ramp(584.,591.,f)
        g.lean=.612-.294*letgo+.219*down
        g.yaw=-1.72+.484*letgo;g.twist=-.434+.803*letgo
        g.bank=-.103+.201*letgo
        g.look(.258-.102*letgo,.242-.242*wind,-.169)
        g.absA.clear();g.solve()
        a=g.hands["LShoulder"];b=g.hands["RShoulder"]
        g.reach(1,a+V(.247+.196*letgo,-.261+.226*letgo,-.336+.407*letgo-.148*down),1,roll=.414-.923*letgo,pole=V(1.,-.358,-.252+.476*letgo))
        g.reach(-1,b+V(-.076-.409*letgo,-.148-.103*letgo,-.421+.343*letgo),1,roll=-.937,pole=V(-.579,.466,-.591))
        g.solve()
        c.flares.clear();c.lines.clear()
        def flame():
            p=g.hands[-1];c.glow(p,.178,.717)
            c.ray(p,p+V(-.376,.012,-.113),.133,.71)
        c.fx=flame
        if i==549:c.frame(g.anchor+V(.132,-.068,-.234),[.642,-1.,.167],1.271-.266*wind,41.,-.467)
        elif i==570:
            target=mix(a+V(.214,-.207,-.218),g.anchor+V(.042,.003,-.109),letgo)
            c.frame(target,[.794-.56*letgo,-1.,-.124+.238*letgo],.71+.523*letgo-.184*down,46.,-.292+.102*letgo)
        else:
            c.frame(g.head+V(.031,-.067,-.171+.157*q),[-.157,-1.,.096],.873-.489*q,44.,-.19+.016*q)
        c.light=.42-.133*q
    elif i==604:
        v=ramp(608.,618.,f);k=ramp(617.,626.,f)
        g.solve()
        p=mix(g.anchor+V(-.074,-.061,-.236),g.head+V(.181,.0,-.168),v)
        c.frame(mix(p,g.anchor+V(.0,-.043,-.268),k),[-.321,-1.,.13-.428*k],.464+.739*v+.15*k,45.,-.372+.216*k)
        c.light=.481;c.flares.clear();c.lines.clear()
        c.fx=None
    elif i==633:
        c.lines.clear();c.flares.clear();c.fx=None;c.light=.93;c.speed=.27
        c.frame(g.p+V(-.37+.311*ramp(637.,644.,f),-.091,.037),[.332,-1.,-.641],3.516,27.,-.214)
    elif i in (650,663):
        g.solve();s.solve();c.flares.clear();c.lines.clear();c.fx=None
        c.speed=.428;c.flash=.0
        if i==650:
            shift(g,V(-.35,.762,.032))
            c.frame(s.head+V(.062,.141,.141),[.041,-1.,-.574],1.171,35.,-.396)
        else:
            r=ramp(687.,701.,f)
            c.frame(mix(V(.061,-.067,2.141),s.head+V(.043,.1,-.221),r),[.091,-1.,-1.223],2.293-1.638*r,30.,-.174)
    elif i in (815,840):
        g.solve();swing=ramp(819.,837.,f)
        c.frame(g.p+V(.17*(1.-swing),.0,.283*(1.-swing)),[.144,-1.,-.636+.301*swing],2.816+.694*swing,33.,.076)
    elif i==870:
        g.solve()
        p=g.head
        g.absA.clear()
        g.reach(-1,p+V(-.207,-.244,-.127),0,pole=V(-1.,.19,-.554))
        g.reach(1,p+V(.229,-.128,-.018),0,pole=V(.941,.077,-.621))
        c.frame(p+V(.0,-.094,-.027),[-.141,-1.,.061],.586,49.,-.078)
        c.flares.clear();c.lines.clear();c.fx=None;c.light=.437
    elif i in (1922,1929):
        for person,zero,T in [(s,1931.,11.4),(g,1932.3,10.72)]:
            if not person.on:continue
            person.solve()
            for n,side in ((-1,'R'),(1,'L')):
                a=person.hands[side+'Shoulder'];F=person.flat
                phase=(min(f,1954.71)-zero)/T*2.*pi-.357
                swing=-n*cos(phase)
                alpha=-.754+.93*swing-.206*person.b
                beta=alpha+1.377+.24*n*sin(phase)
                elbow=a+.316*norm(F@V(.199*n,-sin(alpha),-cos(alpha)))
                w=elbow+.283*norm(F@V(-.101*n,-sin(beta),-cos(beta)))
                person.reach(n,w,roll=-n*.628,pole=elbow-a)
        if i==1922:return
        h=ramp(1931.,1940.,f);k=ramp(1946.,1964.,f)
        center=V(.0,1.539+6.238*h,.683+15.43*k)
        c.frame(center,[.01,-1.,1.53-1.39*h-1.31*k],6.23+12.13*h+17.*k,32.,.016)
    elif i==1969:
        airpaths(c)
    elif i==2148:
        for n in (-1,1):
            q=n*sin((f-2148.)*.376)
            g.absA.pop(n,None)
            g.arm(n,.199*n,.416*q,-.257+.048*q)
        k=ramp(2156.,2174.,f)
        c.dust.clear()
        c.frame(g.p+V(.184,0.,.41),[.124,-1.,1.06],13.918-12.4*k,39.,.527)
        c.light=.581
    elif i==2351:
        g.solve()
        c.frame(g.p+V(-.471,.0,.172),[.427,-1.,1.11],3.437,45.,-.353)
        c.dust.clear();c.light=.863

from layouts import shot
from scipy.interpolate import PchipInterpolator as Arc
def solve_path(points):
    a=np.array(points)
    return Arc(a[:,0],a[:,1:])
# Foreground and background paths cross in projection. Keep them in separate depth planes.
skyS=solve_path([(1961,375,433,39),(1964,345,247,38),(1967,227,81,32),(1969,284,32,28),
    (1971,302,39,26),(1973,358,64,24),(1975,392,128,23),(1977,346,149,21),(1980,303,125,19),
    (1984,355,124,20),(1986.5,368,98,17),(1988,416,-37,19),(1990,597,-87,22),
    (1993,522,-125,24),(1999,561,-112,23),(2003,402,-89,18),(2005,431,5,16),
    (2007,452,57,11),(2008,514,160,6.1),(2010,529,183,5.2),(2011,545,192,5.3),
    (2012,861,421,7.3),(2016,956,460,19),(2020,1095,523,29)])
skyG=solve_path([(1961,824,648,42),(1968,595,349,42),(1969,439,215,33),(1971,342,88,28),
    (1973,220,-14,27),(1975,-73,-109,29),(1977,-183,450,30),(1979,173,242,29),
    (1981,321,187,33),(1982,662,-71,34),(1982.6,353,-183,39),(1983.2,-132,-70,40),(1984,-154,226,40),(1985,41,200,36),
    (1986,97,201,34),(1987,138,204,31),(1988,533,115,27),(1989,621,93,27),
    (1990,780,75,34),(2002,797,-216,37),(2009,336,-169,32),(2011,213,-51,26),
    (2012,282,20,22),(2014,328,58,19),(2015,408,119,7.1),(2016,425,131,6.5),(2017,447,144,6.5),(2018,795,194,6.5),(2020,1143,389,12)])
def head_curve(path):
    from scipy.ndimage import gaussian_filter1d
    t=np.arange(1966.,2024.,.08)
    x,y,d=path(t).T
    k=36./640./31.74
    p=(np.c_[k*(x-320.)*d,d,k*(180.-y)*d]@Rx(-1.28).T)
    v=np.gradient(gaussian_filter1d(p,12.,axis=0),axis=0)
    yaw=gaussian_filter1d(np.unwrap(np.arctan2(v[:,0],-v[:,1])),18.74)
    pitch=gaussian_filter1d(np.arctan2(v[:,2],np.linalg.norm(v[:,:2],axis=1)),16.)
    return Arc(t,np.c_[yaw,pitch])
directions=[head_curve(p) for p in (skyS,skyG)]
def airpaths(c):
    f=c.f;g,s=c.G,c.S
    A=shot(c,.0,-11.,.71,-1.28,.032,31.74)
    c.lines.clear();c.flares.clear();c.dust.clear()
    for h,path in [(s,skyS),(g,skyG)]:
        P=A(*path(f))
        D=norm(A(*path(f+.21))-A(*path(f-.21)))
        shift(h,P-h.p)
        h.yaw,tilt=directions[h.b](f+.285)
        h.lean=1.382-tilt*.652
        h.twist=.416*sin(.427*f+.38);h.look(-.146*h.twist,.349*h.lean-.764,.19)
        for n in (-1,1):
            air(h,n,.148,-.307-.209*n,-.47+.108*n,1.016)
    c.fx=lambda:c.ray(g.p,g.p+norm(A(*skyG(f-.27))-g.p)*5.76,.139,1.39)

def aligned(c):
    for m in (3,12,25,34):
        if not c.bones[m,3,3]:continue
        for j in range(m+2,m+5):
            if c.bones[j,3,3]:
                cap=.715 if c.key!=0 else .925
                c.bones[j,:3,:3]=limit_joint(c.bones[j,:3,:3],c.bones[m+1,:3,:3],cap)
                break

def chains(c,m):
    leg=m in (9,18,31,40)
    j=m+2
    if not leg:
        while j<=m+4 and not c.bones[j,3,3]:j+=1
    return j,leg

def bow(c,m,leg,v):
    j=4 if leg else (5 if m<22 else 0)
    k=3 if leg or m<22 else 0
    for ix,key in [(m,j),(m+1,k)]:
        a,b=c.bones[ix,:3,:2].T@v/.117
        c.drive[ix,key:key+4]=[max(.0,a),max(.0,-a),max(.0,b),max(.0,-b)]

def streak(c,m,p,q,bend,tip=0.):
    if max(abs(p),abs(q),abs(tip))<.00002 or not c.bones[m,3,3]:return
    j,leg=chains(c,m)
    upper,lower,hand=c.bones[m],c.bones[m+1],c.bones[j]
    elbow=lower[:3,3];w=hand[:3,3]
    d1=(elbow-upper[:3,3])*p;d2=(w-elbow)*q
    elbow+=d1;w+=d1+d2
    bow(c,m,leg,bend)
    for part,amount in ((upper,p),(lower,q)):
        part[:3,:2]*=(1.+amount)**(-.235)
        part[:3,2]*=1.+amount
    hand[:3,:2]*=1.+.349*tip
    hand[:3,2]*=1.+tip

def extend(c):
    for n,(target,u,z,d) in c.reach7.items():
        m=34 if n>0 else 25
        P,L,H=c.bones[m:m+3]
        a=P[:3,3]
        v=target-a
        reach=float(np.linalg.norm(v))
        if reach>.59886:
            D=v/reach
            axis=norm(np.cross(V(.0,0.,1.),D))
            plane=norm(.62*n*axis-V(.0,.0,.78)-D*(D@V(.0,.0,-.78)))
            w=ramp(.599,.873,reach)
            e=a+D*(.316+.413*(reach-.599))+plane*(.079*w+.006)
            for part,end,span in ((P,e,.316),(L,target,.283)):
                d0=part[:3,3]
                direction=d0-end
                R=aim(part[:3,2],direction)
                part[:3,:3]=R@part[:3,:3]
                if part is L:H[:3,:3]=R@H[:3,:3]
                scale=np.linalg.norm(direction)/span
                part[:3,:2]*=scale**(-.197)
                part[:3,2]*=scale
                if part is P:L[:3,3]=end
            H[:3,3]=target
            H[:3,:2]*=1.+.112*w
            H[:3,2]*=1.+.347*w
            bow(c,m,False,V(.009,-.033*n,-.027*(1. if z>0. else -1.))*w)
    # Follow the transfer of weight, keeping both performers in the shot for the hand-off.
    a=ramp(2197.,2255.,c.f)
    t=mix(c.S.head,c.G.head,.021+.807*a)
    c.frame(t+V(-.103,.0,-.047-.141*a),[.106+.175*a,-1.,.091+.137*a],
            1.371+.508*sin(a*pi)+.209*a-.131*max(k[1] for k in c.reach7.values()),38.,.114+.11*sin(.131*c.f))
    eye,C,mm,r=c.cam
    v=norm(C-eye);side=norm(np.cross(v,Z))
    c.B=np.stack([side,np.cross(side,v),-v],1)@Rz(r)
    c.E=eye+V(.61*sin(c.f*1.18),0.,sin(c.f*1.32))*c.shake
    c.focus=np.linalg.norm(C-eye);c.mm=mm

import os
ref7=cache/'roll7.npy'
rolling=np.load(ref7) if ref7.exists() and not os.getenv('BASE_POSE') else None
def transport(c):
    if rolling is None:return
    i=int(max(.0,c.f));v=rolling[i]
    if c.f>i and i+1<len(rolling):v=mix(v,rolling[i+1],c.f-i)
    for j in np.flatnonzero(abs(v)>.0001):
        c.bones[j,:3,:3]=c.bones[j,:3,:3]@Rz(v[j])

def strokes(c):
    # Flex along a second axis between fixed joints. Accelerate into the tip,
    # resolve to standard length at the end of the attack.
    f,i=c.f,c.key
    def strike(m,amount,v,tip=1.):
        if amount<.0002:return
        streak(c,m,.317*amount,.681*amount,v*amount,.293*amount*tip)
    if i==0:
        strike(25,.223*pulse(f-9.3,1.687),V(.065,.006,-.043))
        strike(34,.269*pulse(f-16.3,1.67)+.211*pulse(f-43.3,1.34),V(-.019,-.008,-.061))
    elif i==428:
        for m in (25,34):strike(m,.489*pulse(f-439.,1.69),V(-.029,-.023,-.091))
    elif i==477:
        for m in (25,34,31,40):strike(m,.635*pulse(f-485.,1.11),V(.032,.024,.088))
    elif i==486:
        bow(c,31,True,V(-.016,.004,.032+.018*pulse(f-489.,2.09)))
        strike(25,.244*pulse(f-489.,1.781),V(.0,.0,.052))
    elif i in (549,570,582,604,633):
        for m,ts in [(34,[562.,575.84,612.,625.,642.]),(25,[559.,578.,595.,619.,629.,647.])]:
            a=max(pulse(f-t,1.612) for t in ts)
            strike(m,.581*a,V(.0,-.049,-.091 if m==25 else .087))
    elif i in (650,663):
        strike(25,.503*pulse(f-665.1,2.46),V(.034,-.047,.101))
        strike(34,.578*pulse(f-672.,1.92)+.413*pulse(f-694.,2.37),V(.0,-.028,.077))
        strike(40,.366*pulse(f-674.,4.39),V(.0,-.029,.071))
    elif i in (815,840):
        strike(40,.82*pulse(f-829.,1.81)+.28*pulse(f-852.,2.33),V(.132,.016,.018))
        strike(25,.344*pulse(f-823.,2.544),V(-.083,-.013,.021))
    elif i in (1082,1093):
        strike(34,.363*pulse(f-1094.,1.93),V(-.061,-.013,.032))
    elif i==1829 and c.G.on:
        for j in (25,34,31,40):strike(j,.576*ramp(1872.,1875.,f),V(.02,-.083,.017))
    elif i in (1929,1969,2106):
        for m in (3,12,25,34):
            a=abs(sin(f*.581+.29*m))**7 if i==1929 else pulse(f-(2012. if i==1969 else 2119.),2.647)
            strike(m,.359*a,V(-.034,-.073,.032))
    elif i==2351:
        strike(34,.341*pulse(f-2357.,2.8),V(.046,-.054,.029))
    for h,m in ((c.G,22),(c.S,0)):
        if not h.on:continue
        for n,tag,j in [(-1,'R',m+3),(1,'L',m+12)]:
            hand,_=chains(c,j)
            H=c.bones[hand]
            h.hands[tag+'Wrist']=H[:3,3]
            h.hands[n]=H[:3,3]-H[:3,2]*.121
            for ix in (j,j+1,hand):h.pose[bones[ix]]=c.bones[ix].astype(float)

from layouts import keypose,pin,onpath
def complete7(c):
    faces(c)
    aligned(c)
    transport(c)
    pin(c)
    if c.key==2178:extend(c)
    onpath(c)
    strokes(c)
    return c
