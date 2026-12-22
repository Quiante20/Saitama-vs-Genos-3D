"""The planted foot carries the weight as the facing boot skims sideways in the opening."""
from rig import V, X, ramp, pulse, armik, tr, axis, Rz, Rx, bones, ground
from eighth import lens
import ankle12

def apply(c):
    if c.key!=72:return c
    f=c.f
    c.dust.clear()
    # Stable heel, quick split step and a slower roll over the loaded leg.
    release=ramp(75.6,79.3,f)
    move=.84*release+.16*ramp(78.,87.,f)
    absorb=pulse(f-80.1,1.7)-.251*pulse(f-83.4,1.71)
    settle=ramp(82.,101.,f)
    step=.83*ramp(75.8,78.54,f)+.17*ramp(78.21,87.3,f)
    hip=V(.209-.168*move,-.018,.905-.152*move-.017*absorb+.009*settle)
    b=c.bones
    delta=hip-b[24,:3,3]
    b[22:,:3,3]+=b[22:,3,3:4]*delta
    c.G.p=hip
    c.G.anchor+=delta
    c.G.head+=delta
    for j in (31,40):
        if j==31:
            u=pulse(f-77.6,.92)
            x=-.029-.539*step
            y=-.102-.049*move
            yaw=.239+.139*move
            ankle=V(x,y,ground(x,y)+.104+.033*u)
            foot=Rz(yaw)@Rx(.083*u)
            pole=V(-.131-.29*move,-1.,.025)
        else:
            x=.464;y=.127
            ankle=V(x,y,ground(x,y)+.104)
            foot=Rz(.926)
            pole=V(.274+.232*move,-1.,.041)
        h=b[j,:3,3].astype(float)
        knee,sole=armik(h,ankle,pole,.438,.431)
        b[j]=tr(h,axis(h,knee,X))
        b[j+1]=tr(knee,axis(knee,sole,X))
        b[j+2]=tr(sole,foot)
    ankle12.bend(c)
    for j in range(22,len(b)):
        if b[j,3,3]>.5:c.G.pose[bones[j]]=b[j]
    lens(c,V(-.001-.066*move,0.,.222-.003*settle-.014*absorb),
        [-.084,-1.,.344],1.566-.057*settle,56.,-.013-.007*absorb)
    return c

def effects(shader):
    return shader.replace('if(shot==72.&&man){','if(false&&shot==72.&&man){').replace('if(shot==72.&&!man){','if(false&&shot==72.&&!man){')
