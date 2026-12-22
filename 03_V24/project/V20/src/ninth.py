"""V9 acting, contact silhouettes and lens moves. Positions are in world space."""
from eighth import *
from face9 import direct_face
from pursuit9 import chase9,lookout,optical,d0,focal9
def block9(c):
    g,s,f,i=c.G,c.S,c.f,c.key
    if i==0:
        # Breath into the mechanical lock. Do not move the targets of the fingers.
        g.lean+=.028*pulse(f-22.,7.)-.042*pulse(f-43.,4.)
        g.bank+=.033*sin(.153*f)
    elif i in (106,182):
        g.aim[1]-=.092*ramp(153.,196.,f)+.028*pulse(f-247.,8.)
        g.aim[0]+=.091*ramp(167.,184.,f)
    elif i==428:
        g.aim[1]-=.351*ramp(428.,438.,f)
        g.aim[2]+=.17*ramp(432.,440.,f)
    elif i==486 and 1 in g.absA:
        sweep=window(f,486.25,488.9,526.,532.)
        a,m,r,A,p=g.absA[1]
        g.reach(1,a+V(-.143,.027,-.159)*sweep,m,r,A,p)
        g.aim[0]+=.225*sweep
        g.aim[1]-=.091*sweep
    elif i==535:
        g.aim[1]-=.226;g.aim[0]-=.063
    elif i==570:
        g.aim[1]-=.169
    elif i==604:
        g.aim[1]-=.075
    elif i==750:
        chase9(c)
    elif i==1053:
        opening=ramp(1054.,1064.,f)
        g.solve()
        p=g.hands['LShoulder']
        g.absA.pop(1,None)
        g.reach(1,p+V(.256+.207*opening,-.16,.034+.156*opening),1,roll=.614,pole=V(.097,-.67,-.67))
        g.aim[1]-=.184*opening
        c.fx=lambda:c.glow(g.hands[1],.083+.43*opening,.98)
    elif i==1683:
        k=ramp(1684.,1700.,f)
        j=pulse(f-1701.,3.8)+.311*pulse(f-1733.,2.7)
        g.bank+=.106*(1.-k)-.035*j;g.twist-=.236*(1.-k)
        for n in (-1,1):
            g.arm(n,n*(.14+.057*j),.132+.184*k,-.461+.083*j-.047*ramp(1740.,1774.,f),0,-n*.438)
    elif i==1829 and g.on:
        g.aim[1]-=.123
    elif i in (1787,1902):
        s.aim[0]+=.412*(1.-ramp(1803.,1824.,f)) if i==1787 else .203
    elif i==2178:
        # The torso dodges before the active wrist crosses the nose plane.
        # Stay outside the cheek on the near side, over the ear on the far side.
        g.aim[1]-=.079
        for n,(w,u,z,d) in c.reach7.items():
            if u<.001:continue
            a,mode,roll,R,pole=g.absA[n]
            w=w.copy()
            w[1]-=n*u*(.056 if n>0 else .006)
            w[2]+=(.028 if z>0. else -.019)*u
            g.reach(n,w,mode,roll,R,pole)
            c.reach7[n]=(w,u,z,d)
    elif i==2411:
        g.aim[1]-=.543-.143*ramp(2508.,2518.,f)
        g.aim[2]+=.087
    elif i==2816:
        resetarms(s)
        # Open the arms out of the brake, shoulders trail the direction of travel.
        t=ramp(2816.,2831.,f);u=ramp(2832.,2854.,f)
        s.twist=-.26+.554*t-.162*u
        s.bank=.192*sin(t*pi)-.066*u
        s.look(.09-.206*t+.178*u,-.128-.246*sin(t*pi)+.092*u,-.101*sin(t*pi))
        s.arm(-1,-.158+.174*u,-.355+.581*u,-.312-.197*u,0,.093)
        s.arm(1,.151-.121*u,.348-.252*u,-.221-.341*u,0,-.178)
        s.sway=.69*sin(.099*(f-2816.));s.wind=.331+.614*(1.-u)
    elif i==3316:
        g.aim[1]-=.296
    elif i==4286:
        g.aim[1]+=.064
    elif i==5093 and 1 in s.absA:
        # Carry the pointing hand around the outside of the elbow, not through it.
        x,m,r,A,p=s.absA[1]
        up=pulse(f-5116.7,4.16)
        drop=pulse(f-5184.1,2.6)
        s.reach(1,x+V(.037*up,-.223*up-.097*drop,-.062*up),m,r,A,p+V(.188*up,.276*up,.0))

def finish9(c):
    g,s,f,i=c.G,c.S,c.f,c.key
    u=c.progress
    if i==0:
        a=ramp(11.,22.,f);k=ramp(39.,49.,f)
        lens(c,V(.012-.035*a+.027*k,-.152,1.297-.033*a+.024*k),[-.078+.092*a,-1.,.12],.713+.044*a-.036*k,63.,.021-.027*a)
    elif i==72:
        q=ramp(74.,81.,f);j=pulse(f-81.5,1.5)
        lens(c,V(.117-.213*q,.011,.278-.038*j),[-.276,-1.,.337],1.642+.109*q,47.,-.056-.029*j)
    elif i in (106,182):
        z=track(f,(106.,.766),(128.,.873),(158.,1.082),(182.,1.223),(206.,1.294),(248.,1.281),(263.,1.253))[0]
        lens(c,V(-.062,-.174,z),[-.195,-1.,.175],.94+.061*ramp(145.,182.,f)-.078*ramp(182.,259.,f),52.,-.033)
    elif i==263:
        lens(c,s.p+V(.483,0.,-.037),[-.046,-1.,.091],3.534,53.,-.04)
    elif i==428 and f>=437.5:
        if f<441.5:
            a=ramp(437.,441.,f)
            lens(c,g.head+V(.028,.04,.046),[.035,-1.,.014],2.269-1.17*a,26.,-.159)
        else:
            portrait(c,g,.258-.036*ramp(442.,445.,f),.035,-.015,.064,.126,.162,49.)
    elif i==486:
        boost=window(f,486.45,489.,513.,528.)
        B=c.bones[33]
        B[:3,0]*=1.+.212*boost;B[:3,1]*=1.+.102*boost
        B[:3,:3]=Ry(.141*boost)@Rx(-.495*boost)@B[:3,:3]
        c.E+=V(-.072,.016,.064)*boost
        c.B=c.B@Rz(-.057*boost)
        c.mm+=.59*boost;c.focus+=.083
    elif i==535:
        portrait(c,g,.329-.063*u,.01,-.017,.443,.204,-.253,56.)
        c.lookG=(-1.61,.27,.39,0.)
    elif i==549:
        t=ramp(552.,569.,f)
        lens(c,g.anchor+V(.022,-.04,-.214),[-.83,-1.,-.293],.817+.208*t,34.,.244)
    elif i==570:
        a=ramp(573.,581.,f)
        lens(c,mix(g.hands['LWrist'],g.anchor+V(-.079,.0,-.207),.157+.843*a),[-.113,-1.,-.063],.513+.542*a,38.,.264-.169*a)
    elif i==582:
        portrait(c,g,.522-.117*ramp(585.,598.,f),.034,-.021,.357,.231,-.348,49.)
    elif i==633:
        lens(c,g.p+V(-.112,.01,.152),[.494,-1.,-.593],2.843,32.,.139-.28*u)
    elif i==650:
        # Shoulder-level foreground, back of Saitama's head occludes part of the arc.
        lens(c,s.head+V(-.028,.209,.254),[.219,-1.,-.686],1.092,31.,.104-.054*u)
    elif i==663 and f<691.:
        q=ramp(663.,670.,f);k=ramp(684.,691.,f)
        p=mix(g.p,s.head,.391)+V(.021,-.134,-.069)
        lens(c,p,[.014,-1.,-1.037],1.791+.263*q-.284*k,27.,-.167+.079*q)
    elif i==750:
        lens(c,lookout(f),optical,d0*36./focal9,focal9)
    elif i==870:
        lens(c,g.head+V(-.019,-.156,-.018),[-.15,-1.,.032],.447,54.,-.046)
    elif i==1053:
        lens(c,V(-.153,.166,1.207),[.216,-1.,1.392],3.265-.231*u,37.,.256-.172*u)
    elif i==1093:
        t=ramp(1093.,1116.,f)
        lens(c,g.head+V(.337,-.165,-.102),[-.151,-1.,.201],1.411+.408*t,36.,-.11+.071*t)
    elif i==1147:
        lens(c,V(16.72,1.13,3.48),[-.837,-1.,.194],15.42,33.,.116)
    elif i==1298:
        lens(c,g.p+V(.054,.0,.321),[1.,.002,.125],13.51-1.47*u,44.,.008)
    elif i==1652:
        lens(c,g.head+V(.018,.0,-.12),[.012,-1.,.071],.981+.137*u,47.,.012)
    elif i==1683:
        q=ramp(1683.,1689.,f);b=ramp(1749.,1786.,f)
        line=V(.144,-1.,.286+.158*q)
        mid=(g.hands[-1]+g.hands[1])*.5
        lens(c,mix(g.p+V(-.12,.0,.158),mid+V(.032,.077,-.085),q)+V(.0,.0,.026*b),line,.862+.589*q+.046*b,45.,-.092*(1.-q)+.014*sin(.105*f))
    elif i==1829 and g.on:
        q=ramp(1858.,1873.,f)
        lens(c,V(.0,.0,1.04+.081*q),[-.036,-1.,-.188],5.201-.467*q,25.,-.109)
    elif i==1929:
        a=ramp(1929.,1942.,f);k=ramp(1942.,1955.,f);r=ramp(1953.,1967.,f)
        lens(c,V(.0,2.13+3.12*a+3.23*k+6.73*r,.511+11.56*r),[.013,-1.,1.999-1.651*a-.273*k-1.14*r],8.23+7.1*a+6.61*k+7.42*r,30.,.009)
    elif i==2178:
        near,far=c.reach7[1][1],c.reach7[-1][1]
        hit=max(near,far)
        for n,m in ((1,34),(-1,25)):
            w,q,z,d=c.reach7[n]
            if q<=0:continue
            for j,k in ((m,.119),(m+1,.334),(m+2,.293)):
                c.bones[j,:3,:2]*=1.+k*q
            c.bones[m+2,:3,2]*=1.+.117*q
        take=ramp(2196.,2253.,f)
        t=mix(s.head,g.head,.054+.844*take)
        t+=V(-.065-.148*take,-.123,-.043-.063*take+.038*sin(.31*f)+.112*near*max(-1.,min(1.,c.reach7[1][2]*6.)))
        lens(c,t,[-.023+.369*take,-1.,.114+.136*take],1.149+.362*take-.064*hit,32.,.226-.111*take+.077*sin(.316*f))
        c.E+=V(.013*sin(.96*f),.0,.016*cos(1.28*f))*hit
    elif i==2312:
        portrait(c,g,.677,.097,-.123,1.146,.124,-.101,57.)
    elif i==2411:
        k=ramp(2508.,2518.,f)
        portrait(c,g,.467-.044*u,.032-.048*k,-.043,.053-.166*k,.329,-.206+.161*k,55.)
    elif i in (2519,2544):
        t=ramp(2519.,2522.,f)
        portrait(c,g,.134-.064*t-.003*u,.104-.069*t,-.006+.007*t,1.102-.929*t,-.018,-.16,81.)
        c.lookG=(.007,.031,.373,0.)
    elif i==2574:
        acquire=ramp(2662.,2695.,f)
        az=.237+.128*sin((f-2574.)*.079)*(1.-acquire)
        lens(c,s.p+V(.486*(1.-acquire),.0,.038),[az,-1.,.374-.109*acquire],26.95-16.66*acquire,61.,.022*(1.-acquire))
    elif i==2816:
        k=ramp(2834.,2859.,f)
        lens(c,s.head+V(.051-.032*k,.012,-.225+.099*k),[-.061,-1.,-.337],1.448-.569*k,47.,-.093+.121*k)
    elif i in (2862,2889):
        a=ramp(2865.,2885.,f);q=ramp(2902.,2937.,f)
        lens(c,g.anchor+V(-.01,-.303-.076*a,-.214+.012*q),[.127,-1.,.466],1.092-.236*a+.04*q,40.,.104-.081*a)
    elif i==3128:
        lens(c,g.head+V(-.055,.045,-.104),[-.43,1.,.294],.63,46.,-.066)
    elif i==3172:
        lens(c,mix(g.head,s.head,.512)+V(-.081,-.08,-.052),[.036,-1.,-.058],1.09,53.,.02)
    elif i==3316:
        portrait(c,g,.489+.051*u,.008,-.059,.42,.268,-.147,55.)
    elif i==3855:
        portrait(c,g,.657-.083*u,.013,-.054,.962,.098,-.012,58.)
    elif i==4127:
        portrait(c,s,.441-.103*ramp(4130.,4158.,f),-.039,-.021,.058,-.127,-.179+.101*u,36.)
    elif i==4286:
        portrait(c,g,.399-.033*u,.005,-.017,.017,.123,.003,66.)
    elif i==5267:
        portrait(c,g,.682+.036*u,.005,-.016,.041,-.209,.004,63.)
    elif i==5633:
        portrait(c,g,.187-.034*u,.024,-.019,.424,.371,-.185,62.)
    if i==5093:
        for j in (3,12):
            H=c.bones[chains(c,j)[0]]
            if j==12 and 5178.<=f<=5187.:
                roll=track(f,(5178.,.29,.05,-.96),(5180.,.42,.39,-.81),(5181.,.39,.774,-.46),(5183.,.093,.954,.264),(5184.,-.113,.64,.761))
                H[:3,:3]=axis(H[:3,3],H[:3,3]-roll,V(.84,.51-.096*(f-5178.),.11))
            H[:3,:3]=limit_joint(H[:3,:3],c.bones[j+1,:3,:3],1.052)
    if i<4475 or i>=5093:direct_face(c)
    return c
