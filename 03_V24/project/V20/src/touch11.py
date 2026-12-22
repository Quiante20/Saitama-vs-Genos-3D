"""The bait and turn. The cheek moves into a waiting left index finger."""
from rig import V, Rz, Rx, Ry, norm, ramp, pulse, mix, track
from eighth import lens

def pose(c):
    if c.key!=3128:
        return c
    f,g,s=c.f,c.G,c.S
    turn = ramp(3169.,3176.,f)
    press = ramp(3174.,3177.,f)
    recoil = pulse(f-3177.,2.39)
    settle = ramp(3178.,3195.,f)
    for a in (g,s):
        a.absA.clear(); a.absL.clear(); a.arms.clear(); a.girdle={};a.feet.clear()
        if hasattr(a,'support'):del a.support
    g.set(0.,0.,.02,.844,.222-.026*turn,.035+.694*turn+.077*settle,.028*turn)
    g.look(-.024+.101*ramp(3153.,3170.,f)+1.525*ramp(3169.,3174.9,f)+.061*recoil+.008*settle,
           -.126+.103*turn+.087*recoil,-.046-.022*turn-.039*recoil)
    g.arm(-1,.054,.554,.171,1,.204)
    g.arm(1,-.084,.546,.191-.038*turn,1,-.164)
    g.leg(-1,.34,.19);g.leg(1,.32,-.24)
    g.girdle={1:V(.018,-.051,.028-.049*turn),-1:V(-.004,.0,.033)}
    g.solve()
    H=g.HR
    A=g.head
    # Left glove, thumb to the right on screen. Lock the pad to the cheek,
    # using its interpolated normal as the support for the distal phalanx.
    pt=V(.0538,-.063,-.036)
    normal=norm(V(.863,-.437,-.255))
    r=.796
    ball=V(-.05,.007,-.172)
    C=A+H@(pt+normal*(.013*r+.0022))
    close=ramp(3169.,3175.,f)
    R=Rz(.071-.229*turn)@Ry(.061+.291*turn)@Rx(3.593+.303*turn)@Rz(-.08+.146*turn)
    if f<3164.5:
        tx,ty,tz=track(f,(3128.,-.057,.148,-.128),(3132.,-.046,.15,-.111),
                        (3137.,-.014,.153,-.092),(3146.,.009,.193,-.074),(3151.,.016,.161,-.103),
                        (3156.,.021,.179,-.081),(3162.,.029,.195,-.082),(3165.,.043,.195,-.084))
        R=Rz(-.171+.323*ramp(3150.,3165.,f))@Ry(-.22+.21*ramp(3130.,3140.,f))@Rx(3.684-.121*ramp(3159.,3165.,f))
        W=A+V(tx,ty,tz)-R@V(.002,0.,-.181)*r
        hand=1
    else:
        target=mix(A+V(.048,.173,-.092+.032*ramp(3164.,3170.,f)),C,close)+V(.0,.043*pulse(f-3172.,1.872),0.)
        W=target-R@(ball*V(.82,.9,1.056))*r
        hand=2
    s.set(-.325,.388,.58,.931,.132,.04).look(.06,.109)
    s.reach(1,W,hand,align=R,pole=V(.07,.26,-1.))
    s.leg(-1,.17,-.121);s.leg(1,.161,.06)
    s.wind=.091
    c.camFunc=None;c.fx=None;c.shake=0.
    c.done()
    c.bones[15 if hand==1 else 16,:3,:3]*=r
    c.bones[15,:3,0]*=.747
    c.bones[16,:3,:3]*=V(.82,.9,1.056)
    c.drive[:22]=0.;c.drive[23:]=0.
    c.drive[22]=[.026+.134*press,.061*recoil,.72-.219*turn,.19+.63*turn-.166*recoil,.452+.228*turn,-.144,0.,.45,.195,.391,.119,.051]
    c.lookG=(.64+.72*press,-.48,.463+.2*turn,-.174)
    c.light=.473-.094*turn
    lens(c,A+V(.012+.016*turn,.024,-.073+.012*turn),V(.082+.387*turn,1.,.014-.026*turn),
         .509-.002*turn-.012*settle,52.,-.16+.111*turn)
    return c

def skin(shader):
    # Ring of compressed tissue around the pad. Push the centre away from
    # the fingertip and roll the lit ridge up towards the lower eyelid.
    key='if(b==0){'
    return shader.replace(key,key+"""
        if(shot==3128. && a==22 && kind==11. && source>3173.){
            float k=smoothstep(3174.,3176.7,source);
            vec3 dis=pos-vec3(.0538,-.063,-.036);
            vec3 ax=normalize(vec3(.863,-.437,-.255));
            float d=length(dis);
            vec3 tang=dis-ax*dot(dis,ax);
            float r=length(tang);
            float t=exp(-3000.*d*d);
            float lip=exp(-6000.*(d-.025)*(d-.025));
            vec3 bend=tang/max(.001,r);
            p+=k*(ax*(.0057*lip-.00098*t)+tang*.127*t+.0015*lip*vec3(.0,.0,1.));
            N=normalize(N+k*bend*(68.*(d-.025)*lip-5.88*r*t));
        }
""",1)

def post(shader):
    # Hold a dark silhouette in front of the blast. Let the left cheek catch
    # direct light only as he turns into the glove.
    key='if(shot==3026.||shot==3128.){'
    return shader.replace(key,"""
    if(shot==3128. && actor){
        float a=smoothstep(3171.,3176.,t);
        float keyLight=dot(N,normalize(vec3(.86,-.38,.41)));
        float keyMask=smoothstep(.18,.49,keyLight);
        float hotEdge=smoothstep(.07,.44,keyLight)*rim;
        if(robot&&face){
            vec3 ink=c;
            float m=smoothstep(.02,.12,dot(ink,vec3(.28,.6,.12)));
            float split=smoothstep(.03,.23,keyLight);
            c=mix(vec3(.055,.017,.016),vec3(1.33,.93,.61),split)*(.16+.94*min(c,.91))*m;
            c+=ink*vec3(.277,.152,.104)*(1.-split*m)+vec3(1.27,.651,.37)*hotEdge;
            vec2 delta=p-loc7(16,vec3(-.05,.007,-.172));
            c*=1.-.83*a*bell(length(delta)/.066);
            vec2 eyeVec=p-loc7(22,vec3(.035,-.085,.003));
            float optic=smoothstep(.013,.044,dot(ink,vec3(.21,.59,.2)));
            c=mix(c,ink*vec3(.37,.29,.141)+vec3(.0,.0,.007),a*bell(length(eyeVec*vec2(1.,2.1))/.125)*(.71+.269*optic));
            vec2 earVec=p-loc7(22,vec3(.076,.001,-.009));
            c*=1.-.865*a*bell(length(earVec*vec2(1.,.6))/.124);
            vec2 muzzle=p-loc7(22,vec3(.0,-.091,-.064));
            c*=1.-.763*a*bell(length(muzzle*vec2(1.,3.1))/.079);
        }else{
            vec3 low=robot?vec3(.074,.029,.023):vec3(.43,.071,.058);
            c=c*low+vec3(.71,.203,.047)*(robot?1.:.62)*keyMask;
            c+=vec3(2.92,1.341,.36)*(hotEdge+.15*rim);
            if(!robot)c*=vec3(.851,.288,.242);
            else c+=vec3(.052,.013,.004)*(1.-keyMask);
        }
    }else
    """+key,1)
