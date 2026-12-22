"""Fifth pass. Markers refer to the source clock. Camera targets are in world metres."""
from acting import *
def hang(i,f):return .237*sin(.35*f)
def stage5(c):
    s,g=c.S,c.G;i=c.key;f=c.f;u=c.progress;w=ease(u)
    def wide(P,d,width,mm,roll=.0):c.frame(P,d,width,mm,roll)
    def head(p,sz,ang,az=.0,tilt=.0,h=-.035,x=.0,mm=58.):c.portrait(p,sz,h,az,tilt,ang,x,mm)
    if g.on and i in (535,549,570,582,604,633,650,663,815,840,1529,1593,1652,2106,4520,4566,4609):
        g.girdle={}
        for n in (-1,1):
            movement=ramp(4610.,4618.,f) if i==4609 else sin(.109*f)
            amount=.502+.48*n*movement
            g.girdle[n]=V(-.008*n*amount,-.019*amount,.013*amount-.006)
    if i==0:
        c.frame(V(.011,-.14,1.289),[.113,-1.,.21],.788-.097*ramp(13,27,f),52.,.023)
    elif i==106:
        g.lean+=.082*ramp(134,171,f)
    elif i==182:
        g.aim[1]+=.074-.122*ramp(221.,243.,f)
        head(g,1.132-.171*u,.013,-.229,.182,-.146,.015)
    elif i==263:
        s.wind=.8+.127*w;s.sway=.69+.226*sin(4.33*u)
    elif i==450:
        head(s,1.134-.165*w,.231,.009,.143,-.164,-.012,49.)
        s.look(-.094-.227*ramp(454.,461.,f),-.084,.018)
        s.wind=.76;s.sway=.64
    elif i==486:
        thrust=ramp(486.,490.4,f);h=ramp(490.,528.,f);release=ramp(528.,533.6,f)
        g.lean+=.372*thrust-.163*release;g.twist-=.13*thrust;g.bank-=.336*thrust
        g.aim[1]-=.183*thrust
        g.absL[-1]=(g.p+mix(V(-.21,-.275,-.42),V(-.473-.009*h,-.732,.269+.062*h-.44*release),thrust),
            Rz(-.227+.372*h)@Rx(-.827-.11*h)@Ry(.21))
        g.absL[1]=(g.p+V(.217,.124,-.32-.027*h),Rz(.274)@Rx(.63))
        g.arm(1,.261,-.153,-.162+.132*h);g.arm(-1,-.083,.25,-.136)
        s.lean+=.143*thrust;s.aim[1]-=.18;s.p[0]+=.793*thrust;s.p[2]+=.137*thrust
        s.sway=.444;s.wind=.966
        c.dust.clear()
        c.fog(-.585,.21,.05,.97+.168*h,.446)
        c.fog(.693,.47,.18,.51+.236*h,.391)
        c.shake=.006*pulse(f-491.,2.74)
        wide(g.p+V(.362,-.047,.226),[-.55,-1.,.294],4.367-1.122*thrust+.117*release,18.26,.064-.103*h)
    elif i==535:
        h=ramp(534,540,f)
        head(g,.311-.036*h,-.437+.11*w,.213,.143,-.034,.19*(1-h)+.017,53.)
        g.aim[1]+=.044
    elif i==549:
        g.twist+=.416-.836*w;g.lean+=.31
        g.arm(1,.17,-.319,-.093-.16*w);g.arm(-1,-.19,.239,-.261)
        g.solve()
        wide(g.head+V(.11,.0,-.167),[.261,.96,.071],1.169-.078*u,44.,-.307+.218*u)
    elif i==570:
        a=ramp(572.,579.,f)
        g.lean=.733-.568*a;g.bank=-.249+.417*a
        g.look(-.167,.079,-.113)
        g.arm(1,.126,-.413+.882*a,-.078+.102*a,1)
        g.arm(-1,-.139,.489-.847*a,.129-.32*a,1)
        g.solve()
        wide(g.head+V(.126,-.048,-.104),[.1+.27*a,-1.,.011-.537*a],.728+.279*a,33.,.342-.186*u)
        c.fx=lambda:jets(c,g,V(-.631,.421,.391),.116)
    elif i==582:
        a=ramp(585.,599.,f)
        g.lean=.742-.189*a;g.twist+=.27*a;g.look(.279,-.041+.264*a,-.116)
        head(g,.461-.062*u,.368+.097*u,-.642,.31,-.057,-.067,53.)
        def backfire():
            P=g.at(.145,-.066,-.032)
            c.glow(P,.092);c.ray(P,P+.271*Z,.052,.276)
        c.fx=backfire
    elif i==604:
        bank=ramp(606.,611.,f);cast=ramp(612.,615.,f);turn=ramp(618.,624.,f);away=ramp(624.,630.,f)
        g.lean=.493-.412*bank-.156*turn;g.twist=.571-.989*bank+.726*turn
        g.yaw=-.093-.154*bank+.395*turn;g.look(.151+.013*turn,.084+.02*cast,-.091)
        g.solve()
        for n,weight in ((1,1.-turn),(-1,turn)):
            h=g.hands['LShoulder' if n==1 else 'RShoulder']
            align=Rz(.31*n)@Ry(-n*.27)@Rx(-pi+.19)
            strike=g.head+V(n*(.226+.144*away),-.541,-.256+.026*bank+.073*away)
            draw=h+V(.337*n,-.061,-.119)
            g.reach(n,mix(draw,strike,weight),1,align=align,pole=V(.837*n,.041,-.712))
        wide(g.head+V(.161-.233*turn,-.13,-.298+.191*bank+.037*turn),
            [.094-.267*turn,-1.,-.163-.12*turn],.698+.472*bank-.428*turn+.48*away,44.,.041-.286*turn)
        c.flares.clear();c.lines.clear()
        def arc():
            for n,q in ((1,1.-turn),(-1,turn)):
                P=g.hands[n];k=cast if n==1 else away
                c.glow(P,.036+.032*q*k)
                c.ray(P,P+V(n*(.23+.743*k),-.4,.029-.213*away),.038+.083*q*k,.232+.432*q*k)
        c.fx=arc
        c.flash=.047*pulse(f-616.,2.76)+.26*ramp(627.,629.,f);c.speed=.634
    elif i==633:
        wide(g.p+V(.0,.0,.22),[.243,-1.,-.742],3.15+.292*u,32.,-.207+.399*w)
        c.speed=.728
        def weave():
            for side in (-1,1):
                a=g.hands[side]
                for j in range(5):
                    ph=(.395*j-2.44*u)*side
                    b=g.p+V(.811*sin(ph)+.269*side,-.684*cos(ph),.173+.163*side+.069*j)
                    c.ray(a,b,.071-.008*j,.644-.091*j)
                    a=b
        c.fx=weave
    elif i in (650,663):
        t=ramp(650.,661.,f);h=ramp(663.,698.,f)
        g.p[0]-=.243;g.look(-.117,.373,.044)
        s.p[0]=.186+.194*h;s.p[1]=-.39;s.p[2]=.564+.109*(1.-h)
        s.aim[1]=-.65;s.sway=-.613;s.wind=.422
        g.arm(1,.493-.212*h,.166+.133*h,-.017+.089*u,1)
        g.arm(-1,-.447,.173,-.07,1)
        if i==663:
            g.absL[-1]=(g.p+V(-.716,-.234,-.364),Rx(.981))
            g.absL[1]=(g.p+V(.834,-.035,-.077),Ry(-1.273))
        wide(V(.0,-.02,1.996-.119*h),[.124,-1.,-1.32],2.667+.195*t-.278*h,32.,-.173+.137*w)
    elif i==710:
        head(s,.319-.017*u,-2.678+.056*u,-.055,.069,-.037,.016,59.)
    elif i in (815,840,870):
        high=ramp(822.,834.,f)
        g.p[2]+=2.716
        g.lean=.192-.233*high;g.bank=-.067-.176*high;g.yaw=-.459
        g.twist=-.28+.44*high
        g.look(-.053,.212-.227*high,-.068)
        theta=-.961+2.415*high
        # Angle out from the hip in the sagittal plane with the heel turned out.
        g.absL[1]=(g.p+V(.287,-.239-.573*cos(theta),.813*sin(theta)),
            Rz(-1.033*high)@Ry(.317*high)@Rx(-2.614*high))
        g.absL[-1]=(g.p+V(-.14,-.036,-.58-.079*high),Rx(.682))
        g.arm(-1,-.166,.063,-.452);g.arm(1,.125,-.061,-.351)
        if i!=870:
            width=4.912-1.291*high+.116*w
            wide(g.p+V(.0,.0,.058),[.036,-1.,-.396],width,22.,-.126+.168*high)
        if i==815:
            def flare():
                P=g.hands[1]
                c.glow(P,.136*(1.-high))
                c.ray(P,P+V(-.797,.33,-2.12),.173*(1.-high),1.52*(1.-high))
            c.fx=flare
    elif i==999:
        s.aim[1]+=.086;s.bank-=.116
        head(s,.844-.054*u,.128,.166,-.311,-.119,-.006,52.)
    elif i==1341:
        s.sway=.68+.14*sin(u*pi)
    elif i in (1529,1593):
        load=ramp(1535.,1573.,f);g.aim[1]+=.277*load+.218*ramp(1594.,1646.,f)
        g.lean+=.213*load
        if i==1593:
            g.solve();wide(g.head+V(.0,-.014,-.071),[-.003,-1.,.327],.794-.033*w,46.,.013)
    elif i==1652:
        g.aim[1]+=.446*(1.-ramp(1653.,1664.,f))
    elif i==1787:
        s.aim[0]+=.226*ramp(1797.,1808.,f)
    elif i==1929:
        t=ramp(1929.,1940.,f);p=ramp(1944.,1967.,f)
        # Low tracking camera, just over the floor. The runners clear the foreground early.
        for person in (g,s):person.p[1]+=9.64*t
        wide(V(0.,3.52+13.34*u,.219),[.0,-1.,.382-.38*p],6.837+2.83*w,31.,.055*sin(7.2*u))
        c.fx=None if f>1940 else c.fx
        c.shake=.016*pulse(f-1957.,6.)
    elif i==1969:
        wide(V(.0,.12,8.93),[.168+.24*sin(u*5.311),-.39,-1.45],14.213,17.61,-.618+1.26*u)
    elif i==2106:
        a=ramp(2107.,2119.,f);b=ramp(2122.,2147.,f)
        g.lean-=.172*a;g.aim[1]-=.059*a;g.twist+=.248*b
        g.arm(1,.164,.28+.041*a,-.083-.372*b);g.arm(-1,-.241,-.035,-.227)
        g.solve()
        wide(g.head+V(.081,.02,.763*(1.-a)-.167),[-.191,-1.,-.662],1.177-.184*a+.217*b,39.,.17)
    elif i==2178:
        # Keep the outside arm winding while the inside shoulder punches past the lens.
        pan=ramp(2179.,2235.,f)
        flee=ramp(2187.,2227.,f)
        s.p[0]-=.32*flee;s.p[1]+=.082*flee
        s.aim[0]+=.192*flee
        g.aim[0]+=.151*ramp(2214.,2254.,f)
        e=max(pulse(f-t,1.091) for t in (2182,2191,2200,2208,2217,2227,2237,2247,2256))
        s.sway=.285+.17*sin(.193*f);s.wind=1.19
        c.fx=lambda:jets(c,g,V(.869,.127,.237),.058)
        wide(V(-.449+.733*pan,.021,1.374),[.113+.194*pan,-1.,.007+.184*pan],
             1.312+.051*sin(4.3*u)-.088*e,38.,.159+.086*sin(.11*f))
        c.shake=.004+.003*e
    elif i==2411:
        a=ramp(2479.,2508.,f)
        g.look(-.167+.332*a,.086-.114*a,.143)
        head(g,.419-.123*a,-.434+.123*a,.037,.202,-.059,.013,61.)
    elif i in (2519,2544):
        c.portrait(g,.107-.028*ramp(2519.,2573.,f),-.001,-.311,.022,-.615,-.033,69.,.086)
    elif i==2816:
        fwd=ramp(2817.,2840.,f)
        s.lean+=.273*(1.-w);s.aim[1]-=.117
        s.arm(1,-.311,.248,-.112,0);s.arm(-1,.337,.218,-.037-.3*w,0)
        head(s,.829+.266*w,.141-.178*w,.257,-.231,-.137)
    elif i in (2862,2889):
        b=ramp(2874.,2893.,f);a=ramp(2865.,2883.,f)
        g.aim[1]+=.062
        wide(V(.016,-.552,1.277+.047*b),[.452-.28*b,-1.,.285+.146*b],
             .851-.139*a+.104*b,26.,-.172+.21*b)
    elif i==3256:
        g.solve()
        wide(g.hands["RShoulder"]+V(.013,-.018,.026),[-.411,.835,.356],.364+.217*w,35.,.347)
    elif i==3849:
        g.solve()
        wide(g.hands["RShoulder"]+V(.061,-.011,-.029),[-.604,-1.,.254],.44,41.,.196)
    elif i in (3743,4187):
        s.aim[1]+=.053;wide(V(.03,.0,1.341),[.069,-1.,.081],1.61-.157*w,54.,.021)
    elif i==4286:
        a=ramp(4303.,4331.,f)
        head(g,.491-.08*a,.006,.019,.079,-.039,-.003,71.)
        g.aim[1]+=.121+.015*a
    elif i==4379:
        head(s,.733,-.117,.087,-.096,-.093,.014,63.)
    elif i==4581:
        c.portrait(g,.159-.029*w,-.001,-.083,.07,-.183,-.014,68.,.085)
    elif i==4609:
        # Long leg silhouette. The trailing elbow circles forward during the recovery.
        t=ramp(4611.,4615.,f);q=ramp(4615.,4622.,f);a=ramp(4627.,4640.,f)
        g.arm(-1,-.114,.213+.148*t,-.017-.389*q-.091*a)
        g.arm(1,.174,-.391-.113*t,.026+.089*q)
        g.aim[0]-=.101*t;g.aim[2]-=.09*q
    elif i==4641:
        g.aim[1]+=.058+.023*ramp(4716.,4722.,f)
    elif i==4895:
        s.sway=.077+.263*ramp(4922.,4938.,f)
        s.wind=1.22-.341*ramp(4901.,4921.,f)+.43*ramp(4922.,4934.,f)
    elif i==5093:
        s.wind+=.11;s.sway-=.117
    elif i==5267:
        head(g,.574,.004,.044,-.031,-.06,.0,68.)
    elif i==5775:
        wide(V(-1.061,15.,4.746),[-.097,-1.,-.061],51.+7.77*w,30.,-.014)
def framing(c):
    f=c.f;i=c.key
    def pin(p,x,y,k=.85):
        h=(p-c.E)@c.B
        c.E+=k*(c.B[:,0]*(h[0]+(x-.5)*h[2]*36./c.mm)+c.B[:,1]*(h[1]+(y-.5)*h[2]*20.25/c.mm))
        c.focus=max(.08,-h[2])
    if i==486:
        pin(c.G.head,.593,.742,.957)
    if i in (815,840):
        pin(c.G.p,.495,.418+.03*ramp(815,838,f),.952)
    if i==2178:
        p=ramp(2208.,2234.,f)
        n=mix(c.S.head,c.G.head,p)
        x=mix(.409-.527*ramp(2178.,2217.,f),1.059-.406*ramp(2213.,2248.,f),p)
        pin(n,x,.644+.061*p,.343)
    if i==4895:
        c.mm*=1.054
        if f>4920.:
            kick=track(f,(4920,.0,.0),(4924,.028,-.049),(4926,-.05,.016),(4928,.015,.043),(4930,.0,.0),(4935,-.016,.021),(4939,.026,-.014),(4943,.0,.007),(4949,.0,.0))
            c.E+=c.B[:,0]*kick[0]+c.B[:,1]*kick[1]
    c.E[2]=max(ground(*c.E[:2])+.056,c.E[2])
    return c
def expression5(c):
    f=c.f;i=c.key
    for b,h in enumerate((c.S,c.G)):
        if not h.on:continue
        d=c.drive[b*22];L=list(c.lookG if b else c.lookS)
        if b:
            if i in (535,570,582,604,633,870,1593,1652,2106,2411,2862,2889,3316,4286,4520):
                d[2]=sat(.83*d[2]+.221)
                d[7]=min(1.,max(-1.,d[7]-.22))
                d[5]=min(-.282,d[5])
            if i==535:
                d[4]=.027;d[0]=.019;d[8]=.6;L[0]=-.66;L[1]=-.78
            if i==2411:
                d[4]=.869-.53*ramp(2467.,2489.,f)
                d[0]=.093+.101*window(f,2421.,2431.,2443.,2451.)+.262*ramp(2498.,2516.,f)
                d[7]=.52-.974*ramp(2454.,2473.,f)
                L[0]=1.28-3.47*ramp(2476.,2481.,f)
            if i==4286:
                strength=window(f,4302.,4330.,4358.,4378.)
                d[0]=max(d[0],.078+.192*strength-.192*window(f,4328.,4332.,4336.,4341.))
                d[4]=.19+.25*strength
                L[1]=-.818+.922*ramp(4338.,4343.,f)
            if i==4520:
                d[8]=.446;d[4]=.391*(1.-ramp(4546.,4558.,f));d[0]*=.664
            if i==4641:
                hold=window(f,4681.,4688.,4715.,4720.)
                d[4]=.708+.259*hold-.684*ramp(4718.,4724.,f)
                d[0]=.064+.061*hold+.239*ramp(4718.,4725.,f)
                d[5]=-.496-.241*hold;d[7]=-.418+.933*ramp(4716.,4721.,f)
                L[0]=-1.76-2.002*ramp(4716.,4719.,f)
            if i in (5267,5633):
                d[0]=.132+.096*pulse(f-5290.,19.) if i==5267 else .073
                d[2]=.0;d[3]=.116;d[4]=.0;d[8]=.225
                L[1]=-.58-.768*ramp(5301.,5348.,f)
            d[10]=sat(.22*d[2]+.44*d[4]+.17*d[8])*(1.-d[1])
            d[11]=sat(.452*d[4]+.16*d[0]+.201*pulse(f-2433.,16.))
        else:
            if i in (263,450,710,999,1341,1787,1902,2089,2816,3743,4187,4379,5093):
                d[8]=(.464 if i not in (710,2089) else .08)*(1.-d[1])
                d[3]=min(.194,d[3])
                if i in (263,450,3743,4187):
                    d[0]*=.68;d[7]*=.58
            if i==450:L[0]=1.614-2.249*ramp(453,457,f);L[1]=-.737
            if i==4127:
                d[0]=.98-.116*pulse(f-4142.,4.69)+.086*pulse(f-4162.,6.)
                d[7]=.494-.097*sin(.118*f)
            if i==4895:
                d[2]=.984;d[4]=.0;d[5]=-.554;d[0]=.004;d[8]=.718
            d[10]=sat(.215*d[2]+.238*d[8])*(1.-d[1]);d[11]=.17*d[0]
        h.talk,h.blink,h.anger,h.pupil=map(float,d[:4])
        L[2]=float(d[4]);L[3]=float(d[5])
        if b:c.lookG=tuple(L)
        else:c.lookS=tuple(L)
def load5(c):
    d=c.drive;f=c.f;i=c.key
    for b,h in enumerate((c.S,c.G)):
        if not h.on:continue
        j=b*22;B=c.bones
        for n,side in enumerate((-1,1)):
            m=j+3+9*n
            reach=sat(.35+.762*float(h.axes[:,1]@B[m,:3,2]))
            knee=sat(.65*(1.-float(B[m+6,:3,2]@B[m+7,:3,2])))
            wind=sat(.28+side*.73*h.twist+.28*abs(h.lean))
            e=0.
            if i==2178:
                hits=[2191,2200+9,2228,2248] if side<0 else [2182,2200,2218,2238,2257]
                e=max(pulse(f-a+1.29,2.12) for a in hits)
            if i==4895 and not b and side<0:e=.641*ramp(4895,4899,f)+.344*pulse(f-4898.,1.61)
            if i==4609 and b and side>0:e=window(f,4611.,4617.,4623.,4641.)
            d[j+1,8+n*2]=sat(.529*reach+.271*wind+.538*e)
            d[j+1,9+n*2]=sat(.463*d[j+1,1]+.326*wind+.411*e)
            if not b:
                d[m,4]=sat(.58*d[m,2]+.32*reach+.41*e)
                d[m+1,2]=.524*d[m+1,0]+.253*e+.157*abs(h.twist)
            d[m+6,3]=sat(.391*knee+.314*d[m+6,0]+.576*e)
            d[m+7,2]=sat(.181+.61*d[m+7,0]+.24*e)
    return c
