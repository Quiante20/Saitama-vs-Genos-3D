"""Finish the arm silhouettes in 3D, in the current rib-cage frame."""
from rig import *
from hands10 import put
from scipy.spatial.transform import Rotation

def swing(a,b):
    x=np.cross(a,b);l=np.linalg.norm(x)
    if l<1.e-8:return np.eye(3)
    return Rotation.from_rotvec(x*(atan2(l,np.dot(a,b))/l)).as_matrix()

def articulation(c,j):
    a,e=c.bones[j,:3,3],c.bones[j+1,:3,3]
    if not c.bones[j,3,3]:return
    k=next(k for k in (j+2,j+3,j+4) if c.bones[k,3,3]>.5)
    g=c.bones[k]
    w=g[:3,3]
    u,v=norm(e-a),norm(w-e)
    # Keep the biceps and the forearm from folding into one another.
    if np.dot(u,v)<-.76605:
        want=norm(u*(-.76604)+norm(v-u*np.dot(u,v))*.64279)
        rot=swing(v,want)
        c.bones[j+1,:3,:3]=rot@c.bones[j+1,:3,:3]
        g[:3,3]=e+rot@(w-e)
        g[:3,:3]=rot@g[:3,:3]
        v=want
    d=-norm(g[:3,2])
    if np.dot(d,v)<.74315:
        goal=.74315*v+.66912*norm(d-v*np.dot(d,v))
        g[:3,:3]=swing(d,goal)@g[:3,:3]

def pose(c):
    f=c.f;i=c.key
    if i==3172:
        # Ease out of the warm close-up into the two-shot.
        pull=1.-ramp(3196.,3213.,f)
        aim=c.S.head-c.E
        c.E+=(aim@c.B[:,0]*.32*c.B[:,0]+aim@c.B[:,1]*.56*c.B[:,1])*pull
        c.mm*=1.+.431*pull
    if i in (3999,4051):
        c.bones[21]=0.
    if i==4187:
        # Clavicles ease in as the upper arms press against the ribcage.
        O=c.bones[1,:3,3];B=c.bones[1,:3,:3]
        def center(x,y,z):return O+B@V(x,y,z)
        dz=.003*sin(f*.118)
        c.bones[3,:3,3]=center(-.184,-.042,-.235)
        c.bones[12,:3,3]=center(.209,-.067,-.235)
        put(c,3,center(.051,-.185,-.370+dz),None,B@V(.84,.563,-.046),B@V(-.39,.887,-.141),V(.845,.576,.931),center(-.177,-.236,-.469+dz))
        put(c,12,center(-.086,-.128,-.464+dz),None,B@V(-.856,.316,.193),B@V(.27,.931,-.112),V(.794,.636,.889),center(.201,-.218,-.507+dz))
        c.E+=c.B[:,0]*.029
        c.mm*=.946
    if i==4641:
        # Cocked glove passes the shoulder in silhouette. The elbow leads
        # back and the wrist stays ahead of it, level with the lower ribs.
        B=c.bones[1,:3,:3]
        u=ramp(4673.,4727.,f)
        a=c.bones[3,:3,3]
        w=a+B@V(-.14+.178*u,-.123-.053*u,-.087-.027*u)
        put(c,3,w,B@V(-.55,.73,-1.),B@V(.23+.534*u,-.48,.719-.221*u),B@V(1.,.44,.07))
        c.mm*=.887
        c.E-=c.B[:,0]*.013
    if i==4775:
        # The forced perspective punch offsets the glove towards the lens.
        # Maintain both sockets by carrying the same foreshortening into the sleeve.
        R=c.bones[4,:3,:3]
        ray=c.bones[5,:3,3]-c.bones[4,:3,3]
        c.bones[4,:3,:3]=swing(-norm(R[:,2]),norm(ray))@R
        c.bones[4,:3,2]=-ray/.283
    if i==4895 and f<4898.93:
        # Draw back from the hip, then uncoil into the existing stop pose.
        B=c.bones[1,:3,:3]
        a=c.bones[3,:3,3].copy()
        e=c.bones[4,:3,3].copy()
        w=c.bones[5,:3,3].copy()
        u=ramp(4895.32,4898.89,f)
        a0=norm(B@V(-.51,.654,-.57))
        v0=norm(B@V(-.03,-.975,.245))
        E=a+.316*norm(mix(a0,norm(e-a),u))
        W=E+.283*norm(mix(v0,norm(w-e),u))
        for j,beg,end in ((3,a-E,a-e),(4,E-W,e-w)):
            c.bones[j,:3,:3]=swing(norm(end),norm(beg))@c.bones[j,:3,:3]
        c.bones[4,:3,3]=E
        c.bones[5,:3,3]=W
        c.bones[5,:3,:3]=swing(-norm(c.bones[5,:3,2]),norm(W-E))@c.bones[5,:3,:3]
    for j in (3,12):
        if i not in (3128,):articulation(c,j)
    if i in (870,1969,3262):
        for j in (25,34):articulation(c,j)
    return c
