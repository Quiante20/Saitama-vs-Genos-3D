"""Retakes using source-clock key poses, in metres. F0 corresponds to Blender 1."""
from seventh import *
def lens(c,tgt,ray,width,mm=51.,roll=0.,plane=None):
    direction=norm(np.asarray(ray,dtype=float))
    e=tgt+direction*width*mm/36.
    e[2]=max(e[2],ground(*e[:2])+.082)
    u=norm(tgt-e);x=norm(np.cross(u,Z));B=np.stack([x,np.cross(x,u),-u],axis=1)@Rz(roll)
    c.B=B;c.E=e;c.mm=mm;c.focus=max(.076,np.dot((tgt if plane is None else plane)-e,u))
def portrait(c,h,width,x,y,angle=0.,up=0.,roll=0.,mm=56.):
    A=h.HR
    lens(c,h.head+A@V(x,-.076,y),A@V(sin(angle),-cos(angle),up),width,mm,roll)
def resetarms(h):
    h.absA.clear();h.arms.clear();h.girdle={}
def clear(c):
    c.fx=None;c.shake=0.;c.lines.clear();c.flares.clear();c.dust.clear();c.blast=.0;c.flash=.0
def loadup(c):
    g,s,f,i=c.G,c.S,c.f,c.key
    if i==1454:
        clear(c)
        g.absA.clear();g.arm(1,.218,.291,-.317);g.arm(-1,-.16,.29,-.31)
        g.lean=.71;g.twist=.064;g.bank=-.147;g.aim=V(.064,-.387,-.047)
        s.p[0]=-10.68;s.p[1]=2.437;s.wind=.813;s.sway=-.551
    elif i==1529:
        clear(c);resetarms(g)
        # Closed fist travels towards us, then sinks below the line of sight.
        k=ramp(1530.,1545.,f);lean=ramp(1540.,1577.,f);b=pulse(f-1542.,3.27)
        g.set(.0,.0,-.135,.767,.354+.221*lean,-.116-.199*lean,-.126-.087*lean)
        g.look(.157-.073*lean,.064+.111*lean,-.194+.133*lean)
        g.girdle={1:V(.016,-.025-.047*k,.052),-1:V(.0,.032,-.087)}
        g.solve()
        a=g.hands['LShoulder']
        g.reach(1,a+V(-.023+.066*k,-.423-.102*k,.052+.019*k+.029*b-.152*lean),0,
                roll=-.113-.241*k,pole=V(.478,.092,-.991))
        g.arm(-1,-.203,.217,-.42)
        g.leg(1,.49,.159);g.leg(-1,.362,-.191)
        c.light=.968
    elif i in (1593,1652,1677):
        clear(c);resetarms(g)
        # Bring the wrists under the chest before the backswing. Head drives the pop-up.
        re=ramp(1593.,1615.,f);fold=ramp(1615.,1648.,f)
        pop=ramp(1658.,1669.3,f);brake=pulse(f-1669.,2.265)
        g.set(.0,.0,.011,.708-.124*fold+.131*pop,.415+.459*fold-.924*pop+.041*brake,-.304*(1.-re),-.09*(1.-re))
        g.look(.034*(1.-re),.123+.226*fold-.147*ramp(1655.,1667.,f),-.027)
        g.girdle={n:V(.011*n,-.039*(1.-fold)+.061*pop,.096*fold+.022*brake) for n in (-1,1)}
        g.solve()
        for n,side in ((-1,'R'),(1,'L')):
            p=g.hands[side+'Shoulder'];tau=f-1.016*n
            d=track(tau,(1592.,.183,-.187,-.386),(1617.,.133,.134,-.404),
                (1645.,.081,.353,-.179),(1658.,.091,.398,.054),
                (1668.,.024,.317,.113),(1677.,.047,.266,.07),(1683.,.161,.343,-.357))
            if n==1:d=mix(V(-.014,-.529,.021),d,re)
            h=ramp(1631.,1658.,tau)
            g.reach(n,p+d*V(n,1.,1.),0,roll=-.344*n,pole=V(n*.639,-.136,-1.)*(1.-h)+V(n*.177,-.164,1.)*h)
            g.leg(n,.438,.206*n)
        c.light=1.02
    elif i==1683:
        clear(c);resetarms(g)
        k=ramp(1683.,1697.,f);t=ramp(1739.,1764.,f)
        g.set(.0,1.45,.0,.788-.143*k+.071*t,.393+.38*k-.228*t,.054,-.037)
        g.aim=V(.0,-.2,.03)
        g.solve()
        for n in (-1,1):
            g.leg(n,.359,.267*n,.0,.01,.39)
            g.arm(n,n*.147,.254+.064*k,-.47-.05*t,0)
        c.scar=.0;c.light=.393;c.speed=.084
    elif i in (2862,2889):
        clear(c);resetarms(g)
        snap=ramp(2864.,2877.6,f);lock=ramp(2880.,2891.,f)
        power=sum(pulse(f-t,1.621) for t in (2885.,2897.,2905.,2914.,2956.))
        g.set(0.,0.,-.012,.724,.41-.281*snap+.118*lock,.086-.174*snap,.106-.087*snap)
        g.look(-.072+.143*snap,.274-.246*snap,-.083+.062*lock)
        g.girdle={n:V(n*.021,-.027*snap-.021*power,.03*n*(1.-snap)) for n in (-1,1)}
        g.solve()
        for n,tag in [(-1,'R'),(1,'L')]:
            a=g.hands[tag+'Shoulder']
            z=ramp(2863.7+.617*n,2876.1+1.377*n,f)
            w=g.anchor+V(n*(.093+.002*lock),-.527+.012*power,-.151+.073*lock+n*.011*(1.-lock))
            w=mix(a+V(n*.312,.25,.189*n-.017),w,z)+V(n*.163,-.142,-.256)*sin(z*pi)
            g.reach(n,w,0,roll=-n*(.76+.664*z-.129*lock),align=Rx(-1.461)@Rz(-n*1.397),pole=V(n*.5,1.,-.671))
            g.leg(n,.443,.193*n)
        c.light=.827;c.blast=.093*lock
def panels(c):
    g,s,f,i=c.G,c.S,c.f,c.key
    if i==1454:
        arm=g.hands['LShoulder']
        lens(c,arm+V(-.169,.423,.012),[1.,.228,.04],.823,37.,-.017)
    elif i==1529:
        k=ramp(1531.,1547.,f);d=ramp(1556.,1592.,f)
        W=g.hands['LWrist']
        lens(c,mix(g.head,W,.383)+V(.025,.013,-.029+.039*k),[.026,-1.,.146-.121*k],.847+.159*k-.064*d,41.,-.016+.063*k)
        g.anger=.921
        c.lookG=(2.46,1.99,.617,.0)
        c.drive[22,[0,1,2,4,7,8,9,10,11]]=[.104+.11*pulse(f-1553.,9.),.117,.972,.739,-.201,.264,.046,.269,.291]
        c.heat=.911
    elif i==1593:
        q=ramp(1595.,1619.,f)
        lens(c,g.anchor+V(.0,.085,-.134),[.037,-1.,.219+.176*q],1.026-.16*q,50.,.027)
        c.heat=.853
    elif i==1652:
        lift=ramp(1658.,1669.,f)
        lens(c,mix(g.head,g.anchor,.41)+V(.0,-.08,.036-.089*lift),[.012,-1.,-.056-.089*lift],.964-.162*lift,42.,.017)
        g.anger=1.;g.pupil=.146+.341*lift
        gate=window(f,1662.,1667.,1672.,1678.)
        g.talk=.087+.367*gate
        c.lookG=(.093,.738,1.,.0)
        c.drive[22,:12]=[g.talk,.019,1.,g.pupil,1.,0.,.019,-.131,.39-.272*lift,.118,.514,.644]
    elif i==1677:
        lens(c,g.hands['RShoulder']+V(-.051,-.019,.008),[-.319,-1.,.28],.539,38.,-.519)
    elif i==1683:
        q=ramp(1683.,1709.,f)
        lens(c,g.p+V(.0,-.01,-.338-.087*q),[.084,-1.,.467],1.385+.098*q,45.,-.034)
    elif i in (2862,2889):
        a=ramp(2865.,2879.,f);jump=ramp(2880.,2892.,f)
        mid=(g.hands['RWrist']+g.hands['LWrist'])*.5
        t=mix(g.head+V(.0,.0,-.049),mid+V(.016,-.002,-.022+.011*jump),a)
        lens(c,t,[.112,-1.,.347+.201*jump],1.173-.352*a+.008*jump,39.+7.*a,.024-.071*jump)
        c.heat=.953;c.lookG=(.81,1.012,.794,.0)
        c.drive[22,2]=.951;c.drive[22,8]=.251;c.drive[22,4]=.79
    # Each visor is a separate knuckle shell. Keep it locked to the animated wrist.
    if i in (1529,1593,1652,1677,1683,2862,2889,2965,3026):
        for n,side,k in [(-1,'R',27),(1,'L',36)]:
            H=c.bones[k]
            if H[3,3]<.5:continue
            j=bones.index('G_'+side+'visor')
            if i==1529 and n==1:
                H[:3,:3]*=1.157
                # The knuckle cowl has two tapered fins at the back and four inset ring lights.
                lift=ramp(1532.,1553.,f)
                for r in range(2):
                    m=2*r-1
                    a=bones.index('G_Lshutter'+str(r))
                    V0=V(.027*m+.007,-.009,-.112)
                    T=Rx(-.994+.159*lift)@Ry(-m*.186-.336-.056*lift)
                    c.bones[a]=H@tr(V0,T@np.diag([.999,.58,.443+.035*lift]))
                for r in range(4):
                    m=r-1.5
                    idx=bones.index('G_Lpod'+str(r))
                    c.bones[idx]=H@tr(V(.025*m,.017,-.116),Rx(.603)@np.diag([.315,.315,.263]))
            c.bones[j]=H@tr(V(.0,.001,.0),np.diag([1.025,1.018,1.032]))
            if i in (2862,2889):
                F=c.bones[k-1]
                H[:3,:3]*=1.453;c.bones[j,:3,:3]*=1.453
                for r in range(6):
                    p=bones.index('G_'+side+'pod'+str(r))
                    q=bones.index('G_'+side+'shutter'+str(r))
                    if c.bones[p,3,3]:
                        v=window(f,2888.+r,2896.+r,2955.+.4*r,2966.+r)
                        w=pulse(f-2896.-r,1.529)
                        inner=(n==-1 and r in (0,1)) or (n==1 and r in (2,3))
                        high=(n==-1 and r==5) or (n==1 and r==4)
                        for idx in (p,q):
                            M=c.bones[idx]
                            M[:3,3]+=F[:3,2]*(.021*w-.034*v)+V(n*(.057 if inner else .011),-.012,-.016 if high else .011)*v
                            M[:3,:3]*=1.+(-.481 if inner else .024 if high else .219)*v
                        c.bones[p,:3,:3]=c.bones[p,:3,:3]@Rz(n*.71*v)
                        # Stop the inboard fins before they enter the opposite arm's space.
                        if inner:
                            for idx,box in ((p,(.0285,.0285,.155)),(q,(.015,.032,.14))):
                                M=c.bones[idx];x=n*M[0,:3];a=n*M[0,3]
                                span=abs(x[0])*box[0]+abs(x[1])*box[1]+max(x[2]*box[2],-x[2]*.017)
                                safe=max(.29,min(1.,(a-.007)/max(.0001,span)))
                                M[:3,:3]*=safe
                                if a-safe*span<.007:M[0,3]=n*(.007+span*safe)


def acting8(c):
    g,s,f,i=c.G,c.S,c.f,c.key
    if i==263:
        s.aim[2]=-.079+.058*ramp(274.,293.,f)
        s.lean=.044
    elif i==450:
        x=ramp(449.,466.,f)
        s.bank=-.103+.061*x;s.aim=V(.077,-.011-.088*x,-.176+.063*x)
    elif i==535:
        g.look(.28,.081,-.074)
    elif i==604:
        g.talk=.217
        g.aim[0]+=.059-.421*ramp(619.,626.,f)
        g.aim[1]-=.111
    elif i==710:
        s.look(-.092,.01,.089)
    elif i==999:
        clear(c);resetarms(s)
        k=ramp(999.,1016.,f);open1=ramp(1008.,1032.,f)
        s.set(.0,.0,-.189,1.741-.281*k,-.11+.247*k,-.028,-.271+.091*k)
        s.look(-.063,.25,-.174)
        s.arm(-1,-.161,.16,-.512,1);s.arm(1,.496,.181,.047-.104*open1,1,roll=-.861)
        s.wind=1.236;s.sway=1.101-.581*open1
        s.leg(1,.171,.441,.746);s.leg(-1,.192,-.369,.539,1.)
    elif i==1053:
        clear(c)
        s.lean=.358;s.bank=.294;s.look(-.062,-.079,-.167)
        s.sway=.84;s.wind=.37
        c.light=.397
    elif i==1136:
        c.dust.clear();c.blast=.049
    elif i==1298:
        clear(c)
        g.lean=.454-.11*ramp(1299.,1321.,f);g.twist=-.112;g.bank=-.051
        g.arm(1,.029,.484,-.021);g.arm(-1,-.134,-.287,-.297)
        g.leg(1,.539,.161);g.leg(-1,.536,-.198)
        c.scar=.0
    elif i==1341:
        clear(c)
        rise=ramp(1345.,1378.,f)
        s.lean=.794*(1.-rise);s.bank=.108*(1.-rise);s.twist=.089
        s.look(.07,-.49*(1.-rise)+.049,-.037)
        s.sway=-.46;s.wind=.132+1.053*(1.-rise)
        g.p[0]+=6.872;g.p[1]=-.309
        c.scar=.0
    elif i in (1787,1902):
        clear(c)
        turn=ramp(1796.,1818.,f)
        s.set(.0,.0,-2.112+.151*turn,.938,.014,.043,-.021)
        s.look(-.38+1.476*turn,.04-.071*turn,.01)
        s.wind=.262;s.sway=.349
        if i==1902:
            d=ramp(1907.,1914.,f)
            s.bank=.046+.244*d;s.aim[0]+=.228*d
            s.lean+=.38*d;s.p+=V(-1.743*d,-.292*d,-.246*d);s.wind+=d
    elif i==1886:
        clear(c);c.light=.36;c.arc=.0;c.debris=.87;c.speed=.043
    elif i==2106:
        g.twist+=.166*ramp(2111.,2124.,f)
        g.aim[1]+=.253
        g.absA.pop(-1,None)
        g.arm(-1,-.184,.183,-.367+.638*ramp(2126.,2141.,f))
    elif i==2148:
        c.dust.clear()
        for j in range(4):
            a=ramp(2152.+2.17*j,2166.+j*3.,f)
            c.fog(-.096+(-1)**j*.226*j,.09-.23*j,.351+.879*a,.21+1.028*a,2.21*a)
    elif i==2411:
        jolt=ramp(2509.,2518.,f)
        g.look(.124+.693*jolt,.147-.146*jolt,-.206+.287*jolt)
        g.twist+=.253*jolt
        g.bank-=.073
    elif i in (2519,2544):
        g.look(-.14,.061,.023)
    elif i==2816:
        q=ramp(2816.,2838.,f)
        s.lean=.157+.308*sin(q*pi)-.142*ramp(2846.,2857.,f)
        s.aim[2]=-.231*sin(q*pi);s.wind=.47
    elif i==3026:
        c.flares.clear();c.lines.clear();c.fx=None;c.light=.793
        g.aim[0]-=.242;g.aim[1]+=.101
    elif i==3128:
        c.flares.clear();c.lines.clear();c.fx=None;c.light=.842

def shot8(c):
    g,s,f,i=c.G,c.S,c.f,c.key
    if i==263:
        lens(c,s.p+V(.306,.0,.023),[-.014,-1.,.099],3.683,56.,-.058)
    elif i==450:
        q=ramp(456.,468.,f)
        portrait(c,s,2.388-1.923*q,.023,-.409+.379*q,.017,.129,-.138+.098*q,49.)
        c.lookS=(.606,-.781,.0,.0)
        c.drive[0,0]=.126;c.drive[0,6]=.506;c.drive[0,3]=.193
    elif i==535:
        portrait(c,g,.342-.048*c.progress,-.019,-.022,-.376,.264,.166,47.)
        c.lookG=(2.792,1.517,.392,.0)
        c.drive[22,8]=.439;c.drive[22,2]=.938
    elif i==582:
        portrait(c,g,.645-.198*ramp(584.,593.,f),.061,-.013,.467,.271,-.367,51.)
        c.lookG=(-2.142,-.47,.471,.0)
    elif i==604:
        q=ramp(610.,617.,f);u=ramp(619.,625.,f)
        t=mix(g.anchor+V(-.064,-.055,-.24),g.head+V(.24,.0,-.131),q)
        lens(c,mix(t,g.anchor+V(.0,-.008,-.121),u),[-.237,-1.,.123-.816*u],.432+.664*q+.168*u,44.,-.421+.346*u)
        c.drive[22,0]=.019+.616*pulse(f-618.,4.77)
    elif i==710:
        portrait(c,s,.348-.013*c.progress,.014,.0,.17,.112,2.793,62.)
        c.lookS=(.753,1.12,.0,.0);c.drive[0,3]=.21
    elif i==999:
        k=ramp(999.,1011.,f)
        lens(c,s.head+V(.042,.0,-.389+.261*k),[-.022,-1.,-.463],1.067+.062*k,46.,-.117)
        c.lookS=(-1.31,-1.84,.0,.0)
    elif i==1053:
        lens(c,s.p+V(-.988,.042,-.176),[.187,-1.,1.383],3.61,38.,.276)
    elif i==1298:
        lens(c,g.p+V(.056,.0,.349),[1.,.002,.138],9.23,41.,.019)
    elif i==1341:
        rise=ramp(1345.,1377.,f)
        lens(c,V(-1.12,1.315,1.343+.099*rise),[-1.,-.01,.018],1.186,42.,-.02)
        c.lookS=(-.291,.987,.012,.0)
    elif i in (1787,1902):
        lens(c,V(-.042,.0,1.573),[-.15,-1.,-.252],.827,52.,.002)
        c.lookS=(-1.27,-.363,.0,.0)
    elif i==1929:
        h=ramp(1929.,1943.,f);k=ramp(1941.,1957.,f);r=ramp(1953.,1967.,f)
        lens(c,V(.0,1.772+5.40*h+4.91*k+6.45*r,.361+.261*h+12.8*r),[.013,-1.,2.27-1.91*h-.338*k-1.079*r],7.76+4.08*h+7.65*k+5.28*r,35.,.012)
    elif i==2106:
        a=ramp(2107.,2115.,f)
        lens(c,g.head+V(-.052*a,.0,.685*(1.-a)-.112*a),[.293,-1.,-.233-.42*ramp(2122.,2137.,f)],.886,41.,.257)
    elif i==2312:
        portrait(c,g,.764,.104,-.166,1.191,.192,-.074)
    elif i==2411:
        q=ramp(2508.,2518.,f)
        lens(c,g.head+V(.013-.077*q,-.082,-.057),[-.11,-1.,.489],.429+.041*q,62.,-.166)
        b=window(f,2506.,2514.,2518.,2521.)
        c.drive[22,1]*=.414;c.drive[22,3]=.154+.703*b;c.drive[22,4]=.88;c.drive[22,8]=.223*(1.-b)
        c.lookG=(-.114+3.173*ramp(2506.,2511.,f),.714,.88,.0)
    elif i in (2519,2544):
        portrait(c,g,.123,.031,-.004,.195,-.044,-.144,65.)
        c.drive[22,8]=.052;c.drive[22,3]=.339;c.lookG=(.631,.0,.38,.0)
    elif i==2816:
        k=ramp(2833.,2857.,f)
        lens(c,s.head+V(.112-.139*k,.0,-.16+.116*k),[.012,-1.,-.263],1.249-.648*k,52.,-.064)
    elif i==3026:
        q=ramp(3027.,3077.,f)
        lens(c,g.head+V(.079,.0,-.053),[.294,-1.,.053],.63-.083*q,49.,.074)
        c.lookG=(1.526,.079,.97,.0);c.drive[22,4]=.961;c.drive[22,2]=1.
    elif i==3128:
        lens(c,g.head+V(.025,-.03,-.135),[-.035,1.,.291],.772,51.,.187)
    elif i==3172:
        lens(c,mix(g.head,s.head,.52)+V(-.14,-.01,-.065),[.071,-1.,-.018],1.13,52.,.013)
        c.lookS=(-1.537,-.267,.0,.0)
    return c




def retake(c):
    loadup(c)
    acting8(c)
def finish8(c):
    panels(c)
    return shot8(c)
