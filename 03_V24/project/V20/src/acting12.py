"""Shot-local face acting. Units are source frames and millimetres for the gaze.
Keep performance on the rig and the same twelve blend shapes that go to Blender.
"""
from math import exp
from world import Rx, Ry, Rz


def _turn(c, actor, slot, pitch, yaw=0., tilt=0.):
    # Rotate about the existing neck socket. Face, hair and ears share the joint.
    bone = c.bones[slot]
    before = bone[:3, :3]
    after = before @ Rz(yaw) @ Rx(pitch) @ Ry(tilt)
    bone[:3, 3] += (before - after) @ (0., .005, -.083)
    bone[:3, :3] = after
    actor.HR = after
    actor.head = bone[:3, 3].copy()
    actor.pose[actor.name+'head'] = bone.copy()


def _commit(c, slot, x, y):
    d = c.drive[slot]
    h = c.G if slot else c.S
    h.talk, h.blink, h.anger, h.pupil = map(float, d[:4])
    # Shader gaze xy, teeth and lip-corner controls zw.
    gaze = (float(x), float(y), float(d[4]), float(d[5]))
    if slot:
        c.lookG = gaze
    else:
        c.lookS = gaze


def pose(c):
    f = float(c.f)
    shot = c.key
    def ramp(a, b):
        t = min(1., max(0., (f-a)/(b-a)))
        return t*t*(3.-2.*t)
    def beat(t, span):
        return exp(-((f-t)/span)**2)

    if c.G.on and shot in (106,182,535,582,870,1529,1593,1652,2411,3026,3128,
                           3172,3316,3855,4286,4520,4641,5267,5633):
        d = c.drive[22]
        x,y = c.lookG[:2]
        if shot in (106,182):
            # His eyes finish finding the target before his chin settles.
            focus = ramp(184,191)
            entry = ramp(132,173)
            breath = beat(227,7)
            press = ramp(203,223) - ramp(229,237)
            _turn(c,c.G,22,.119*ramp(159,197)-.039*breath,-.136*entry-.064*ramp(190,210),-.016*press)
            x = -1.1-1.16*ramp(157,163)-1.65*focus+.71*ramp(226,229)
            y = .8-1.21*ramp(157,165)+1.26*focus+.44*ramp(238,242)
            d[1] *= .39
            d[2] = .52+.35*entry+.1*focus
            d[3] = .18*entry-.13*focus+.18*breath
            d[4] = (.19-.15*entry+.29*press)*(1-ramp(227,235))+.47*d[4]*ramp(227,235)
            d[5] = -.19*entry+.07*breath
            d[7] = -.24+.36*ramp(215,230)
            d[8] = .22+.21*press
            d[10] = .19+.23*press
            d[11] *= .69
        elif shot in (535,582):
            lock = ramp(535,540) if shot==535 else ramp(584,592)
            _turn(c,c.G,22,.064*lock,.129*lock,.026*lock)
            x = (-1.11 if shot==535 else -.74)-1.54*lock
            y = .15+.64*lock
            d[1] *= .15
            d[2] = .96
            d[3] = .35-.23*lock
            d[4] *= .57
            d[7] = -.12-.23*lock
            d[8] = .17+.22*lock
            d[10] = .33+.26*lock
        elif shot in (870,1529,1593,1652):
            if shot==1593:
                load = ramp(1593,1605)-.6*ramp(1626,1647)
                _turn(c,c.G,22,.127+.103*load,-.041,.065*load)
                y = .54+.82*ramp(1604,1608)
            if shot==1652:
                _turn(c,c.G,22,-.055*ramp(1652,1664))
            d[4] = min(1., d[4]*.9+.083)
            d[5] = -.23
            d[9] *= .63
            d[11] = min(.77,d[11]+.08)
        elif shot==2411:
            # Scan then tighten the lower eyelid as the optical insert begins.
            breath = beat(2421,7)
            snap = ramp(2469,2474)
            track = ramp(2428,2439)-ramp(2454,2464)
            _turn(c,c.G,22,.055-.037*breath+.04*snap,.061*track-.057*ramp(2473,2484))
            x *= .91
            y = .42*y+.15
            d[1] *= .22
            d[2] = .96
            d[3] = .24+.29*breath-.15*snap+.22*beat(2474,4)
            d[4] = .8+.16*ramp(2436,2453)
            d[5] = -.24
            d[7] *= .61
            d[8] = .32+.12*snap
            d[10] = .46+.22*snap
            d[11] = .5-.16*snap
        elif shot==3026:
            # Heat and pressure: do not let the lower lid close the iris.
            d[1] *= .34
            d[4] *= .89
            d[8] = .31+.15*beat(3093,17)
            y = .21+.5*ramp(3073,3078)
        elif shot==3128:
            # No head offsets during cheek contact: the fingertip is posed in head space.
            check = ramp(3144,3149)
            x -= .91*check
            d[5] = -.17
            d[7] += .13*check
        elif shot==3172:
            # Grit, hold, then inhale. This is the reverse angle after cheek contact.
            breath = ramp(3196,3208)-.69*ramp(3230,3243)
            _turn(c,c.G,22,.164+.071*breath,-.698,-.053)
            x,y = -1.48-.86*breath, .53-.83*ramp(3219,3224)
            d[0] = .053+.16*d[0]
            d[6] = .13
            d[1] *= .13
            d[2] = .85
            d[3] = .28-.21*breath
            d[4] = .74+.11*breath
            d[5] = -.21
            d[7] = -.2
            d[8] = .24
            d[9] = .15
            d[10] = .55
            d[11] = .44
        elif shot==3316:
            # Recover in two beats. The eyes come up, then the neck releases.
            see = ramp(3356,3362)
            lift = ramp(3359,3404)
            breath = beat(3422,11)
            _turn(c,c.G,22,.374-.225*lift-.043*breath,-.075*lift,.041*(1.-lift))
            x = -.37-1.92*see
            y = 1.28+1.06*see-1.93*lift
            d[1] *= .36
            d[2] = .98-.19*lift
            d[3] = .11+.22*see-.3*lift
            d[4] = .88*(1-lift)+.81*d[4]*lift
            d[5] = -.21
            d[8] = .29+.16*lift
            d[10] = .55-.23*lift
            d[11] *= .78
        elif shot==3855:
            glance = ramp(3861,3867)
            _turn(c,c.G,22,.105-.046*ramp(3932,3952),.237+.057*ramp(3866,3885))
            x = -1.62+.98*glance+.88*ramp(3941,3945)
            y = -.65+.77*glance
            d[7] *= .71
            d[0] *= .83
        elif shot==4286:
            load = ramp(4286,4303)
            speak = ramp(4335,4345)
            _turn(c,c.G,22,.052+.072*load-.04*speak,0.,-.014*load)
            x,y = .18-.64*ramp(4314,4318), .38+.41*load
            d[1] = .069*beat(4324,2.5)
            d[2] = .89+.11*load
            d[3] = .11-.06*load+.18*beat(4347,6)
            d[4] = .74+.2*load-.31*speak
            d[5] = -.13
            d[7] = -.16+.21*speak
            d[8] = .31+.19*load-.28*speak
            d[10] = .42+.14*load-.24*speak
            d[11] = .42+.13*load-.34*speak
        elif shot==4520:
            press = ramp(4542,4554)-ramp(4574,4589)
            d[4] = min(1.,.79*d[4]+.23*press)
            d[7] *= .64
            x *= .65
        elif shot==4641:
            # Freeze briefly as he realises the opponent is behind him.
            catch = ramp(4697,4703)
            shock = ramp(4700,4712)
            gasp = beat(4722,5)
            x = -1.98-1.36*catch+.38*shock
            y = -.48+1.86*catch-.57*shock
            d[0] = .021+.57*d[0]+.084*gasp
            d[1] = .0
            d[2] = .56-.42*shock
            d[3] = .38+.48*shock+.13*gasp
            d[4] = .48*(1.-shock)
            d[5] = -.24
            d[7] = -.18+.45*shock
            d[8] = .17*(1.-shock)
            d[10] = .23*(1.-shock)
            d[11] = .17*(1.-shock)
        elif shot==5267:
            # Breath returns and the eyes settle after the blast.
            release = ramp(5308,5356)
            wind = beat(5276,8)
            _turn(c,c.G,22,-.063+.094*release,.038*release,-.163+.044*release)
            x = -.53-1.01*ramp(5319,5324)
            y = -.28-.74*release
            d[0] = .68*d[0]+.049*wind
            d[1] *= .18
            d[2] = .26+.18*release
            d[3] = .27+.13*wind-.16*release
            d[7] = .14-.27*release
            d[8] = .26+.21*release
            d[10] = .06+.17*release
        elif shot==5633:
            y = min(2.46,float(y))
            d[8] *= .72
            d[7] *= .66
        _commit(c,22,x,y)

    if c.S.on and shot in (450,710,1341,3172,3743,4127,4187,4379):
        d = c.drive[0]
        x,y = c.lookS[:2]
        if shot==450:
            see = ramp(450,454)
            _turn(c,c.S,0,-.059,.054,-.139*ramp(448,462))
            x,y = -.24-1.45*see,.31+.38*see
            d[3] = .09
            d[5] = .026
            d[7] = .075
            d[8] = .056
        elif shot==710:
            glance = ramp(719,724)
            _turn(c,c.S,0,-.055,.081,.521+.048*ramp(722,740))
            x,y = -1.88-.86*glance, 2.44+.88*glance
            d[0] = .085+.049*glance
            d[1] = .0
            d[3] = .21+.095*glance
            d[5] = -.065
            d[6] = .26
            d[7] = .06+.1*glance
        elif shot==1341:
            breath = beat(1366,7)+.69*beat(1411,8)
            _turn(c,c.S,0,.032*breath,-.074*(1.-ramp(1357,1390)))
            d[0] *= .68
            d[3] = .075*(1-d[1])
            d[5] = -.11
            d[6] *= .74
            d[7] = .18+.12*breath
            d[8] = .21*(1-d[1])
            x,y = -1.76+1.07*ramp(1380,1384),.44-.86*ramp(1414,1419)
        elif shot==3172:
            smile = ramp(3203,3219)-.36*ramp(3241,3251)
            d[5] = .26+.19*smile
            d[7] = -.09
            d[8] = .12
            d[2] = .0
            x,y = -1.44,-.58
        elif shot==4127:
            # Alarm; two voiced peaks in the memory, then a hard cut to calm.
            alarm = beat(4145,6)+.72*beat(4167,8)
            d[0] = min(1.023,d[0]*.931+.029*alarm)
            d[7] *= .79
            x = .77*x-1.01
            y = 2.13+.53*alarm
        else:
            see = {3743:3767,4187:4231,4379:4421}[shot]
            glance = ramp(see,see+5)
            if shot==4379:
                _turn(c,c.S,0,.023-.025*glance,.081,-.045*ramp(4426,4458))
                x,y = -.71-.63*glance, -.48+.46*glance
                d[5] = -.009
            else:
                x *= .91
                y *= .62
                d[5] = -.042
            d[1] *= .082
            d[2] = .0
            d[3] = .055+.086*beat(see+4,7)
            d[7] *= .32
            d[8] = .103
            d[10] = .031
        _commit(c,0,x,y)
    return c


def surface(shader):
    """Face-local shadows keep the lit rim separate from Genos' pupils and mouth."""
    eyes = 'if(shot==4641.)amber*=1.37;'
    end = '    col=vec4(c,category);'
    assert shader.count(eyes)==1 and shader.count(end)==1
    shader=shader.replace("hotFace=(shot==182.","hotFace=(shot==106.||shot==182.")
    shader=shader.replace("shot==2411.||shot==182.||shot==4286.","shot==2411.||shot==106.||shot==182.||shot==4286.")
    shader=shader.replace(eyes, eyes+"""
                if(shot==582.)amber*=2.48;
                if(shot==535.||shot==4286.||shot==3316.)amber*=1.26;
                if(shot==5267.)amber*=1.29;
""")
    return shader.replace(end, """
    if(character==1){
        if((k==10 || k==11) && (shot==4641.||shot==582.||shot==535.||shot==2411.||shot==4286.||shot==3316.||shot==3172.)){
            vec3 u12=local*1000.;
            float x12=abs(u12.x);
            float face12=smoothstep(37.,76.,-u12.y);
            float arch12=bell((u12.z-.375*(x12-32.)-10.)*.076)*bell((x12-28.)*.035);
            float orbit12=bell((u12.z-.337*(x12-32.)+13.)*.57)*bell((x12-40.)*.079);
            float scowl12=bell((x12-8.-u12.z*.142)*.66)*bell((u12.z-16.)*.11);
            float chin12=bell((u12.z+74.+expressB.x*8.)*.55)*bell(x12*.114);
            c*=1.-face12*(.27*arch12+.297*orbit12+.34*scowl12+.26*chin12);
            if(shot==4641.||shot==582.){
                float rim12=pow(1.-sat(dot(N,dir)),3.);
                float side12=1.-smoothstep(-58.,-29.,u12.x-.27*u12.z);
                float key12=max(rim12,smoothstep(.73,.98,side12)*.51);
                vec3 film12=(shot==4641.?vec3(.204,.173,.171):vec3(.296,.234,.207));
                c=mix(c*film12+vec3(.011,.007,.009),c,key12);
                c+=vec3(1.07,.937,.72)*rim12*(.18+side12);
            }
        }
        if(shot==4641.&&k==42)c*=.48;
        if(shot==4641.&&k>=17&&k<=19)c*=.77;
    }
    if(character==0&&shot==4127.&&k==10){
        // The flashback uses drawn accents on the actual, moving brow ridge.
        float x12=abs(local.x)*1000.;
        float z12=local.z*1000.;
        float fold12=bell((x12-6.7-.156*z12)*.56)*bell((z12-32.)*.094);
        float lid12=bell((z12+16.9-.011*(x12-33.)*(x12-33.))*.53)*bell((x12-32.)*.044);
        float mouth12=bell((x12-21.-.23*(z12+49.))*.486)*bell((z12+55.)*.117);
        float mask12=smoothstep(.051,.078,-local.y);
        c*=1.-mask12*min(.91,.57*fold12+.43*lid12+.48*mouth12);
    }
"""+end)
