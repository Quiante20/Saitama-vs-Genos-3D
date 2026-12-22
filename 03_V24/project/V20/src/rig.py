"""World stage. Distances in metres. Source frame numbers start at zero."""
from assets import *
from math import atan2
V=lambda *x:np.array(x,dtype=float)
X,Y,Z=np.eye(3)
def sat(x):return min(max(x,0.),1.)
def mix(a,b,q):return a+(b-a)*q
def ease(x):
    a=sat(x);return a*a*(3.-2.*a)
def ramp(a,b,x):return ease((x-a)/(b-a))
def pulse(x,s):return exp(-(x/s)**2)
def track(t,*k):
    for a,b in zip(k,k[1:]):
        if t<=b[0]:return mix(np.array(a[1:]),np.array(b[1:]),ramp(a[0],b[0],t))
    return np.array(k[-1][1:])
def armik(a,w,elbow,l1,l2):
    unit=norm(w-a)
    length=max(abs(l1-l2)+.00001,min(l1+l2-.00014,float(np.linalg.norm(w-a))))
    x=(l1*l1-l2*l2+length*length)/(2.*length)
    n=norm(elbow-unit*np.dot(elbow,unit))
    return a+unit*x+sqrt(max(.0,l1*l1-x*x))*n,a+unit*length
def axis(a,b,x):
    z=norm(a-b);y=norm(np.cross(z,x));xx=np.cross(y,z)
    return np.stack([xx,y,z],1)
def tr(p,M):
    v=np.eye(4);v[:3,:3]=M;v[:3,3]=p;return v
def turn(a,b,u):return norm(a*(1.-u)+b*u)
speech=np.load(cache/'speech.npy')
class Person:
    def __init__(self,b,t):
        self.b=b;self.t=t;self.name='G_' if b else 'S_'
        self.on=False;self.p=V(0,0,.95);self.yaw=0.;self.twist=0.
        self.lean=0.;self.bank=0.;self.aim=V(0.,0.,0.)
        self.arms={};self.feet={};self.absA={};self.absL={}
        self.pose={};self.hands={};self.head=None
        self.wind=.12;self.sway=0.;self.anger=0.;self.talk=speech[b,max(0,min(nframes-1,int(t+.5)))]
        self.blink=0.;self.back=False
        self.pupil=0.
    def set(self,x=0.,y=0.,yaw=0.,z=.952,l=.0,tw=.0,bank=.0):
        self.on=True;self.p=V(x,y,z+ground(x,y));self.yaw=yaw;self.lean=l;self.twist=tw;self.bank=bank
        return self
    def look(self,y=0.,pitch=0.,bank=0.):
        self.aim=V(y,pitch,bank);return self
    def arm(self,s,across=0.,fwd=.09,up=-.553,hand=0,roll=.0):
        self.arms[s]=(V(across,-fwd,up),hand,roll)
        return self
    def reach(self,s,point,hand=0,roll=0.,align=None,pole=None):
        self.absA[s]=(point,hand,roll,align,pole);return self
    def leg(self,s,spread=.155,fwd=.0,height=0.,pitch=.0,toe=.17):
        self.feet[s]=(spread,fwd,height,pitch,toe)
        return self
    def guard(self,a=1.):
        for s in (-1,1):
            self.arm(s,-s*.107,.321+.04*s,.152-.071*s)
            self.leg(s,.314,.23*s)
        return self
    def run(self,phase=0.,power=1.):
        for s in (-1,1):
            q=s*sin(phase); h=s*cos(phase)
            self.arm(s,.097*s-.073*s*q,power*(.46*q+.026),-.28+.217*q*q+.119*q)
            self.leg(s,.15,power*(-.545*q-.059),max(0.,self.p[2]-.901)+.098+.243*max(.0,h)*power,.36+.87*q)
        self.twist=.42*sin(phase);self.bank=.074*cos(phase);self.wind=.94
        self.aim[1]=-.37;return self
    def solve(self):
        self.pose.clear()
        if not self.on:return
        t=self.t/30.
        b=self.b
        self.flat=F=Rz(self.yaw)
        self.axes=B=F@Rz(self.twist)@Rx(self.lean)@Ry(self.bank)
        shift=(.0038+.001*b)*sin(4.35*t+b*.65)
        P=self.p;O=P+B@V(0,0,.708+shift)
        self.anchor=O
        HR=F@Rz(self.aim[0]+self.twist*.29+.013*sin(3.59*t))@Rx(self.aim[1]+self.lean*.651+.016*sin(2.78*t+.3*b))@Ry(self.aim[2]+.37*self.bank)
        self.head=O+B@V(0,0,-.083)+HR@V(0,-.005,.083)
        self.HR=HR
        def place(k,p,m):self.pose[self.name+k]=tr(p,m)
        place('pelvis',P,F@Rz(self.twist*.36));place('chest',O,B);place('head',self.head,HR)
        if not b:place('cloth',O,B)
        for s,side in [(-1,'R'),(1,'L')]:
            T=P+F@Rz(self.twist*.36)@V(.088*s,0,-.004)
            dx,dy,ht,pitch,toe=self.feet.get(s,(.155,0.,0.,0.,.145))
            shoe=F@Rz(s*toe)@Rx(pitch)
            ankle=P+F@V(s*dx,-dy,0.)
            ankle[2]=ground(*ankle[:2])+.108+max(0.,ht)
            # Lift the toe or heel clearance for a rolling shoe instead of clipping its sole.
            if ht<.16:
                ankle[2]+=max(0.,.161*sin(pitch),-.055*sin(pitch))*(1.-ramp(.052,.16,ht))
            if hasattr(self,'support'):
                ankle=self.support[0:3].copy() if s==-1 else self.support[3:6].copy()
            if s in self.absL:ankle,shoe=self.absL[s]
            pole=np.cross(F@X,norm(ankle-T))+.173*s*(F@X)
            # A vertical calf has its patella ahead of the ankle
            pole=getattr(self,'knees',{}).get(s,-np.cross(F@X,norm(ankle-T))+.214*s*(F@X))
            K,A=armik(T,ankle,pole,.438,.431)
            place(side+'thigh',T,axis(T,K,F@X));place(side+'shin',K,axis(K,A,F@X));place(side+'boot',A,shoe)
            shoulder=O+B@V((.191 if b else .193)*s,0.,-.231)
            shoulder+=B@getattr(self,'girdle',{}).get(s,V(0.,0.,0.))
            self.hands[side+'Shoulder']=shoulder
            if b:place(side+'pauldron',shoulder,B)
            rel,hmode,roll=self.arms.get(s,(V(s*.041,.002,-.575),0,.01))
            wrist=shoulder+B@rel
            rot=None;pl=None
            if s in self.absA:wrist,hmode,roll,rot,pl=self.absA[s]
            d=norm(wrist-shoulder)
            # Elbow naturally trails below the fist, including upstrokes.
            if pl is None:pl=norm(np.cross(B@X,d))+B@V(.47*s,.23,-.15)
            E,W=armik(shoulder,wrist,pl,.316,.283)
            M=axis(shoulder,E,B@X);L=axis(E,W,B@X)
            place(side+'upper',shoulder,M);place(side+'fore',E,L)
            R=L@Rz(roll) if rot is None else rot
            place(side+['hand','open','point'][hmode],W,R)
            self.hands[s]=W+R@V(0,0,-.121)
            self.hands[side+'Wrist']=W
    def at(self,x,y,z):return self.head+self.HR@V(x,-y,z)
class Stage:
    def __init__(self,f):
        self.f=f;self.t=f/30.;self.S=Person(0,f);self.G=Person(1,f)
        self.cam=None;self.shake=.0;self.light=1.;self.speed=0.;self.red=0.;self.scan=0.;self.fx=0.;self.scar=0.;self.key=0
        self.dust=[];self.flares=[];self.lines=[];self.flash=0.;self.blast=0.;self.arc=0.;self.mode=0;self.debris=0.
        self.noRock=False;self.city=False;self.camFunc=None
    def fog(self,x,y,z,r,k=1.):
        self.dust.append([x,y,z,r,k])
    def glow(self,p,r=.4,k=1.):self.flares.append([*p,r,k])
    def ray(self,a,b,r=.24,k=1.):self.lines.append([*a,r,*b,k])
    def view(self,eye,target,mm=43.,roll=.0):
        self.cam=(np.array(eye),np.array(target),mm,roll);self.camFunc=None
    def frame(self,tgt,direction,width,mm=48.,roll=.0):
        self.view(tgt+norm(np.asarray(direction))*width*mm/36.,tgt,mm,roll)
    def portrait(self,char,width=.45,height=-.035,az=.0,elev=.0,roll=.0,x=.0,mm=61.,depth=.075):
        def setup():
            H=char.head;A=char.HR
            tgt=H+A@V(x,-depth,height)
            self.frame(tgt,A@V(sin(az),-cos(az),elev),width,mm,roll)
        self.camFunc=setup
    def done(self):
        self.S.solve();self.G.solve()
        if self.camFunc:self.camFunc()
        if self.cam is None:self.frame(V(0,0,1.),V(0,-1,.0),4.6)
        if self.fx is not None and callable(self.fx):self.fx()
        E,C,mm,r=self.cam
        v=norm(C-E);side=norm(np.cross(v,Z))
        B=np.stack([side,np.cross(side,v),-v],1)@Rz(r+self.shake*.47*sin(self.f*1.92))
        self.E=E+self.shake*V(sin(self.f*2.196),cos(self.f*1.489),sin(self.f*1.228))
        self.E[2]=max(ground(*self.E[:2])+.078,self.E[2]);self.B=B;self.mm=mm;self.focus=np.linalg.norm(E-C)
        self.bones=np.zeros((len(bones),4,4),dtype='f')
        for i,n in enumerate(bones):
            if n in self.S.pose:self.bones[i]=self.S.pose[n]
            elif n in self.G.pose:self.bones[i]=self.G.pose[n]
        return self
