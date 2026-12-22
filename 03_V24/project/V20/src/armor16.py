"""Articulated shells for the two shoulder and arm rigs. Model space in millimetres."""
import json,math
from pathlib import Path
from functools import lru_cache
import numpy as np
from world import cache,normals,grid,norm
from assets import bones
from rig import X,Y,Z,V,Rx,Ry,Rz
from scipy.spatial.transform import Rotation

pi=np.pi
sn,cs=np.sin,np.cos
I=np.eye(3)
deep,iron,edge,glass,hub,seam,heat,gold,hinge,blade=range(90,100)
def mix(a,b,t):return a+(b-a)*t
def axial(d):return Rotation.from_rotvec(np.array(d)).as_matrix()
def shaped(t,e):return np.sign(t)*np.power(np.abs(t),e)
def smooth(t):return t*t*(3.-2.*t)
class Layer:
    def __init__(self,k):
        self.k=k; self.j=bones.index(k)
        self.parts=[];self.total=0;self.commands=[]
    def add(self,points,mat,disp=None,code=0.,tint=(0,0,0),loop=False,faces=None):
        if faces is None:faces=grid(*points.shape[:2],loop=loop)
        P=points.reshape(-1,3);N=normals(P,faces)
        a=np.zeros((len(P),12),np.float32)
        a[:,:3]=P*.001;a[:,3:6]=N;a[:,6]=mat;a[:,7]=code;a[:,8:11]=tint;a[:,11]=self.j
        fields={}
        if disp is not None:
            for channel,W in disp.items():
                if channel not in self.commands:self.commands.append(channel)
                B=W.reshape(-1,3);n=normals(B,faces)
                fields[channel]=np.hstack(((B-P)*.001,n-N))
        self.parts.append((a,faces+self.total,fields))
        self.total+=len(P)
    def emit(self):
        a=np.vstack([v for v,t,f in self.parts]);b=np.vstack([t for v,t,f in self.parts]).astype('i')
        d=np.zeros((self.total,12,6),'f2');i=0
        for v,t,fields in self.parts:
            for n,disp in fields.items():d[i:i+len(v),self.commands.index(n)]=disp
            i+=len(v)
        assert np.isfinite(a).all() and np.isfinite(d).all() and len(self.commands)<=12
        return a,b,d,self.commands
    def lathe(self,center,profile,mat,rot=I,n=44,e=1.,code=0.,delta=None):
        a=2*pi*np.arange(n)/n
        x,y=shaped(cs(a),e),shaped(sn(a),e)
        p=np.array([np.stack([r[1]*x,(r[2] if len(r)>2 else r[1])*y,np.full(n,r[0])],-1) for r in profile])@rot.T+center
        self.add(p,mat,None if delta is None else {delta[0]:p+delta[1]},loop=True,code=code)
    def axle(self,c,R,r,h,mat,n=32):
        self.lathe(c,[(-h/2,.1),(-h/2,r*.91),(-h*.3,r),(h*.3,r),(h*.5,.94*r),(h*.5,.1)],mat,R,n)
def shoulder(s):
    g=Layer('G_'+('L' if s>0 else 'R')+'pauldron')
    # Two nesting overhangs protect the upper shell. They translate independently
    # as the front drum comes forward and light becomes visible in the fork.
    g.lathe([0,0,0],[(-74,4),(-67,40),(-49,72),(-18,84),(14,85),(44,75),(67,49),(76,23),(76,.5)],deep,n=44)
    for j in [1,0]:
        a=np.linspace(-1.39,3.84,66)[None,:]
        t=np.array([0.,.032,.091,.18,.28,.377,.471,.572,.665,.758,.853,.912,.955,.977,.987,.998,1.])[:,None]
        cut=.821+.175*j+.163*cs(a)+.874*sn(a)**2+.149*sn(a)
        v=t*cut
        r0=(104.-j*9)*sn(v)+10.*t**6-3.*t
        trim=np.array([0.,0,0,0,.07,.06,.0,0.,0.,.02,.0,.2,.0,.9,1.1,-.2,-4.2])[:,None]
        r=r0+trim+2.7*(t**3)
        x=s*(r*sn(a)+8.6+.2*t+4.2*sn(v)**2)
        y=-r*cs(a)*(.903+.024*sn(a))
        z=93.*cs(v)-j*16.+1.3-3.*t**3
        Q=np.stack([x,y,z],-1)
        d=np.stack([s*(1.6+6.5*t+0.*a),.021*y,3.8+5.1*t+a*0.],-1)
        g.add(Q,iron if j==0 else glass,{'Mantle rise':Q+d},code=1.)
        lip=Q[-3:-1]*V(1.002,1.002,1.)
        g.add(lip,edge,{'Mantle rise':lip+d[-3:-1]},code=1.)
        # A satin ridge just inboard from the bevel.
        if j==0:
            P=mix(Q[-6:-4],Q[-5:-3],.57)
            P[1]=mix(P[0],P[1],.297)
            P*=V(1.007,1.007,1.007)
            g.add(P,hinge,{'Mantle rise':P+d[-5:-3]},code=1.)
    # Three vanes of black armour under the floating cap. Long warm openings are
    # revealed from beneath, with a sharper flare near the front joint.
    for j in range(3):
        t=np.linspace(.0,1.,12)[:,None]
        v=np.array([0.,.039,.134,.298,.536,.728,.952,1.])[None,:]
        a=(.323+j*.365+.357*v+.308*t)*s
        h=47.-t*(71.+10.*j)
        r=(83.+4.*sn(t*pi))*(1.-.24*(h/80.)**2)-np.array([3,0,0,0,0,0,0,4])[None,:]
        Q=np.stack([r*sn(a),-r*cs(a),h+0*a],-1)
        g.add(Q,glass if j!=2 else iron,{'Cheek separation':Q+np.stack([s*(3.+j*3.+v*0.+t*3),-3*cs(a),4.+3.*t+v*0.],-1)},code=1.)
    # Thin retracting ribs and an amber wedge behind the shoulder wing.
    for side in [1,-1]:
        v=np.linspace(-1.,1.,19)[None,:];u=np.linspace(.0,1.,15)[:,None]
        az=s*(1.476+.633*v)
        lat=.784+u*.863
        r=92.5+8.5*sn(pi*u)
        x=s*13.+r*sn(lat)*sn(az);y=-.92*r*sn(lat)*cs(az);z=89.*cs(lat)+0.*v
        P=np.stack([x,y,z],-1)
        if side==1:g.add(P,heat,{'Mantle rise':P+V(8*s,0,3.)},code=5.)
        else:
            u=np.linspace(0.,1.,18)[:,None]
            phi=(1.39+.75*v)*s
            lat=1.258+u*.705+.107*v
            r=100.+4.*sn(pi*u)
            p=np.stack((s*9.8+r*sn(lat)*sn(phi),-.89*r*sn(lat)*cs(phi),81.*cs(lat)-1.7),-1)
            g.add(p,glass,{'Cheek separation':p+V(7*s,.1,-13.)},code=1.)
    C=V(-s*2.,-67,-12)
    R=Rz(-s*.058)@Rx(pi/2+.06)
    dz=R[:,2]
    # Split a broad notch in the flank, exposing the inner panel between
    # the sprung shroud and the fixed undercut, just aft of the front drum.
    u=np.linspace(.0,1.,12)[:,None]
    v=np.linspace(-1,1,22)[None,:]
    phi=(1.513+.642*v)*s
    lat=1.366+.158*(1.-u)+.32*(u-.5)*(1.-v*v)
    rad=94.+1.*u+0.*v
    flap=np.stack([s*12.+sn(phi)*rad,-cs(phi)*rad*.91,89.*cs(lat)-2.],-1)
    g.add(flap,heat,{'Cheek separation':flap+V(6.4*s,0.,.4)},code=5.)
    # In the three-quarter and reverse views, a nested annulus sits in
    # the rear shell. Six separate scallops slide apart during the ignition.
    back=Rx(-1.636)
    backAt=V(0.,69.,12.)
    for rr,h,thickness,mat in [(53.,0,28,deep),(46.,12,13,iron),(42.,17,8,heat),(37.,20,7,glass),(29.,23,7,edge),(25.,26,7,heat),(19.,29,5,heat)]:
        rr*=1.23
        g.lathe(backAt,[(h-thickness*.5,rr*.79),(h-thickness*.3,rr),(h+thickness*.35,.98*rr),(h+thickness*.5,.92*rr),(h+thickness*.5,.1)],mat,back,40,code=6.5 if rr<=25 else 6.,delta=('Back iris',.18*h*back[:,2]))
    for j in range(6):
        u=np.linspace(.0,1.,7)[:,None]
        v=np.array([.0,.019,.07,.41,.91,.98,1.])[None,:]
        phi=(j+v*.91+.084*u)*pi/3.
        r=32.+16.*u
        p=np.stack([r*cs(phi),r*sn(phi),29.-5.*u-2.*np.abs(2*v-1.)**9],-1)@back.T+backAt
        g.add(p,iron,{'Back iris':p+back@V(6.*cs(j*pi/3.+.48),6.*sn(j*pi/3.+.48),4.)},code=1.)
    # Single broad luminous collar, a flush black turbine face, no gold trim.
    g.lathe(C,[(-13,43),(0,63),(10,64),(17,60),(20,52)],deep,R,64)
    g.lathe(C,[(15,50),(17,59),(22,59),(25,56),(26,54),(24,47)],heat,R,72,code=.0)
    g.lathe(C,[(19,48),(25,51.5),(27,50.7),(29,48.6),(30,32),(31,.05)],hub,R,64,delta=('Hub seat',3.*dz))
    for i in range(7):
        a=2.*pi*i/7.+s*.157
        q=np.linspace(0,1,7)[:,None]
        v=np.array([0.,.04,.966,1.])[None,:]
        u=a+s*(.884*v+.155*q)
        r=1.+46*q
        P=np.stack([r*cs(u),r*sn(u),31.22-q+.44*sn(pi*v)],-1)@R.T+C
        g.add(P,hub,{'Hub seat':P+3.*dz},code=float(i+1))
    # Hub facets are proud of the plate by less than one millimetre.
    g.lathe(C,[(31.46,3.8),(32.13,4.2),(32.69,.1)],deep,R,16,delta=('Hub seat',3.*dz))
    return g.emit()
def arm(s,fore):
    g=Layer('G_'+('L' if s>0 else 'R')+('fore' if fore else 'upper'))
    if fore:
        z=np.array([0,14,23,37,57,83,114,144,181,214,242,256,268,279])
        radius=np.array([44,47,49,54,60,61,59,56,50,44,39,37,35,33])
    else:
        z=np.array([0,17,42,59,73,94,110,126,151,172,198,225,252,272,288,307,316])
        radius=np.array([53,64,71,73,74,72,69,66,65,65,64,61,56,49,45,43,40])
    def r(z0):return np.interp(z0,z,radius)
    # Joint core at both ends. The outer plates taper into recessed collars.
    g.lathe(V(0,0,0),[(-j,.926*k,.917*k) for j,k in zip(z,radius)],deep,n=40)
    g.lathe(V(0,0,0),[(-j,.975*k,.977*k) for j,k in zip(z,radius)],seam,n=52,code=2. if fore else 1.)
    # Asymmetric mouldings. The split takes a curving Y into a single seam.
    for side in range(4):
        v=np.array([0.,.012,.034,.172,.307,.48,.631,.819,.966,.987,1.])[None,:]
        u=np.array([0.,.011,.028,.102,.19,.29,.396,.503,.599,.712,.80,.89,.95,.978,.991,1.])[:,None]
        bevel=np.array([-5,-1,0,.3,.4,.5,.43,.2,0,-1,-5])[None,:]
        ends=np.array([-6,-1,0,0,.25,.25,.25,.24,.24,.2,.2,.15,0,0,-1,-5])[:,None]
        if not fore:
            start=[94,68,79,64][side]+[6,21,20,18][side]*np.cos((v-.1)*pi)
            stop=[282,269,274,284][side]+12*sn(v*pi)
        else:
            start=[10,22,18,28][side]+13.*cs(pi*v)
            stop=[264,243,248,260][side]+16*sn(v*pi)
        l=mix(start,stop,u)
        t=l/(280 if fore else 316)
        if not fore:
            center=.314+.141*cs(t*5.1)-.017*sn(t*15.)
            width=.026+.312*np.exp(-((l-82.)/39.)**2)+.058*np.exp(-((l-146.)/61.)**2)
            angle=[center-2.11,center,center+1.26,center+2.9,center+(2*pi-2.11)]
        else:
            center=.474+.262*sn(4.1*t)-.119*t
            width=.026+.041*sn(t*pi)**2+.081*np.exp(-((l-226)/18.)**2)
            angle=[center-2.02,center,center+1.4,center+3.03,center+(2*pi-2.02)]
        delta=mix(width if side==1 else .023,-width if side==0 else -.023,v)
        a=s*(mix(angle[side],angle[side+1],v)+delta*.168)
        extra=1.+2.3*sn(pi*v)+(.79 if side==0 else .0)+.53*cs(2.1*pi*t)
        if side==0:extra+=2.2*sn(pi*t)
        def point(angle,radius):return np.stack([sn(angle)*radius,-cs(angle)*radius,-l],-1)
        rom=r(l)+extra+bevel+ends
        p=point(a,rom)
        da=s*(delta*.943+.012*(side-.8))
        # Leading surfaces briefly pull clear of the underlying light channel.
        c='Wrist louvres' if fore else 'Deltoid split'
        d='Cuff extension' if fore else 'Outer slide'
        q=point(a+da,rom+2.1*sn(pi*u))
        b=point(a,rom+1.2*sn(pi*v))
        b[:,:,2]+=((1.-u)**2*(8. if side==1 else -5.) if not fore else -4.6*u)
        g.add(p,iron if side in (0,2) else glass,{c:q,d:b},code=3. if fore else 2.)
    if not fore:
        # The shoulder light is physically linked to the upper-arm slot.
        u=np.linspace(.0,1.,21)[:,None]
        v=np.linspace(-1.,1.,15)[None,:]
        l=42+u*98
        a=s*(.408+.063*cs(pi*u)+v*(.058+.344*(1.-u)**2))
        rad=r(l)+(.311+4.*sn(pi*u))*np.maximum(.0,1.-v*v)-6.*u
        p=np.stack([sn(a)*rad,-cs(a)*rad,-l+0*v],-1)
        g.add(p,heat,{'Deltoid split':p+np.stack((2.*sn(a),-3.4*cs(a),-2.+0.*a),-1)},code=1.)
        g.lathe([0,0,-316],[(-41,.1),(-36,26),(-22,43),(0,50),(21,46),(39,26),(45,.2)],deep,n=32)
        for sign in (-1,1):
            R=Ry(pi/2.*sign)
            for i,(rad,depth,m) in enumerate(((35,8,iron),(27,6,hinge),(24,6,hub),(7,4,deep))):
                g.axle(V((39+3.7*i)*sign,0,-316),R,rad,depth,m)
    else:
        for j,(b0,b1,m) in enumerate([(232,258,deep),(241,248,hinge),(249,275,glass),(267,271,edge),(272,283,deep),(279,295,iron)]):
            r0=r(b0)+1.5
            g.lathe([0,0,0],[(-b0,r0-5),(-b0-1,r0),(-b1+1,r0-2),(-b1,r0-4)],m,n=36)
        # Raised shield on the dorsal edge with a flush slit below it.
        for sign in (-1,1):
            u=np.linspace(0.,1.,14)[:,None];v=np.array([-1,-.983,-.87,-.37,.3,.87,.971,1])[None,:]
            a=sign*(1.77+.36*cs(u*3.14)+.483*sn(.117+3.*u)**.7*v)
            l=29+u*172+np.abs(v)*11
            q=(r(l)+4.3+5.4*sn(pi*u)-6.*np.abs(v)**10)
            p=np.stack((sn(a)*q,-cs(a)*q,-l),-1)
            g.add(p,glass,{'Cuff extension':p+V(1.3*sign,.0,-7.4)},code=3.)
    # The reverse seam is interrupted at the elbow and returns in an arc.
    if not fore:
        for direction in (-1,1):
            t=np.linspace(.0,1.,29)[:,None]
            m=np.array([-1.,-.76,-.32,0.,.32,.76,1.])[None,:]
            l=44.+t*230.
            angle=pi+direction*(.064+.728*sn(pi*(t*.809+.052))+.052*cs(8.*t)+(.065+.087*sn(5.6*t)**2)*m)
            rad=r(l)+6.23-2.*np.abs(m)**4
            p=np.stack([sn(angle)*rad,-cs(angle)*rad,-l+0.*m],-1)
            g.add(p,heat,{'Outer slide':p+V(.0,1.21,.0)},code=6.1)
    return g.emit()
def glove(s,closed):
    from hands10 import joints
    g=Layer('G_'+('L' if s>0 else 'R')+('hand' if closed else 'open'))
    # A low tapered palm, a dorsal shield and a recessed inner pad.
    g.lathe([0,0,0],[(21,18,15),(11,32,26),(-7,34,30),(-34,40,30),(-73,50,25),(-97,49,19),(-104,44,14),(-104,.1,.1)],deep,n=32,e=.66)
    g.lathe([0,-5,0],[(-10,26,22),(-19,34,25),(-51,45,25),(-69,49,24),(-78,48,22),(-82,46,21)],iron,n=32,e=.39)
    g.lathe([0,-5,0],[(-76,47,19),(-79,47,22),(-82,49,21),(-91,46,21),(-98,44,19)],heat,n=32,e=.5,code=4)
    g.lathe([0,-5,0],[(-82,48,20),(-84,50,22),(-96,50,19),(-102,47,18),(-103,32,11)],glass,n=32,e=.39)
    g.lathe([0,24,-56],[(-9,21),(-3,26),(0,27),(3,25),(5,19),(5,.1)],deep,Rx(-pi/2),24)
    # Dorsal bridge over the wrist, with a tapered U-shaped track.
    for coat in [0,1,2]:
        u=np.linspace(-1.0,1.0,41)[:,None];v=np.array([0,.26,.71,1.])[None,:]
        a=u*2.32
        r=(1.-.089*coat)+.085*v
        x=cs(a)*r*16.6*s
        y=-31.7-coat*.71-.28*sn(pi*v)-.87*sn(u)
        z=-41.+sn(a)*r*27.
        g.add(np.stack([x,y,z],-1),[glass,heat,deep][coat],code=5.2)
    u=np.linspace(0.,1.,13)[:,None];v=np.array([-1.,-.92,-.8,-.54,.42,.84,.931,1.])[None,:]
    x=v*(46.3+2.48*sn(pi*u))
    z=-56.-23.*u-4.5*abs(v)**2
    y=-32.-2.57*sn(pi*u)+6.*np.abs(v)**6
    g.add(np.stack([x,y,z],-1),glass,code=4.3)
    # Offset chevron across the palm. The warm line continues into each finger.
    for j in range(4):
        x=np.linspace(-1,1,4)[None,:]
        t=np.linspace(0,1,12)[:,None]
        xx=(j-1.5)*25*s
        p=np.stack([xx*(.66+.34*t)+x*1.74,28.-t*(6.+6*abs(xx)/38)+x*0.,-65.7-34.9*t+0.*x],-1)
        g.add(p,seam,code=4.)
    # Shape samples have a common vertex order. Each rigid segment retains
    # its bevel and joint breaks in the extended, hooked and closed shapes.
    names=['Index','Middle','Ring','Little','Thumb']
    splays=[]
    for j in range(5):
        fingerStart=g.total
        def finger(frame):
            q=joints(frame,j,s)
            parts=[]
            for k in range(3):
                a,b=q[k],q[k+1];z=norm(b-a)
                x=X if j<4 else norm(V(.15,.94,-.32))
                y=norm(np.cross(z,x));x=norm(np.cross(y,z))
                r=[11.7,12.1,11.5,10.5,14.3][j]*[1.,.962,.884][k]
                L=np.linalg.norm(b-a)
                phi=np.arange(12)*2*pi/12+pi/12
                def seg(path,m,e=.4):
                    U=shaped(cs(phi),e)[:,None]*x+shaped(sn(phi),e)[:,None]*y
                    pts=np.array([a+z*d+r*R*U for d,R in path])
                    parts.append((pts,m))
                seg([(-r*.889,.06),(-r*.51,.74),(0.,.89),(.51*r,.73),(.78*r,.19)],deep,.90)
                seg([(-1.,.84),(1.1,.99),(4.94,.974),(5.6,.86)],heat if k==0 else seam,.53)
                end=L-(1.4 if k!=2 else -4.3)
                seg([(4.4,.82),(5.29,1.),(end-3,1.),(end-1,.946),(end,.83),(end,.02)],iron if k!=1 else glass)
                if k<2:seg([(end-3.5,1.009),(end-2.72,1.009)],hinge)
            return parts
        poses=[finger(30)] if closed else [finger(t) for t in (0,14,30)]
        for n,(p,m) in enumerate(poses[0]):
            codes=[names[j]+t for t in ((' Hook',' Clench') if j!=4 else (' wrap',' prep'))]
            delta=None if closed else {codes[0]:poses[1+(j==4)][n][0],codes[1]:poses[2-(j==4)][n][0]}
            g.add(p,m,delta,code=4.3+.05*j,loop=True)
        splays.append((fingerStart,g.total,joints(0,j,s)*.001))
    a,b,d,n=g.emit()
    if not closed:
        for j,(u,v,P) in enumerate(splays):
            R=Ry(s*[.11,.04,-.034,-.458,.214][j])
            d[u:v,10,:3]=(a[u:v,:3]-P[0])@(R-I).T
            d[u:v,10,3:]=a[u:v,3:6]@(R-I).T
        n.append('Finger spread')
    return a,b,d,n
import os
folder=cache/os.getenv('CLOTH_FIX','')
@lru_cache(1)
def cast():
    fields=json.loads((folder/'fields.json').read_text('utf8'))
    with np.load(folder/'meshes10.npz') as m:return {k:(m[k+'_v'],m[k+'_f']) for k in fields}
