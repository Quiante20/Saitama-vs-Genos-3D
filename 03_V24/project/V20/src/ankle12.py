"""Continuous Genos boot. Keep the outsole rigid and transport the collar with the shin."""
import numpy as np
from world import mesh,grid,smooth,normals

def _boot(tag,side):
    from assets import idx,bones,spec,make,linear
    # Cross sections from heel to rolled hem, in mm. The welt, heel and toe cap
    # share edges with the vamp. No free-floating strap or separate floating sole.
    profile=np.array([
        (-105.5,51,187,65,.38),(-104,56,192,70,.47),(-101,59,194,72,.58),
        (-98,61,195,73,.54),(-91,62,195,74,.44),(-87,62,195,74,.44),
        (-85,63,195,74,1.42),(-83,63,195,74,1.42),(-81,61,194,72,.44),
        (-79,60,193,71,.58),(-77,61,193,71,1.),(-71,62,192,70,1.),
        (-64,62,189,69,1.),(-58,61,184,68,1.),(-52,60,176,68,1.),
        (-47,59,164,67,1.),(-42,57,147,66,1.),(-37,56,130,65,1.),
        (-31,55,112,64,1.),(-25,54,97,63,1.),(-19,53,85,62,1.),
        (-12,52,75,60,1.),(-5,51,67,58,1.),(2,50,60,56,1.),
        (9,49,55,54,1.),(17,48,51,52,1.),(25,47,48,50,1.),
        (33,46,46,48,1.),(41,45,45,47,1.),(49,44,44,46,1.),
        (57,44,44,45,1.),(65,44,44,44,1.),(73,44,44,44,1.),
        (81,44,44,44,1.),(89,44,44,44,1.),(97,44,44,44,1.),
        (105,44,44,44,1.),(112,44,44,44,1.),(118,44,44,44,1.),
        (122,44,44,44,.54),(124,45,45,45,.79),(127,46,46,46,1.15),
        (136,46,46,46,1.1),(138,46,46,46,1.37),(140,45,45,45,1.),
        (141,43,43,43,.57),(141.25,36,36,36,.29)])
    z,w,fore,aft,tone=profile.T[:,:,None]
    N=52;a=np.arange(N)
    phi=a*(2*np.pi/N);cs,sn=np.cos(phi),np.sin(phi)
    fl=1.-smooth(-57.,27.,z)
    def curve(k,b):return np.sign(k)*np.abs(k)**b
    x=curve(cs,1.-.21*fl)*w*(1.-.067*fl*sn)+side*fl*(2.6*sn-1.)
    y=(aft-fore)*.5+(aft+fore)*.5*curve(sn,1.-.17*fl)
    u=z+.21*side*x-.23*y
    crease=(1.37*np.cos(.172*u)+.98*np.sin(.257*u))*np.exp(-((u-57.)/46.)**2)*smooth(-16.,10.,z)*(1.-smooth(95.,118.,z))
    x+=cs*crease;y+=sn*crease
    z=z+5.3*smooth(129.,195.,-y)*(1.-smooth(-58.,-24.,z))+2.9*np.exp(-((y+16.)/32.)**2)*(1.-smooth(-91.,-80.,z))
    p=np.stack([x,y,z],axis=-1).reshape(-1,3)
    f=grid(len(z),N,True)
    b=np.stack([a,np.roll(a,-1),0*a+len(p)],1)
    upper=b+[len(p)-N,len(p)-N,1]
    p=np.vstack((p,p[:N].mean(0),p[-N:].mean(0)))
    # Keep the vertex count stable for existing per-vertex bake offsets.
    lo=b[:,::-1];tri=lo[:46:2];k=np.arange(len(tri))+len(p)
    p=np.vstack((p,p[tri].mean(1)))
    f=np.vstack([f,upper,np.delete(lo,np.arange(0,46,2),0)]+[np.stack((tri[:,j-1],tri[:,j],k),1) for j in range(3)])
    ton=np.r_[np.repeat(tone,N),.38,.29,np.full(23,.38)]
    assert len(p)==2469
    v,f=make(mesh(.001*p,f,idx('Boot'),spec['Boot'][2]),linear('Boot')*ton[:,None],bones.index(tag))
    v[:N*8,7]=.035
    v[:N,3:6]=(0.,0.,-1.)
    v[47*N,3:6]=(0.,0.,-1.)
    v[-23:,3:6]=(0.,0.,-1.)
    return v,f

def shoes(parts):
    for side in ('L','R'):
        # Round both sides of the knee. The flat ends of the old trouser
        # sections were visible with bent knees in the opening stance.
        v,f=parts['G_'+side+'thigh']
        def ring(i,h,r):
            a=v.reshape(24,21,-1)[i]
            a[:,:2]*=(.001*r/np.linalg.norm(a[:,:2],axis=1).mean())
            a[:,2]=h*.001
        for i,(h,r) in enumerate([(-491,6),(-483,29),(-467,45),(-446,52),(-418,55)]):
            ring(i,h,r)
        v[:,3:6]=normals(v[:,:3],f)
        tag='G_'+side+'shin'
        v,f=parts[tag]
        # The trouser leg terminates inside the new collar. Its exposed
        # radius at the collar is larger than its hidden end.
        for i,(h,r) in enumerate([(-16,52),(-5,50),(8,47),(18,41),(27,31),(33,7)]):
            ring(18+i,h,r)
        z=v[:,2]
        z[:]=np.where(z<-.24,-.24+(z+.24)*.488,z)
        v[:,:2]*=(1.-.38*smooth(.263,.332,-z))[:,None]
        v[:,3:6]=normals(v[:,:3],f)
        tag='G_'+side+'boot'
        parts[tag]=_boot(tag,1 if side=='L' else -1)
    return parts

def shapes(v):
    z=v[:,2]
    w=smooth(-.023,.109,z)[:,None]*v[:,:3]
    w[:,2]=.014*np.logaddexp(0.,z/.014)*smooth(-.068,-.030,z)
    sh={'Ankle '+a+b:np.eye(3,dtype='f')[i]*(w[:,j,None]*(4. if j==2 else 2.))
            for i,a in enumerate('XYZ') for j,b in enumerate('XYZ')}
    bow=.117*16*(z/.431)**2*(1.-z/.431)**2*smooth(.002,.095,z)
    for i,a in enumerate('XYZ'):sh['Cuff '+a]=np.eye(3,dtype='f')[i]*bow[:,None]
    return sh

def _swing(d):
    x,y,z=d
    a=np.array([[0.,0.,x],[0.,0.,y],[-x,-y,0.]])
    return np.eye(3)+a+(a@a)/max(1.+z,.00001)

def bend(c):
    if c.G.on:
        for j in (33,42):
            B=c.bones[j,:3,:3];K=c.bones[j-1,:3,:3]
            bs=np.linalg.norm(B,axis=0);ks=np.linalg.norm(K,axis=0)
            R=B/bs;U=K/ks
            d=R.T@U[:,2]
            # Keep the planted sole fixed. Let the boot follow extreme
            # airborne foreshortening rather than kinking through the cuff.
            angle=np.arccos(np.clip(d[2],-1.,1.))
            if angle>.62 and R[2,2]<.994:
                lift=smooth(.006,.061,1.-R[2,2])
                turn=lift*(angle-(.62+.24*np.tanh((angle-.62)/.24)))
                R=R@_swing(np.r_[d[:2]*(np.sin(turn)/max(np.sin(angle),1.e-7)),np.cos(turn)])
                B[:]=R*bs
                d=R.T@U[:,2]
            # When the shin is almost horizontal, the shaft opens on a bias.
            # Leave its centre on the shin and ease the ring tilt separately.
            theta=np.arccos(np.clip(d[2],-1.,1.))
            rot=_swing(d)
            if theta>.815:
                beta=.815+.085*np.tanh((theta-.815)/.085)
                rot=_swing(np.r_[d[:2]*(np.sin(beta)/max(np.sin(theta),1.e-7)),np.cos(beta)])
                rot[:,2]=d
            M=rot*ks/bs[:,None]
            c.drive[j,:9]=((M-np.eye(3))/[2.,2.,4.]).ravel()
            w=c.drive[j-1]
            c.drive[j,9:12]=R.T@(K[:,:2]@np.array([w[3]-w[4],w[5]-w[6]]))/bs
    return c
