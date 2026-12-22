"""Acting cues. Frame numbers refer to the source, starting at zero."""
from performance import *
vowels=np.load(cache/'envelope.npy')
def act(c):
    f=c.f;i=c.key
    s,g=c.S,c.G
    frame=min(5975,max(0,int(f)));dt=sat(f-frame)
    ro,seal,wide,sa,ga=map(float,mix(vowels[frame],vowels[min(5975,frame+1)],dt))
    slook=list(c.lookS);glook=list(c.lookG)
    def shape(b,actor,L,amp):
        blink=actor.blink;gasp=actor.pupil
        tension=actor.anger
        tooth=L[2];grin=L[3]
        asym=.069*sin(.129*f)+.114*sin(.067*f)
        squeeze=.127+.187*tension
        gape=actor.talk
        shut=0.
        if b:
            if i in (106,182):
                asym=.295*window(f,134,197,218,254);squeeze=.357
                tension=.46+.389*ramp(132,238,f)
                tooth=.37*(1.-ramp(230,239,f))
            if i in (535,549,570,582,604,633):
                tension=.793+.187*pulse(f-594.,14.);asym=-.32+.26*ramp(553,602,f)
                squeeze=.532-.318*window(f,569,581,591,614)
                tooth=.68+.181*pulse(f-587.,11.)
            if i in (815,840,870,886):
                tooth=.631+.286*pulse(f-874.,9.);squeeze=.376
            if i in (1529,1593,1652,1677):
                tension=.893+.086*ramp(1585.,1649.,f)
                squeeze=.468-.41*ramp(1631.,1654.,f)
                tooth=.857+.109*sin(f*.17)-.44*ramp(1646.,1655.,f)
                gape=max(gape,.074+.063*pulse(f-1623.,13.)+.427*window(f,1648,1656,1665,1679))
            if i in (2312,2351,2411):
                tension=.886-.357*ramp(2477.,2505.,f);squeeze=.16+accents(f,[(2330,7,.445),(2437,9,.26),(2484,4,.416)])
                asym=.31-.59*ramp(2441.,2469.,f)
                gaze=ramp(2470.,2474.,f)
                L[0]+=2.11*gaze-2.811*ramp(2482.,2486.,f)
                gape=.119+.179*window(f,2407,2421,2433,2444)+.213*ramp(2488,2515,f)
                tooth=.735-.65*ramp(2467.,2504.,f)
            if i in (2519,2544,2574,4581,4843,5633):
                squeeze=.018;blink=.0
                if i==2519:
                    L[0]=1.757-3.217*ramp(2520.,2526.,f)+1.467*ramp(2534.,2537.,f)
                    L[1]=-1.281+1.471*ramp(2520.,2528.,f)
                if i==4581:
                    gasp=.21+.781*ramp(4583,4596,f)
                    L[0]=-2.26+3.811*ramp(4589.,4593.,f)
                if i==4843:
                    L[0]=-1.828-1.886*ramp(4845,4853,f)
                    gasp=.756+.233*ramp(4845,4859,f)
                if i==5633:
                    L[0]=-3.672+1.344*ramp(5681.,5687.,f)+.41*ramp(5734.,5742.,f)
                    L[1]=.341-1.391*ramp(5711.,5740.,f)
                    tension=.356+.399*ramp(5687.,5756.,f)
                    squeeze=.071+.192*ramp(5706.,5744.,f)
            if i in (2862,2889,2965,3026):
                tooth=.831-.213*ramp(2931.,2949.,f)+.202*ramp(2966.,3003.,f)
                gape=max(.068,gape,.427*window(f,2940,2948,2955,2967))
                squeeze=.411-.227*window(f,2936,2943,2960,2964)
                asym=-.167-.213*pulse(f-3037.,18.)
            if i in (3128,3172,3256,3316):
                gasp=max(gasp,.84*window(f,3148,3155,3211,3231))
                tooth=.723*(1.-ramp(3149,3164,f))+.681*ramp(3223,3348,f)
                if f<3414:gape=.051+.322*window(f,3151,3165,3204,3241)
                asym=.418-.679*ramp(3190.,3226.,f)
                squeeze=.339*(1.-gasp)
            if i in (3461,3855,4286,4520,4566):
                asym=-.296+.466*pulse(f-3964.,17.)+.468*pulse(f-4349.,18.)
                squeeze=.152+.391*tension-.264*gape
                tooth=(.487 if i==3855 else .743)-.386*amp+.146*pulse(f-4362.,7.)
                if i==3855:
                    tension=.376+.347*ramp(3912,3974,f)
                    L[1]-=1.42*window(f,3901,3907,3919,3925)
                if i==4286:
                    tension=.756+.221*window(f,4308,4333,4379,4380)
                    L[0]+=.794*pulse(f-4330,11.)
            if i==4641:
                q=ramp(4699.,4719.,f)
                squeeze=.346-.335*q;gasp=.11+.87*q
                tooth=.779*(1.-q)+.13*q
                tension=.622-.49*q
                asym=-.27+.712*q
                gape=.089+.333*q+.113*pulse(f-4719.,3.43)
                L[0]=-.543-3.326*ramp(4700.,4704.,f)
                L[1]=-.983+1.868*ramp(4699.,4705.,f)
            if i in (4895,5093,5267,5400):
                asym=.173*window(f,4902,4918,4967,5302)-.226*window(f,5308,5322,5363,5394)
                squeeze=.056+.238*pulse(f-4936.,5.1)
                gasp=.879-.541*ramp(5105.,5168.,f)-.212*ramp(5322.,5374.,f)
                gape=.092+.214*ramp(4911,4934,f)-.168*ramp(5284,5347,f)
                if i==5267:
                    L[0]=-.166-2.041*ramp(5328.,5333.,f)
                    L[1]=.76-.89*ramp(5329.,5334.,f)
                    tooth=.018
        else:
            if i in (263,450,477,710,999,1341,1787,1902,2089):
                asym=accents(f,[(271,22,.38),(461,12,.69),(735,16,.56),(1016,25,.48),(1362,25,.81),(1802,14,.47),(2098,6,.43)])
                squeeze=.059+.183*pulse(f-1418,8.)+.317*pulse(f-1840.,9.)
                if i==710:gasp=.583+.251*ramp(713.,740.,f);gape=.21*ramp(725.,744.,f)
                if i==1341:
                    L[0]-=1.872*window(f,1348,1353,1399,1406)
                    L[1]+=.82*window(f,1349,1358,1397,1404)
                    grin=-.651*window(f,1353,1365,1440,1449)
                if i in (1787,1902):L[0]=2.373-4.493*ramp(1807,1813,f)
            if i in (2713,2816,3172,3256):
                gape=max(gape,.22*pulse(f-2829.,15.))
                asym=-.29+1.01*pulse(f-3231,18.)
                grin=.841*window(f,3168,3213,3250,3264)
                squeeze=.139+.12*grin
            if i==4127:
                gape=1.96+.071*sin(f*.441)
                gasp=1.;squeeze=0.;blink=0.;asym=.478
                L[0]+=.571*sin(f*.8)
            if i in (3743,4187,4379):
                asym=-.494+.398*ramp(4408.,4429.,f);gape=.094+.164*ramp(4414.,4425.,f)
                squeeze=.18+.139*pulse(f-4212.,16.)
                grin=-.247
                if i==4379:
                    L[1]=-.38-1.863*ramp(4392.,4403.,f);L[0]+=.713*ramp(4397.,4402.,f)
            if i in (4641,4775,4895):
                blink=0.;asym=.178;squeeze=.321;grin=-.45
            if i==5093:
                grin=.576*window(f,5137,5148,5178,5196)
                asym=.763*window(f,5133,5147,5172,5194);squeeze=.204
                L[0]=1.347-2.427*ramp(5176.,5180.,f);L[1]=.631
        talk=sat((amp-.033)*3.87)
        shapeO=ro*talk
        shut=sat(.74*seal+.23*(1.-amp))*sat(.633+talk)
        if amp>.001:gape=max(.037,gape*(.974-.298*seal))
        inhale=.041*sin(f*.23)*window(f,4259.,4283.,4317.,4335.) if b else .0
        gape=max(.0,gape+inhale)
        grin=min(1.,max(-.879,grin+.257*wide*talk))
        # Closing lids dominate other eye expressions, even under extreme surprise.
        blink=sat(blink*1.094)
        squeeze=sat(squeeze)*(1.-blink)
        tension=sat(tension)*(1.-blink*.711);gasp=sat(gasp)*(1.-blink)
        actor.blink=blink;actor.anger=tension;actor.talk=gape;actor.pupil=gasp
        L[2]=sat(tooth);L[3]=grin
        c.drive[b*22,:10]=gape,blink,tension,gasp,L[2],grin,shapeO,asym,squeeze,shut
    c.drive=np.zeros((len(bones),12),'f')
    shape(0,s,slook,sa);shape(1,g,glook,ga)
    c.lookS=tuple(slook);c.lookG=tuple(glook)
def contract(c):
    f=c.f
    for b,h in enumerate((c.S,c.G)):
        if not h.on:continue
        i=b*22;O=c.drive
        force=max(c.air*.65,accents(f,[(410,16,.984),(497,15,.9),(842,16,.86),(1131,32,.76),(1653,13,.886),(1860,14,.88),(2057,8,.98),(2944,28,.976),(4618,11,.93),(4902,18,1.)]))
        if 2178<=f<2312:force=.577+.421*abs(sin((f-2178)*pi*6.31/134.))
        if 4895<=f<4950 and not b:force=.601+.39*pulse(f-4901.,4.)-.326*ramp(4922,4949,f)
        breathe=.5+.39*sin(f*(.105 if b else .081)+.71*b)+.081*sin(.137*f)
        brace=sat(.148+.311*abs(h.twist)+.39*abs(h.lean)+.679*force)
        O[i+1,0]=breathe;O[i+1,1]=brace
        O[i+1,6]=min(1.,max(-1.,1.399*h.bank+.42*h.twist))
        O[i+1,7]=sat(.19+.467*h.anger+.294*force+.17*h.talk)
        for did,sg in enumerate((-1.,1.)):
            j=i+3+9*did;rs=c.bones
            a=rs[j,:3,2];v=rs[j+1,:3,2]
            bend=sat(.613*(1.-float(a@v)))
            reach=sat(float(h.axes[:,1]@a))
            lift=sat(1.-float(h.axes[:,2]@a))
            cross=sat(float(h.axes[:,0]@a)*sg)
            O[i+1,2+did*2]=sat(.198+.476*reach+.322*cross+.361*force+.233*lift)
            O[i+1,3+did*2]=sat(.103+.266*lift+.332*brace+.28*(1.-reach))
            if not b:
                O[j,:4]=bend*(.62+.38*brace),(.27+.73*force)*(1.-bend),(.174+.552*lift+.364*force),bend
                O[j+1,:2]=.172+.517*bend+.263*brace,(.46+.54*brace)*float(rs[j+2,3,3])
            knee=sat(.654*(1.-float(rs[j+6,:3,2]@rs[j+7,:3,2])))
            planted=1.-ramp(.114,.271,rs[j+8,2,3])
            O[j+6,:3]=sat(.414*force+.412*knee+.217*planted),knee*(.58+.417*brace),knee
            O[j+7,:2]=.213+.513*planted+.231*force,knee
    return c
