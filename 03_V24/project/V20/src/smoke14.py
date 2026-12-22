"""Two shot-specific retakes. Camera & body use the same subframe clock."""
import numpy as np
from rig import V,X,Y,Z,norm,mix,ramp,pulse,axis,tr,armik,Rx,Ry,Rz,bones,ground
def vane(M,k,a,D,x,scale):
    M[k]=tr(a,axis(a,a-D,x)@np.diag(scale))
def eye(c,dir):
    back=norm(np.asarray(dir))
    right=norm(np.cross(Z,back))
    c.B=np.stack([right,np.cross(back,right),back],1)
    return c.B
def apply(c):
    f=c.f
    if c.key not in (1454,1529): return c
    M=c.bones;g=c.G
    if c.key==1454:
        u=ramp(1454.,1529.,f)
        l=ramp(1485.,1505.,f)
        k=ramp(1514.,1528.,f)
        r=eye(c,[1.,.194,-.023])
        c.mm=32.+.59*u
        c.focus=.923
        pa=M[30,:3,3].copy()
        c.E=pa+r@V(.196-.024*u,.081-.007*u,.489-.025*u)
        for j in (0,1):
            d=r@V(.15+.539*j+.29*l*j+.51*k*j,.956-.206*j-.442*l*j-.42*k*j,.19)
            pos=pa+r@V(-.004+.063*j,.044,.035)
            vane(M,44+j,pos,d,r[:,0],[3.31,2.67,1.95-.448*j])
        # The incineration side catches the eye from behind his right shoulder.
        for j in range(3):
            d=r@V(.97,-.019-j*.041-k*j*.152,.24+.049*j)
            v=pa+r@V(.023,.034-j*.039,.0)
            M[52+j]=tr(v,axis(v,v+d,r[:,1])@np.diag([.61,.81,.639-.045*j]))
        P=M[2,:3,3].copy()
        T=Rz(np.pi-.27-.08*u)
        l0=10.446
        S=c.E+r@V((.562+.007*u)*20.25/c.mm*l0,-.088*20.25/c.mm*l0,-l0)
        S[2]=ground(S[0],S[1])+.951
        for j in range(22):
            if M[j,3,3]>.5:
                M[j,:3,3]=S+T@(M[j,:3,3]-P);M[j,:3,:3]=T@M[j,:3,:3]
        c.S.head=M[0,:3,3].copy();c.S.HR=M[0,:3,:3].copy()
        c.heat=.9;c.light=.88
    else:
        # Retract the exposed cowl in three stages and keep the forearm
        # aligned with the knuckles as the head rolls into the wind.
        u=ramp(1529.,1551.,f)
        k=ramp(1536.,1545.,f)
        s=ramp(1544.,1570.,f);last=ramp(1572.,1593.,f)
        r=eye(c,[.04,-1.,.064])
        c.mm=62.+2.*u
        c.focus=1.403
        o=M[24,:3,3].copy()
        B=Rz(-.15)@Rx(.642+.269*s+.137*last)@Ry(-.576-.082*s)
        anchor=o+B@V(0.,0.,.707)
        M[23]=tr(anchor,B)
        for j in (63,64,65,66,71,72): M[j]=np.zeros((4,4))
        R=Rz(.181+.031*s)@Rx(.486+.028*u+.087*s+.105*last)@Ry(-.328-.118*s)
        h=anchor-B[:,2]*.083+R@V(.0,-.005,.083)
        M[22]=tr(h,R);g.head=h;g.HR=R;g.anchor=anchor
        D=1.516+.102*u
        c.E=h+r@V((.262+.014*u+.021*s)*20.25/c.mm*D,(-.045+.008*u+.064*s+.026*last)*20.25/c.mm*D,D)
        c.drive[22,0]=.123+.574*ramp(1546.,1553.,f)-.422*last
        c.drive[22,1]=.069
        c.drive[22,2]=1.
        c.lookG=(1.216,2.32,.45,.0)
        for side,m,j0,v0 in [(-1,25,30,44),(1,34,39,59)]:
            a=anchor+B@V(.195*side,-.109 if side>0 else .056,-.194 if side>0 else -.24)
            if side>0:
                a+=r@V(-.015,.019+.081*u+.024*s+.007*last,.009)
                t=ramp(1529.,1547.,f)
                q=(r.T@(a-c.E))
                x=(.234+.17*t+.021*s-.052*last)
                y=(-.035-.066*t-.122*s+.006*last)
                fac=(abs(q[2])-.55)*20.25/c.mm
                delta=V(fac*x-q[0],fac*y-q[1],.553+.031*t)
                w=a+r@delta
                e,w=armik(a,w,r@V(.197,.064,-.046),.316,.283)
            else:e,w=armik(a,a+B@V(-.126,-.268,-.411),-X-Z,.316,.283)
            upper=axis(a,e,X);fore=axis(e,w,X)
            M[m]=tr(a,upper);M[m+1]=tr(e,fore)
            M[j0]=tr(a,B@np.diag([1.176,1.15,1.15]))
            H=fore if side<0 else r@Rz(-.125-.249*k)@Rx(.314-.193*s)@Ry(np.pi-.14-.083*k)
            M[m+2]=tr(w,H@np.diag([1.016,1.016,1.016]))
            M[v0+14]=M[m+2]@tr(V(0.,.001,.0),np.diag([1.053,1.,1.]))
            for j in (0,1):
                d=r@V(-.166+.59*j,.96,-.062)
                pos=a+r@V(-.041+.075*j,.059,-.029)
                vane(M,v0+j,pos,d,r[:,0],[2.67,1.71,1.686])
            if side>0:
                for j in range(2):
                    b=ramp(1530.+1.96*j,1536.+2.531*j,f)
                    M[61+j]=M[36]@tr(V(.024-.048*j,.003,-.029),Rx(-1.48+b*1.392)@Ry(.16-.167*j)@np.diag([.78,.61,.595-.521*b]))
                for j in range(4):
                    b=ramp(1530.+j*.28,1536.+j*.93,f)
                    M[67+j]=M[36]@tr(V(.026*(j-1.5),-.027,-.016),Rx(-.29+.384*b)@np.diag([.434,.434,.672-.538*b]))
        c.heat=.966
    trim(c,M,r)
    return c

# Close-up hand and two shoulder ornaments, shared by the reverse angles.
from functools import lru_cache
@lru_cache(None)
def trim_parts():
    from mech14 import Geo,carbon,ebony,black,titan,steel,amber,lamp,gold
    rows={}
    for i in range(4):
        k=Geo(63+i)
        k.box((0.,.0,.003),(.033,.059,.079-i*.003),ebony,.005,Rx(.039))
        k.box((0.,-.029,.009),(.032,.025,.062-i*.002),titan,.004,Rx(.124))
        k.box((0.,-.02,.033),(.033,.047,.02),titan,.003,Rx(-.088))
        k.box((0.,-.014,-.036),(.031,.041,.024),ebony,.003,Rx(-.719))
        k.box((0.,-.039,-.018),(.024,.006,.007),amber,.001)
        k.box((0.,-.042,-.018),(.021,.002,.004),lamp,.0004)
        k.box((0.,-.035,.035),(.027,.009,.003),gold,.0005)
        k.box((-.012,-.043,.008),(.002,.001,.039),steel,.0002)
        for j in (-1,0,1):
            k.cyl((.008*j,-.041,.024-.002*abs(j)),.0025,.0038,black,n=7)
        k.cyl((.0,.009,.026),.018,.033,carbon,Rz(np.pi/2.),n=12)
        rows[63+i]=k.emit(1)
        k=Geo((61,62,67,68)[i])
        k.joint(.0,-.012,.044,.011,amber,5)
        k.box((.0,-.039,.057),(.029,.01,.042),carbon,.003,Rx(-.273))
        k.cyl((.0,-.046,.049),.011,.008,steel,n=12)
        k.cyl((.0,-.049,.049),.008,.009,black,n=12)
        k.cyl((.0,-.054,.049),.005,.004,lamp,n=12)
        k.box((0.,-.043,.065),(.021,.004,.004),amber,.0008,Rx(-.132))
        k.box((0.,.002,.041),(.023,.038,.028),carbon,.004)
        rows[k.j]=k.emit(1)
    g=Geo(71)
    g.box((.0,-.011,.0),(.133,.095,.091),ebony,.016)
    g.box((-.021,.001,-.024),(.106,.093,.078),carbon,.012,Ry(-.178))
    # Thumb folds diagonally under the fingers and tucks against the index pad.
    g.box((-.036,-.037,-.051),(.082,.042,.039),carbon,.006,Ry(.052))
    g.box((-.004,-.046,-.049),(.046,.036,.035),ebony,.006,Ry(-.217))
    g.box((-.041,-.058,-.051),(.012,.002,.026),gold,.001)
    g.cyl((.0,.048,.0),.059,.051,carbon,n=18)
    for j in [0,1]:
        g.cyl((0.,.028+j*.024,.0),.061,.005,amber if j==0 else steel,n=16)
    rows[71]=g.emit(1)
    for j in (0,1):
        k=Geo(72+j)
        k.box((.0,.013,.0),(.122,.068,.052),ebony,.009,Ry(-.07))
        k.box((.0,-.013,-.004),(.106,.026,.039),carbon,.004,Ry(-.07))
        for i in (-1,0,1):
            k.box((.026*i,-.027,-.004+.002*i),(.013,.006,.022),gold,.001,Ry(-.24))
            k.box((.026*i,-.031,-.004+.002*i),(.007,.005,.019),lamp,.001,Ry(-.24))
        k.cyl((.052,-.018,.0),.018,.028,ebony,n=14)
        k.cyl((.052,-.029,.0),.013,.011,titan,n=14)
        k.cyl((.052,-.032,.0),.009,.012,amber,n=14)
        rows[72+j]=k.emit(1)
    return rows

def trim(c,m,r):
    f=c.f
    V0=r@Rx(-np.pi/2)
    if c.key==1454:
        a=m[30,:3,3]
        for i in (0,1):
            m[72+i]=tr(a+r@V(.087-.061*i,.049-.081*i,.033),V0@Ry(-.098-.268*i)@Rz(-.41))
        return
    u=ramp(1529.,1548.,f)
    k=ramp(1543.,1572.,f)
    w=m[36,:3,3].copy()
    a=m[39,:3,3]
    for j in range(2):
        m[72+j]=tr(a+r@V(.045-.039*j,.082-.046*j,.072+.017*j),V0@Ry(-.236-.552*j)@Rz(-.427)@np.diag([.914,.742,.893]))
    R=V0@Ry(.028+.091*u+.044*k)@Rz(.121+.023*k)@Rx(-.073+.165*u-.06*k)
    wp=w+r@V(.014,-.001,.029)
    R=R*.862
    m[71]=tr(wp,R)
    for i in range(4):
        x=ramp(1530.1+.491*i,1537.+.691*i,f)
        h=1.-x
        start=wp+R@V((i-1.5)*.033,-.063-.012*h-.004*np.sin(i),.003-.006*max(0.,i-1)+.039*h)
        m[63+i]=tr(start,R@Ry(-.069+(i-1.5)*.071*h)@Rx(-.447+.72*h))
        plate=ramp(1532.7+i*.639,1538.5+i*.827,f)
        part=(61,62,67,68)[i]
        m[part]=m[63+i]@tr(V(.0,.054*plate,-.046*plate),Rx(-.19*plate))
    for j in (36,69,70):m[j]=np.zeros((4,4))
def skin(s):
    return s.replace("int b=a%22;", """int b=a%22;
        if(kind<79.5&&((shot==1454.&&a>=72)||(shot==1529.&&((a>=61&&a<=68)||a>=71)))){
            gl_Position=vec4(2.,2.,2.,1.);return;
        }""")
