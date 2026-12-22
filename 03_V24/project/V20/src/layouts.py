"""Principal layouts measured in the supplied 640x360 framing.
Coordinates are camera targets in a perspective 3D rig, never video textures."""
from rig import *
from digits import aim
def shot(c,x,y,h,tilt,roll,mm):
    co,si=cos(tilt),sin(tilt)
    E=V(x,y,h);f=V(0.,co,-si);B=np.stack([X,np.cross(X,f),-f],1)@Rz(roll)
    c.view(E,E+f*2.4,mm,roll);c.pinned=E,B,mm
    return lambda x,y,d:E+B@V((x-320.)*d*36./(640.*mm),(180.-y)*d*36./(640.*mm),-d)
def pin(c):
    if hasattr(c,'pinned'):
        E,B,mm=c.pinned
        c.E=E;c.B=B;c.mm=mm
        c.focus=max(.061,((c.G.p if c.G.on else c.S.p)-E)@(-B[:,2]))
def reset(c):
    for h in [c.G,c.S]:
        h.absA.clear();h.absL.clear();h.girdle={}
    c.lines.clear();c.flares.clear();c.dust.clear()
    c.fx=None;c.flash=0.;c.shake=.0;c.arc=.0;c.speed=.0;c.blast=.0
def keypose(c):
    f,g,s,i=c.f,c.G,c.S,c.key
    if i==486:
        reset(c)
        # Wrist guard and the folded leg balance the leading sole on the near plane.
        inrush=ramp(485.89,488.91,f)
        d=ramp(491.,526.,f);exit=ramp(525.7,534.13,f)
        A=shot(c,-.198,-1.954,1.717,.287,-.126,20.7)
        g.set(0.,0.,.283,1.,-.824-.168*d,-.241,1.239+.079*d)
        g.p=A(313.-47.*d+141.*(1.-inrush)-771.*exit,130.+8.*d-52.*(1.-inrush)+139.*exit,1.926-.241*d+1.83*(1.-inrush)-.639*exit)
        g.p[2]+=.273*pulse(f-487.57,.621)
        g.look(-.153,.594+.114*d,.032)
        g.leg(-1,.3,.3);g.leg(1,.23,-.1)
        g.solve()
        p=g.p
        g.reach(-1,p+V(-.122,.103,.296),0,.19,pole=V(-.683,.149,.635))
        g.reach(1,p+V(.452,-.196,.242),0,-.57,pole=V(.821,-.354,-.777))
        g.absL[1]=p+V(.474,.384,-.462),Rz(.89)@Rx(.899)
        g.knees={1:V(.562,-.399,-.657),-1:V(-.528,-.371,.875)}
        g.absL[-1]=(p+V(-.511,-.605,-.076),Rx(-1.133)@Rz(1.386))
        c.footpath=(A,inrush,d,exit)
        s.set(0.,0.,1.497,.68,-1.581+.235*(1.-inrush)+.031*d,.084,.227)
        s.p=A(528.+9.*d-137.*(1.-inrush),196.-.93*d-31.*(1.-inrush),3.079+.023*d)
        s.look(-.42,.102,-.21);s.aim[1]+=.261
        s.solve()
        for n in (-1,1):
            s.reach(n,s.p+V(.058,n*.238,.032),pole=V(-.021,.071*n,-.96))
        s.knees={-1:V(.889,.197,.129),1:V(.84,.519,.142)}
        for n in (-1,1):
            a=s.p+V(-.043-.157*n,.136*n,.0)
            a[2]=ground(*a[:2])+.131
            s.absL[n]=a,Rz(1.493-.272*n)
        s.wind=1.073;s.sway=.024
        c.light=.791;c.speed=.061+.579*(1.-inrush)+.693*exit
    elif i in (1082,1093):
        reset(c)
        # The close-up pulls back from the hand to reveal the planted stance.
        a=ramp(1086.,1091.,f);b=ramp(1094.,1105.,f);q=ramp(1109.,1124.,f);recoil=pulse(f-1098.,1.99)
        mm=28.6-5.16*b-3.18*q
        A=shot(c,-1.47,-2.216,1.635,.257,.019-.194*b,mm)
        g.set(.0,.0,.643,.731,.038+.057*recoil,-.116,-.184-.041*a)
        g.p=A(228.+27.*b+15.*q,268.-37.*b-8.*q,2.113+.093*q)
        g.look(-.138,-.056,-.029)
        g.solve()
        g.reach(1,g.p+V(.318,-.456,.537-.042*recoil),1,roll=-1.12,pole=V(-.452,-.163,-1.))
        g.reach(-1,g.p+V(-.591,-.209,.259),0,pole=V(-.476,-.543,-.823))
        g.knees={-1:V(-1.,-.471,.171),1:V(.882,-.329,.084)}
        for n in (-1,1):g.leg(n,.619,.249*n,.0,.08*n,.671)
        c.light=.976;c.blast=.37
    elif i==1829:
        reset(c)
        # The last planted drawing is 1872. Retain a diminishing body volume for the takeoff.
        u=ramp(1829.,1872.,f);z=ramp(1872.,1875.,f)
        A=shot(c,.0,-3.167,.543,-.146,-.192,24.43)
        g.set(.0,.0,-.057,.924,1.093+.036*u,-.004,.052)
        g.p=A(329.-2.*u,179.-3.*u-12.*z,3.635-.104*u-.173*z)
        g.look(.014,.583-.058*u,.073)
        g.solve()
        for n,tag in [(-1,'R'),(1,'L')]:
            p=g.hands[tag+'Shoulder']
            g.reach(n,p+V(n*.259,-.154,-.319+.025*n+.031*u),1,roll=-n*.742,pole=V(n*.846,.19,.728))
        g.absL[-1]=g.p+V(-.053,-.013+.119*z,-.794+.051*z),Rz(.037)@Rx(.284+.893*z)
        g.absL[1]=g.p+V(.092,.476,-.351-.033*u),Rz(.185)@Rx(1.311)
        g.knees={-1:V(.04,-1.,.073),1:V(.128,-1.,-.043)}
        c.light=.781
        if f>=1876.:g.on=False
def onpath(c):
    if not hasattr(c,'footpath'):return
    A,q,d,t=c.footpath
    m=c.bones
    p=m[31,:3,3].copy();old=m[32,:3,3].copy();oldA=m[33,:3,3].copy()
    # Perspective extension in real 3D. The elbow of the silhouette is the knee.
    e=mix(old,A(196.-62.*d-978.*t,131.+17.*d+248.*t,1.483-.148*d),q)
    a=mix(oldA,A(83.-61.*d-1053.*t,184.+18.*d+235.*t,.716-.104*d),q)
    for j,x,y,span in [(31,p,e,.438),(32,e,a,.431)]:
        v=m[j,:3,:3]
        R=aim(v[:,2],x-y)@v
        R[:,2]*=np.linalg.norm(y-x)/span
        R[:,:2]*=1.+q*(.291 if j==31 else .061)
        m[j,:3,:3]=R;m[j,:3,3]=x
    m[40,:3,:2]*=1.244
    m[23,:3,:2]*=1.132;m[24,:3,:2]*=1.049
    m[33,:3,3]=a
    m[33,:3,:3]=Rx(-.682)@Rz(1.97)@Rx(.143)
    m[33,:3,:3]*=1.+.249*q
