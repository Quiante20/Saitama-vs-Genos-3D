"""V15 — closed left gauntlet and forearm decorations, staged in the same moving shot.
All geometry here uses existing hand morphs, wrist and pauldron channels.
"""
import numpy as np
from rig import V, X, Y, Z, norm, tr, ramp, armik, axis, pulse, Rx, Rz, Ry, mix, sin, pi
from hands10 import curl,rotation
def blast_pose(c):
    t=c.f
    M=c.bones
    flow=ramp(1083.,1127.,t)
    load=ramp(1082.,1087.3,t)
    beat=pulse(t-1088.,2.91)+.36*pulse(t-1094.,2.26)
    # Left shoulder to wrist stays on a two-bone solution. Load is taken
    # in the elbow, not by flicking the wrist over against the force.
    yaw=-.038-.071*flow
    pitch=.344-.063*flow
    C=V(sin(yaw)*np.cos(pitch),-np.cos(yaw)*np.cos(pitch),sin(pitch))
    right=norm(np.cross(Z,C))
    B=np.stack((right,np.cross(C,right),C),1)@Rz(-.063+.037*flow)
    c.B=B
    focus=1.483+.302*flow+.012*beat
    c.mm=24.3+.489*flow
    x=-.39+.034*flow
    y=.129-.031*flow
    c.E=M[22,:3,3]+B@V(-x*20.25*focus/c.mm,-y*20.25*focus/c.mm,focus)
    c.focus=focus-.21
    A=M[34,:3,3].copy()
    p=V(.306-.013*flow-.018*beat,-.003+.005*load-.014*beat,.495-.022*beat)
    e,w=armik(A,A+B@p,B@V(-.017,-.724,.081),.316,.283)
    u=norm(e-A);v=norm(w-e)
    elbow=norm(np.cross(u,v))
    M[34]=tr(A,axis(A,e,elbow))
    M[35]=tr(e,axis(e,w,elbow))
    # Closed fist follows the forearm. Thumb wraps across the index
    # and middle finger, behind the silhouette of the broad knuckle rim.
    palm=norm(elbow*.842-.514*np.cross(v,elbow))
    H=rotation(v,palm)
    M[37]=tr(w,H)
    curl(c,37,[.946,.977,.995,.999],.943)
    M[73]=tr(w,H@np.diag([1.08,1.126,1.058]))
    c.G.pose['G_Lfore']=M[35].copy()
    c.G.pose['G_Lopen']=M[37].copy()
    c.G.hands['LWrist']=w
    c.G.hands[1]=w+v*.129
    for i in range(2):
        d=norm(B@V(.136+.29*i,1.,-.156))
        p=A+B@V(-.017+.049*i,.051-.009*i,-.047)
        M[59+i]=tr(p,axis(p,p-d,B[:,0])@np.diag([1.,1.23,.82]))
    # Six uneven swept fins around a common wrist plane, followed by
    # warmer little fillets tucked into the cuff.
    basis=rotation(v,B[:,1])
    for i,angle in enumerate((1.307,1.967,3.913,4.874,5.231,5.978)):
        r=angle+.04*flow+.023*beat
        d=basis@V(np.cos(r),sin(r),0.)
        k=load*.033+.014*beat
        pivot=w-.083*v+d*.057
        tip=norm(d+v*(.18+k-.036*i))
        q=axis(pivot,pivot+tip,v)
        M[61+i]=tr(pivot,q@np.diag([1.08,.769,(1.147,1.881,1.062,1.284,1.149,.929)[i]]))
        shaft=w-.156*v+d*.049
        M[67+i]=tr(shaft,axis(shaft,shaft+v+d*.141,d)@np.diag([.767,.767,.931]))
    # A low, clenched counterweight follows the trunk.
    a=M[25,:3,3].copy()
    back=B@V(-.159-.038*beat,-.155-.023*flow,.063-.021*beat)
    e0,w0=armik(a,a+back,B@V(-.867,-.422,-.412),.316,.283)
    u0=norm(e0-a);v0=norm(w0-e0)
    n0=norm(np.cross(u0,v0))
    M[25]=tr(a,axis(a,e0,n0))
    M[26]=tr(e0,axis(e0,w0,n0))
    M[27]=tr(w0,rotation(v0,-n0+.364*np.cross(v0,n0)))
    c.sail=1.
    c.heat=.964
    return c


def relax(c):
    # Limit roll against the elbow's bend plane with a soft shoulder.
    M=c.bones
    for i,s in ((37,1.),(28,-1.)):
        if M[i,3,3]<.5: continue
        up,fore=[norm(-M[k,:3,2]) for k in (i-3,i-2)]
        N=norm(np.cross(up,fore))*s
        R=M[i,:3,:3];g=-norm(R[:,2]);p=norm(R[:,1])
        r=norm(N-g*(N@g))
        d=np.arctan2(g@np.cross(r,p), r@p)
        h=max(0.,abs(d)-.933)
        if h==0.:continue
        angle=np.sign(d)*(.933+.421*np.tanh(h/.421))-d
        R[:]=R*np.cos(angle)+np.cross(g,R.T).T*sin(angle)+np.outer(g,g@R)*(1.-np.cos(angle))
    return c

def guard(c):
    from hands10 import put
    f=c.f
    q=ramp(4520.,4531.,f)
    r=ramp(4526.,4543.,f)
    s=ramp(4533.,4565.,f)
    h=ramp(4565.,4572.,f)
    w=V(.098-.012*q+.006*s-.017*h,-.238-.029*q+.019*h,1.157+.143*q+.009*s+.006*h)
    k=put(c,34,w,V(.614,.011,-.817),V(-.868,-.429,.149),V(-.456,.761,-.692),1.009)
    curl(c,k,[.164+.049*q,.209+.047*q,.263+.048*q,.341+.038*q],.303)
    w=V(-.083+.086*r-.032*h,-.426-.047*r+.029*h,1.131+.069*q+.017*r+.014*h)
    k=put(c,25,w,V(-.533,-.01,-.79),V(.605,-.689,.521),V(.27,.621,-.753),1.018)
    curl(c,k,[.16+.081*r,.13+.072*r,.179+.072*r,.223+.08*r],.371)
    if c.key==4520:
        c.E+=c.B@V(.0,-.029,.061)
    return c

def apply(c):
    if c.key in (1082,1093):return blast_pose(c)
    if c.key in (4520,4566):return guard(c)
    if c.key==0:return relax(c)
    return c

def effects(src):
    return src.replace('c=mix(c,tone*(ink*.51+vec3(.486,.451,.39))+.481*rim*vec3(1.,.77,.21),.65*pass);','''float rimHot=pow(rim,1.39);
            float hotzone=bell(length(m*vec2(.806,1.21))/.16);
            vec3 shade=ink*vec3(.689,.281,.167)+vec3(.039,.013,.012);
            vec3 glint=ink*vec3(1.329,1.037,.783)+vec3(.472,.211,.028)*smoothstep(.531,.786,lit);
            vec3 steel=mix(shade,glint,smoothstep(.304,.824,lit));
            steel+=vec3(1.27,.652,.163)*(.233*rimHot+.18*hotzone);
            steel+=vec3(.128,.049,.019)*bell((m.y-.014)/.052)*bell(m.x/.569);
            c=mix(c,steel,.712*pass);
            float flow=smoothstep(-.06,.044,m.x+.017*sin(42.*m.y+.442*t));
            c+=vec3(.892,.641,.324)*hotzone*pass*(.238+flow*.849);
            float star=bell((m.y-.011)/.017)*bell(m.x/.226);
            c+=vec3(.862,.522,.249)*star*pass;
            float wave=bell((length(m*vec2(.733,.34))-.207-.101*fract((t-1084.)*.17))/.009);
            float facial=1.-smoothstep(.078,.152,length(p-loc7(22,vec3(.0,-.065,.0))));
            float streak=window(t,1084.,1088.,1094.,1103.);
            c+=vec3(1.12,.861,.453)*wave*pass*streak*(1.-.869*facial);
            c=mix(c,steel,.237*facial*pass);''')
