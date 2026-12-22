"""V15 continuity between elbow, hand, calf, cuff and sole."""
from rig import *
import ankle12,boots10
from scipy.spatial.transform import Rotation
from math import acos
keys={910,395,428,486,633,886,1053,1136,1593,1922,1929,2574,2788,3262}
def swing(x,y):
    n=norm(x);m=norm(y);a=np.cross(n,m)
    return Rotation.from_rotvec(norm(a)*np.arctan2(np.linalg.norm(a),n@m)).as_matrix()
def solve(c,j,target,pole,orientation):
    B=c.bones
    p=B[j-2,:3,3]
    k,v=armik(p,target,pole,.438,.431)
    h=axis(p,k,orientation[:,0]);s=axis(k,v,orientation[:,0])
    B[j-2]=tr(p,h);B[j-1]=tr(k,s);B[j]=tr(v,orientation)
def align(c,j,cap=.692):
    b=c.bones
    A=b[j,:3,:3];J=b[j-1,:3,:3]
    z=norm(A[:,2]);shin=norm(J[:,2])
    th=acos(np.clip(z@shin,-1.,1.))
    if th>cap:
        delta=(th-cap)-.193*np.tanh((th-cap)/.193)
        A[:]=Rotation.from_rotvec(delta*norm(np.cross(z,shin))).as_matrix()@A
def runner(c):
    # Turn toward a neutral palm but never roll abruptly across a straight elbow.
    for offset in (0,22):
        for j,sign in ((3,-1),(12,1)):
            a=offset+j
            B=c.bones
            if B[a,3,3]<.5:continue
            u=norm(B[a,:3,2]);e=norm(B[a+1,:3,2]);el=np.cross(u,e)*sign
            r=ramp(.131,.382,np.linalg.norm(el))
            if r<.0001:continue
            for hand in range(a+2,a+5):
                if B[hand,3,3]<.5:continue
                A=B[hand,:3,:3]
                H=norm(A[:,2])
                up=norm(A[:,1])
                pp=norm(el-H*(H@el))
                roll=np.arctan2(H@np.cross(pp,up),pp@up)
                over=max(.0,abs(roll)-1.147)
                d=np.sign(roll)*(over-.41*np.tanh(over/.41))*r
                A[:]=Rotation.from_rotvec(-d*H).as_matrix()@A
def apply(c):
    f,i,b=c.f,c.key,c.bones
    if i not in keys:return c
    if i in (1922,1929,2574):
        runner(c)
        return c
    if i==886:
        # During the descending axe kick the knee must clear the outer ribs.
        u=ramp(886.,896.,f)
        q=ramp(893.,907.,f)
        wave=sin(pi*q)
        hip=b[40,:3,3].copy()
        chest=b[23,:3,:3]
        # Unfold on the outside of the ribs, sweeping in front as the torso rolls.
        a=ramp(889.,905.9,f)
        d=norm(V(.635-.511*a,-.43-.61*a,.57-1.09*a))
        goal=hip+chest@d*(.811+.05*sin(pi*a))
        rot=b[42,:3,:3].copy()
        solve(c,42,goal,chest@V(.87,-.447,.547),rot)
        align(c,42,.55)
        # Let the wider diagonal travel across the frame without cropping the shoulders.
        c.E+=c.B@V(.035+.062*u,.171+.113*wave,.564+.167*wave)
        c.focus+=.57
        c.mm-=2.12
    if i==2788:
        f0=ramp(2792.3,2797.2,f)
        lean=ramp(2797.,2801.,f)
        kick=.164+.123*lean
        if f0>0.:
            # Plant on the ball of the foot while the heel comes up during the crouch.
            a=V(.622,-.083,0.)
            a[2]=ground(*a[:2])+.108*cos(kick)+.173*sin(kick)
            M=b[33,:3,:3]
            ang=2.313
            sw=Rotation.from_matrix((Rz(ang)@Rx(kick))@M.T).as_rotvec()
            R=Rotation.from_rotvec(sw*f0).as_matrix()@M
            p=mix(b[33,:3,3],a,f0)
            J=b[32,:3,3]-.5*(b[31,:3,3]+b[33,:3,3])
            pole=mix(norm(J),V(.753,.659,.717),f0)
            solve(c,33,p,pole,R)
    if i in (395,428,1053,1593):
        # Deflect the lower leg outward with a raised heel at load.
        for j in [33,42]:
            if b[j,3,3]<.5:continue
            k=b[j-1,:3,3];p=b[j,:3,3];old=b[j,:3,:3]
            z=norm(old[:,2]);sh=norm(k-p)
            w=ramp(.768,1.397,acos(np.clip(z@sh,-1.,1.)))
            if w<=0.:continue
            R=old@Rx(.341*w)
            root=b[j-2,:3,3]
            pole=k-(root+p)*.5
            lift=min(.062,max(0.,.307-(p[2]-ground(*p[:2])))*.425)*w
            solve(c,j,p+V(.0,.0,lift),pole,R)
            align(c,j)
    if i in (486,633):
        for j in [33,42]:
            if b[j,3,3]<.5:continue
            A=b[j,:3,:3]
            # Swing the toes around the ankle without changing the fast kick's reach.
            thigh=norm(b[j-2,:3,2]);shin=norm(b[j-1,:3,2])
            normal=norm(A[:,2])
            pole=thigh-shin
            u=norm(pole-(normal@pole)*normal)
            y=norm(A[:,1]);a=np.arctan2(normal@np.cross(y,u),y@u)
            power=ramp(486.,496.,f)*(1.-ramp(526.,534.,f)) if i==486 else ramp(633.,636.,f)*(1.-ramp(644.,650.,f))
            if j==33:
                if i==633:
                    # Keep the toe line continuous as the leg rotates through the vertical.
                    turn=a
                else:turn=1.026*power
                A[:]=Rotation.from_rotvec(turn*normal).as_matrix()@A
            align(c,j)
    if i==910:
        # Heel follows the calf on the falling rock, never move the fractured ground.
        align(c,33,.69)
        return ankle12.bend(c)
    if i in (1136,3262):
        for j in [11,20]:
            if b[j,3,3]>.5:align(c,j,.721)
        return boots10.bend(c)
    if i in (886,2788,633,395,428,1053,1593,486):
        for j in (33,42):
            if b[j,3,3]>.5:align(c,j,.818)
        ankle12.bend(c)
    return c
