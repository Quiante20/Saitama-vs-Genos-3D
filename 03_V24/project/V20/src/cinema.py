# Physical motion and pause marks for V5 picks. Keep duplicate cel exposures at the
# original samples, including the sound of motion during the held drawings.
"""V5 stage direction. All cues are integer source-frame measurements. Subframes
evaluate the same rig, never sample through a cut or resample source pictures."""
from acting import *
poses=np.arange(nframes)
refdiff=np.load(cache/'ref_stats.npy')[:,1]
holdEnds=set()
for start,end in [(363,399),(399,428),(428,447),(450,477),(486,534),(534,553),(553,570),(570,584),(584,604),(604,633),(633,650),(650,663),(663,710),(710,750),(886,910),(1082,1093),(1093,1136),(1166,1175),(1529,1593),(1593,1652),(1652,1677),(1829,1886),(1902,1922),(1922,1929),(1929,1969),(1969,2020),(2020,2058),(2058,2069),(2069,2089),(2106,2148),(2148,2178),(2262,2312),(2312,2351),(2351,2411),(2411,2519),(2519,2544),(2544,2574),(2862,2889),(2889,2965),(3256,3262),(3849,3855),(4127,4187),(4286,4379),(4581,4611),(4641,4731),(4843,4895),(5093,5267),(815,840),(840,870),(870,886),(2178,2262),(4520,4566),(4566,4581),(4611,4641),(4895,4950),(5267,5400)]:
    holdEnds.add(end)
    for n in range(start+1,end):
        if refdiff[n]<(3.9 if start==604 else .94) and n-poses[n-1]<(8 if start in (2178,840) else 4):poses[n]=poses[n-1]
# The original holds cross abrupt changes in 3D direction. Break these specific holds.
for a,b in [(633,638),(1935,1938),(1982,1986),(1994,1998),(2007,2014),(2229,2232)]:
    poses[a:b]=np.arange(a,b)
for a,b in [(1865,1886),(1902,1922),(4563,4572),(4895,4899)]: poses[a:b]=np.arange(a,b)
# Unroll the transitions that had skipped the drive from the shoulder.
# Contact is a timed lock in the rig, and has its own short shutter.
for a,b in [(486,534),(650,710),(2178,2262),(4895,4950)]:poses[a:b]=np.arange(a,b)
def expose(f):
    n=int(np.floor(f))
    if n<0 or n>=nframes-1 or n+1 in holdEnds:
        k=min(nframes-1,max(0,int(f+.5)))
        return f+int(poses[k])-k
    step=int(poses[n+1]-poses[n])
    return float(poses[n])+step*(ease(f-n) if step>1 else f-n)
def timecurve(i,u):
    if i in (3461,4379):return u*.168
    if i in (106,395,428,535,604,650,750,1082,1166,1829,2058,2148,2788,2816,3256,3262):
        return .18*u+.82*ramp(.128,.85,u)
    if i in (477,663,886,989,1053,1298,1593,1902,1922,2089,2519,3026,3316,4843):
        return .32*u+.68*(1.-(1.-u)**2.47)
    return u
def direct(c,i,u,f):
    g,s=c.G,c.S
    if i==0:
        h,hand,roll,T,pole=g.absA[1]
        q=window(f,10.,25.,38.,55.)
        h=h+V(-.036*q,-.054*q,.109*q)
        g.reach(1,h,hand,align=Rz(-1.23*q)@Rx(-1.776+.178*q)@Rz(-.86*q),pole=pole)
        c.frame(V(.009,-.106,1.28-.023*q),[.018,-1.,.213],.714+.054*q,51.,-.014)
    elif i==263:
        s.wind=.56+.291*ramp(278,295,f);s.sway=.489
    elif i==363:
        c.flash=min(c.flash,.379)
    elif i==450:
        c.portrait(s,.475-.027*u,-.053,.129,-.062,.24-.091*u,.015,57.)
    elif i==486:
        h=ramp(486.,491.4,f);q=ramp(491.,528.,f);leave=ramp(528.,534.,f)
        g.lean+=.412*h;g.bank+=.323*h;g.aim[1]-=.32*h;g.twist+=.264*h
        g.p[0]+=.086*h;g.p[2]+=.067*h
        g.absL[-1]=(g.p+mix(V(-.054,-.154,-.51),V(-.742-.017*q,-.512,.354+.106*q),h),
                    Rz(-.751+.362*q)@Rx(-.69-.39*h)@Ry(.137))
        g.absL[1]=(g.p+V(.271,.115,-.368),Rz(.331)@Rx(.79))
        g.arm(-1,-.226,-.28+.08*q,.028);g.arm(1,.146,-.201,.195)
        s.p[0]+=.156*h;s.p[1]-=.17*h;s.p[2]+=.033*h
        c.frame(V(.018+.014*q,-.303,1.354),[-.314,-1.,.501],4.814-1.57*h+.754*leave,21.61,.083-.118*q)
        c.arc=1.207*window(f,486.3,491.,529.,534.)
    elif i==663:
        c.flash=min(c.flash,.412)
        c.mm=32.
        c.speed=.979
        c.arc=.64+.324*cos(f*.7)
    elif i==710:
        c.portrait(s,.379-.038*u,-.027,.128,.22,-2.694,.016,63.)
    elif i==815:
        a=ramp(822.,839.,f)
        c.frame(g.p+V(.043,.0,.181+.213*a),[.131,-.31,-1.],8.49-5.466*a,25.,.131)
        def launch():
            P=g.pose["G_Lboot"][:3,3]
            c.ray(P,P+V(-.316,1.114,-1.672),.069*(1.-.64*a),1.26);c.glow(P,.154)
        c.fx=launch
    elif i==840:
        c.frame(g.p+V(.0,.0,.126),[.391,-1.,-1.125],3.571-.321*u,23.,-.057)
    elif i==870:
        g.solve()
        c.portrait(g,.431-.063*u,-.024,.853,-.034,.12,.026,51.)
        def burn():
            near=g.at(.048,.158,-.035)
            c.ray(near-.167*Z,near+.236*Z,.023,.751)
        c.fx=burn
    elif i==886:
        g.solve();P=g.hands[-1]
        c.frame(P+V(.131,.02,-.048),[-.057,-.826,.78],1.864-.353*u,43.,-.371)
    elif i==1787:
        s.look(-.31-.55*ramp(1813.,1828.,f),.041,-.031)
        s.solve()
        c.frame(s.head+V(.011,.0,-.096),s.flat@V(.965,-.571,-.29),.694,52.,.021)
    elif i==1902:
        a=ramp(1905.,1911.,f)
        s.aim[0]-=.31+a*.461;s.lean+=.39*a
        s.solve()
        c.frame(s.head+V(.072-1.347*a,.0,-.062),s.flat@V(.51,-.956,-.237),.674+.075*a,41.,.012)
        c.speed=.75*window(f,1904.,1906.,1911.,1915.)
    elif i==1929:
        c.frame(V(.0,1.311+11.5*u,.141),[.0,-1.,.223-.247*ramp(1941.,1966.,f)],9.388,36.,.026*sin(pi*u))
        c.dust.clear()
        for side in [-1,1]:
            for k in range(4):
                x=.22+.461*k+2.43*u
                c.fog(x*side,3.39+10.*u+k,.072,.544+.49*u,.711)
        c.speed=.698
    elif i==1969:
        c.frame(V(.0,.37,8.86),[.21,-.521,-1.57],14.97,17.89,-.38+.658*u)
        c.lines.clear()
        def jetsky():
            P=g.hands[-1]
            c.ray(P,P+V(3.12*cos(u*7.64),-1.493*sin(u*7.64),-.741),.139,1.38)
        c.fx=jetsky
    elif i in (2178,2260):
        if i==2178:
            # The action crosses the frame, rather than keeping both torsos centred.
            pan=ramp(2178.,2241.,f)
            jolt=max(pulse(f-t,1.02) for t in (2181,2190,2199,2208,2217,2227,2237,2247,2256))
            c.shake=.004+.008*jolt
            c.frame(V(-.661+1.035*pan,.11,1.331+.051*sin(.212*f)),[.216+.327*pan,-1.,.081+.161*pan],
                    1.677+.113*sin(u*4.61)-.104*jolt,32.,.135+.061*sin(.108*f))
            s.wind=1.24;s.sway=-.33+.18*sin(.227*f)
            c.dust.clear()
            c.fx=lambda:jets(c,g,V(.68,.128,.097),.081)
            c.arc=.861*max(pulse(f-t,1.716) for t in (2221.,2239.,2242.,2257.))
        else:
            c.fx=None;c.lines.clear();c.flares.clear();c.dust.clear()
            s.on=g.on=False
            c.frame(V(-.363,.411,1.326),[.072,-1.,.128],4.73+2.27*u,39.,-.08*u)
            c.shake=.062*(1.-u*.69)
    elif i==2312:
        g.lean+=.314*ramp(2327.,2342.,f);g.twist-=.359*ramp(2313.,2333.,f)
    elif i==2351:
        t=ramp(2352.,2361.,f)
        g.lean+=.161*t;g.aim[0]-=.153;g.bank+=.096
        g.arm(1,-.108,.271+.291*t,.051+.108*t)
        c.frame(V(.427,.02,1.889),[.377,-1.,.677],3.49-.62*u,37.,.481)
    elif i==2411:
        a=ramp(2483,2518,f)
        g.look(-.097+.301*a,.143-.104*a,-.143)
        c.portrait(g,.382-.089*a,-.054,.032,.185,.309-.034*a,-.021,59.)
    elif i in (2519,2544):
        c.portrait(g,.114-.023*ramp(2519,2574,f),-.001,-.444,.05,.792,-.038,68.,.082)
    elif i in (2862,2889):
        q=ramp(2862.,2894.,f)
        c.frame(V(.004,-.531,1.266+.018*q),[.206-.113*q,-1.,.348+.112*q],.681+.096*q,30.,-.051+.121*q)
    elif i==3316:
        c.frame(V(-.059,-.347,1.473),[.226,-1.,.147],.739-.107*u,51.,.157)
    elif i==3461:
        g.look(-.584,.084,.029)
        c.portrait(g,.712,-.112,-1.788,.011,.034,-.051,55.,.034)
    elif i==4127:
        c.portrait(s,.347-.019*u,-.034,.049,-.16,-.171,.004,53.)
        s.aim[1]+=.032*sin(.6*f)
    elif i==4286:
        a=ramp(4299.,4335.,f)
        c.portrait(g,.454-.048*a,-.039,.011,.004,.006,-.004,68.)
        g.aim[1]+=.082+.052*a;g.lean+=.042*a
    elif i==4379:
        c.portrait(s,.779,-.107,.009,-.222,-.032,-.026,59.)
    elif i in (4520,4566):
        a=ramp(4565.7,4568.4,f)
        c.frame(V(.026,-.08,1.389),[-.062,-1.,.117],.996+.164*a,48.,-.021)
        openhand=ramp(4521.,4541.,f)
        for sign in (-1,1):
            h,hand,roll,R,pole=g.absA[sign]
            h=h+V(sign*(.103+.058*(1.-openhand)),-.033*openhand,-.103+.071*openhand)
            g.reach(sign,h,1,align=R@Ry(sign*.227*openhand)@Rz(sign*.223*openhand),pole=pole)
        if i==4566:
            s.p=V(.274+.617*(1.-a),-.737,.883);s.wind=.68
    elif i==4609:
        lead=ramp(4610.7,4615.8,f);arc=ramp(4614.8,4622.6,f)
        tail=ramp(4624.,4640.,f)
        s.p[0]=-1.076-4.87*(1.-ramp(4625.,4634.,f))
        a=ramp(4611.,4618.7,f)
        g.absL[1]=(mix(V(.223,.129,.116),V(.494,-.589,1.284),a)+V(.018*tail,-.052*tail,-.119*tail+.091*sin(a*pi)),Ry(1.371*a)@Rx(-1.091*a)@Rz(.02+.433*tail))
        g.look(-.476-.577*arc,.248*arc,.024-.353*arc)
        g.arm(-1,-.164,.31-.147*arc,-.117-.369*arc)
        g.arm(1,.141,-.431+.217*arc,.074+.083*arc)
        c.frame(V(.14-.132*lead+.095*tail,-.181-.097*arc,1.536-.43*lead-.07*arc),
                [.148-.332*lead,-1.,.221+.067*lead],1.007+.63*lead+.171*tail,17.82,-.071+.052*lead-.019*tail)
        c.shake=.009*pulse(f-4615.,2.77)
        c.speed=.324+.666*pulse(f-4617.,4.11)
    elif i==4641:
        g.aim+=V(-.033*ramp(4717.,4728.,f),-.033*ramp(4718.,4727.,f),.022)
    elif i==4843:
        c.portrait(g,.069-.005*u,-.001,1.303,.143,.214,.035,76.,.084)
    elif i==4895:
        a=ramp(4895.,4900.,f);shock=ramp(4921.,4928.,f);wind=ramp(4927.,4948.,f)
        c.shake=.017*pulse(f-4898.4,1.43)+.016*pulse(f-4925.,2.9)
        c.frame(V(-.03,.0,1.436+.028*a-.023*shock),[-.122,-1.,-.499],1.876+.209*(1.-a)+.024*wind,46.,-.027)
        s.wind=1.176-.394*ramp(4903.,4918.,f)+.536*shock
        s.sway=-.342+.561*shock
        c.dust.clear()
    elif i==5093:
        for d in c.dust:d[4]*=.382
        c.frame(V(.153,.0,1.487),[-.041,-1.,-.406],1.462,54.,-.009)
    elif i==5267:
        c.dust.clear()
        c.portrait(g,.615-.008*u,-.064,.019,-.027,.042,.0,67.)
        g.aim[0]=.042-.039*u;g.aim[1]=-.051+.033*u
def expression(c):
    f=c.f;i=c.key
    # gaze follows the pupil in millimetres, upper lids lead the jaw by a few frames
    for b,actor in enumerate((c.S,c.G)):
        if not actor.on:continue
        d=c.drive[b*22]
        eye=list(c.lookG if b else c.lookS)
        if b:
            if i in (106,182,535,870,1593,2411,2862,2889,3316,3855,4286,4520):
                d[2]=min(1.,.109+d[2]);d[5]=-.354;d[8]=sat(d[8]+.18*(1.-d[3]));eye[1]-=.56
            if i==2411:
                read=ramp(2476.,2486.,f)
                d[4]=.533*(1.-read);d[5]=-.484;d[8]=.57-.382*read
                d[0]=.106+.119*window(f,2414.,2421.,2436.,2442.)+.238*read
                eye[1]=-1.421+1.71*read
            if i in (2519,2544):
                d[2]=.768;d[8]=.198;d[3]=.427+.36*ramp(2544.,2554.,f)
                eye[0]-=1.27
            if i==4286:
                breath=window(f,4309.,4331.,4359.,4378.)
                d[2]=.861+.139*breath;d[8]=(.464+.171*breath)*(1.-d[1])
                d[4]=min(d[4],.34+.217*breath);d[5]=-.52
                eye[1]=-1.46+.56*ramp(4329.,4334.,f)
            if i==4566:
                d[3]=ramp(4567.,4571.,f);d[8]*=1.-d[3];d[2]*=1.-.56*d[3]
                eye[0]=1.26+2.584*ramp(4566.,4568.,f)
            if i==4641:
                q=ramp(4716.7,4721.1,f);a=ramp(4722.9,4726.4,f)
                d[0]=.071+.157*q+.229*a;d[2]=.713-.517*q;d[3]=.177+.821*q
                d[4]=.419-.372*q;d[5]=-.669;d[6]=.37*a;d[7]=-.31+.647*q;d[8]=.34*(1.-q)
                eye[0]=-1.441-2.576*ramp(4715.,4718.7,f);eye[1]=-.869+1.984*ramp(4716.,4719.,f)
            if i in (4843,4895):
                d[3]=.976;d[2]=.168;d[5]=-.537;d[8]=.026
            if i in (5267,5633):
                d[2]=.068;d[3]=.364;d[4]=.0;d[5]=-.534;d[8]=.086
                eye[1]=-1.428+1.028*ramp(5320.,5355.,f);eye[0]*=.582
        else:
            if i in (263,450,710,999,1341,1787,1902,2089,3743,4187,4379):
                d[2]=.0;d[4]=.0;d[5]=-.156;d[8]*=.24;d[0]*=.62
            if i==1787:eye[0]=-2.79+4.254*ramp(1813.,1817.,f)
            if i==2178:
                d[3]=.285;d[0]=.063;d[5]=-.146;eye[0]=3.27
            if i==4127:
                d[0]=.892+.092*sin(f*.251);d[1]=0.;d[2]=0.;d[3]=1.;d[4]=.121
                d[5]=-.912;d[6]=.0;d[7]=.643;d[8]=0.;d[9]=0.
                eye[0]=-.383+1.33*sin(f*1.01);eye[1]=.956+.482*sin(f*1.24)
            if i==4379:
                eye[1]=-1.74;d[7]=-.533
            if i==5093:
                smile=window(f,5115.,5124.,5178.,5193.)
                d[5]=.472*smile;d[7]=.534*smile;d[3]=.049;d[8]=.029
        d[2]*=1.-.39*d[1];d[8]*=1.-d[1]
        actor.talk,actor.blink,actor.anger,actor.pupil=map(float,d[:4])
        eye[2]=float(d[4]);eye[3]=float(d[5])
        if b:c.lookG=tuple(eye)
        else:c.lookS=tuple(eye)
def muscles(c):
    f=c.f;O=c.drive
    for b,h in enumerate((c.S,c.G)):
        if not h.on:continue
        j=b*22+1
        if c.key==2178:
            for z in (0,1):
                t=[2182,2200,2218,2238,2257] if z else [2191,2209,2228,2248]
                snap=max(pulse(f-v+.441,2.144) for v in t)
                O[j,2+2*z]=sat(.481*O[j,2+2*z]+.586*snap)
                O[j,3+2*z]=sat(.452*O[j,3+2*z]+.519*(1.-snap))
            O[j,1]=sat(.57+.419*abs(h.twist))
        if c.key==4895 and not b:
            O[j,2]=sat(.221+.779*ramp(4895.,4898.,f)-.246*ramp(4907.,4926.,f))
            O[j+2,1]=sat(.176+.822*ramp(4896.,4899.,f)-.27*ramp(4926.,4949.,f))
            O[j,1]=.729+.261*pulse(f-4897.,2.6)
        if c.key==4609 and b:
            O[j,1]=.428+.572*window(f,4610.,4615.,4629.,4642.)
            O[j+17,0]=.526+.467*window(f,4611.,4618.,4628.,4641.)
        O[j,7]=sat(.742*O[j,7]+.296*O[j-1,4]+.246*O[j-1,2])
    return c
def emulsion(c):
    def follow(pt,x,y,a=1.):
        h=(pt-c.E)@c.B
        c.E+=a*(c.B[:,0]*(h[0]+(x-.5)*h[2]*36./c.mm)+c.B[:,1]*(h[1]+(y-.5)*h[2]*20.25/c.mm))
        c.focus=-h[2]
    f=c.f
    if c.key==4609:
        lead=ramp(4610.,4617.,f);late=ramp(4627.,4639.,f)
        follow(c.G.head,.304-.075*lead-.018*late,.748+.025*lead-.031*late,.968)
        # Real foreground shoulder and scalp, then a fast pass beyond camera left.
        # The destination on the far side is hand matched to the last profile shot.
        s=c.S
        arrive=ramp(4611.6,4613.65,f);rush=ramp(4620.,4625.,f)
        s.yaw=3.417+.048*arrive-.057*rush
        s.lean=.329+.128*arrive;s.wind=.01+.147*rush;s.aim[0]=.28
        s.solve()
        d=.316-.082*arrive+.041*rush
        x=1.634-.715*arrive+1.264*rush
        y=1.224-.239*arrive+.266*rush
        H=c.E+c.B@V((x-.5)*36.*d/c.mm,(y-.5)*20.25*d/c.mm,-d)
        origin=s.p+H-s.head
        end=V(-.871,1.178,.912)
        # Pass outside the camera frustum on a smooth arc and enter from the left.
        u=ramp(4625.,4631.49,f)
        if f<4625.:s.p=origin
        else:
            s.p=mix(origin,end,u)+V(.68*sin(2.*pi*u),-2.91*sin(pi*u),.037*sin(pi*u))
            s.yaw=mix(3.41,1.446,u);s.lean=.432-.257*u
        s.solve()
        for j,n in enumerate(bones[:22]):
            if n in s.pose:c.bones[j]=s.pose[n]
    if c.key==815:c.E[2]=max(.32,c.E[2])
    if c.key==1787:follow(c.S.head,.413,.55)
    if c.key==1902:follow(c.S.head,.42+1.61*ramp(1905.,1911.,f),.552)
    if c.key==3316:follow(c.G.head,.562,.646,.671)
    if c.key==4895:
        follow(c.S.head,.253,.644,.61)
        # Kickback of the camera, then a still beat. Source exposures advance on 2s at the head.
        kick=track(f,(4894,0.,0.),(4895,-.032,.014),(4896,.211,.083),(4898,-.073,-.061),(4899,.047,.03),(4901,-.028,-.047),(4902,.031,.008),(4905,0.,0.))
        c.E+=c.B[:,0]*kick[0]+c.B[:,1]*kick[1]
        c.mm*=1.+.196*pulse(f-4896.,1.21)+.041*pulse(f-4901.,1.56)
        c.B=c.B@Rz(-.058*pulse(f-4896.,1.29)+.063*pulse(f-4898.,1.12))

    if c.key in (1787,3461,4379,4520,5267): c.mm/=1.+.01*{1787:2.,3461:2.,4379:3.,4520:1.,5267:3.}[c.key]*c.progress
    return c
