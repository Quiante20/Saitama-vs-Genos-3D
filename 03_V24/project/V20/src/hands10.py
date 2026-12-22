"""Fists for the action cut, plus directed arm solutions.
Measurements under work/hands10 are from the user's Body_17 271-330 cycle.
Local -Z is wrist to fingers, +Y is the palm normal, so the thumb lies on
-X for the left hand and +X for the right. All distances here are millimetres
until emit(), the conversion into the film rig.
"""
from functools import lru_cache
import numpy as np
from world import normals, norm, grid, cache
from rig import V, X, Y, ramp, sin, pi, tr, armik, axis, mix, track
from assets import make, mesh, spec, idx, linear, combine, bones
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial.transform import Rotation

@lru_cache(None)
def source17():
    with np.load(cache/'hands10'/'fist17.npz') as data:
        return tuple(data[k].copy() for k in ('digits','points','quads'))

def emit(key,p,t,material,tint=1.):
    return make(mesh(p*.001,np.ascontiguousarray(t,'i'),idx(material),spec[material][2]),linear(material)*tint,bones.index(key))

def glove(key,s,closed):
    # Source angular skin with a softly padded back, no nail materials.
    _,v,quads=source17()
    p=v[2 if closed else 0].astype(float)
    f=quads[:,[0,1,2,0,2,3]].reshape(-1,3).copy()
    p=p*np.array([s*1.32,1.285,1.174 if closed else 1.066])
    if s<0:f=f[:,::-1]
    u=np.clip((-p[:,2]+4.)/59.,0.,1.)
    p[:,0]+=s*2.76*u
    p[:,1]-=u*(15.65 if closed else 3.9)
    # A regular wrist section, disappearing underneath the bracer.
    r=np.hypot(p[:,0],p[:,1])
    p[:,:2]*=(u+(1.-u)*33./np.maximum(5.,r))[:,None]
    n=normals(p,f)
    skin=np.maximum(.0,-n[:,1])
    pad=1.06+2.79*skin*np.exp(-((p[:,2]+71.)/45.)**2)
    pad+=1.96*skin*np.exp(-((p[:,2]+105.)/19.)**2)
    p+=n*pad[:,None]
    p[:,1]-=.84*np.sin(.217*p[:,2])*skin*np.exp(-((p[:,2]+20.)/20.)**2)
    tone=.855+.12*skin+.09*np.exp(-((p[:,2]+106.)/35.)**2)
    return emit(key,p,f,'Glove',tone[:,None])

def strip(key,p0,p1,ux,profile,col,r=1.,fac=1.,exponent=.56,N=12):
    z=norm(p1-p0)
    y=norm(np.cross(z,ux));x=np.cross(y,z)
    phi=np.arange(N)*(2.*pi/N)
    u=np.cos(phi);v=np.sin(phi)
    u=np.sign(u)*np.abs(u)**exponent
    v=np.sign(v)*np.abs(v)**exponent
    cross=(u[:,None]*x+v[:,None]*y*fac)*r
    arrays=np.concatenate([p0+(p1-p0)*t+radius*cross for t,radius in profile])
    return emit(key,arrays,grid(len(profile),N,loop=True),col)

@lru_cache(None)
def joints(frame,j,s):
    q=source17()[0][frame,j].astype(float)
    if j==4:
        # Thumb stays in opposition, sitting outside the PIP armour.
        p=q*np.array([1.29,1.17,1.19])
        a=ramp(8.,28.,frame)
        p[1:,1]+=a*V(-4.,.8,1.)
        p[1:,0]-=a*V(5.,5.,.0)
        p[3,0]+=a*12.
        p[2:,2]-=a*V(5.,5.)
    else:
        x=(j-1.5)*25.
        p=(q-q[0])*V(1.,1.10,1.10)
        p+=V(x,-7.7+.646*q[0,1],q[0,2]*1.24+1.5*j)
        p[:,0]+=np.array([0.,1.,1.5,2.])*x/27.*(1.-ramp(9.,23.,frame))
    p[:,0]*=s
    return p

@lru_cache(None)
def digit(key,j,frame):
    s=1 if key[2]=='L' else -1
    p=joints(frame,j,s)
    r=[11.9,12.13,11.78,10.75,14.4][j]
    pieces=[]
    for step,(a,b) in enumerate(zip(p,p[1:])):
        z=norm(b-a)
        x=X if j!=4 else Y
        rad=r*[1.,.962,.881][step]
            # Recessed black rotary joints, bevelled phalanges and a thin inlay.
        pieces.append(strip(key,a-z*.86*rad,a+z*.87*rad,x,[(0,.01),(.06,.47),(.24,.811),(.5,.918),(.76,.811),(.94,.47),(1,.01)],'Carbon',rad,exponent=.90))
        tip=step==2
        e=b if not tip else b+z*rad*.5
        pieces.append(strip(key,a,e,x,[(.027,.643),(.086,.87),(.15,.957),(.236,.97),(.78,.934),(.879,.892),(.95,.669 if tip else .733),(.99,.26 if tip else .65),(1,.01)],'Plate',rad,.992))
        pieces.append(strip(key,a,e,x,[(.135,.93),(.147,.973),(.195,.974),(.213,.948)],'Gold' if j==4 else 'Fire',rad))
        pieces.append(strip(key,a,e,x,[(.76,.931),(.778,.948),(.82,.939),(.835,.9)],'Trim',rad))
    return combine(pieces)

def metal(key,base,closed):
    # Keep the palm body, dorsal dial and emitter. Replace all finger joints.
    v,t=base;t=t.reshape(-1,3)
    A=coo_matrix((np.ones(t.size),(t.ravel(),np.roll(t,-1,1).ravel())),shape=(len(v),len(v)))
    count,groups=connected_components(A,directed=False)
    assert count==(58 if closed else 59)
    take=np.isin(groups,[0,19,53,57,58])
    k=np.cumsum(take)-1
    core=v[take].copy()
    core[groups[take]==0,2]*=.956
    body=core,np.ascontiguousarray(k[t[take[t].all(1)]],'i')
    return combine([body]+[digit(key,j,30 if closed else 0) for j in range(5)])

def motion(v,sgn):
    key='G_'+('L' if sgn>0 else 'R')+'open'
    ends=[len(digit(key,j,0)[0]) for j in range(5)]
    cursor=len(v)-sum(ends)
    assert cursor>0
    changes={}
    for j,name in enumerate(('Index','Middle','Ring','Little','Thumb')):
        n=ends[j]
        poses=[(' Hook',14),(' Clench',30)] if j<4 else [(' wrap',30),(' prep',14)]
        for suffix,k in poses:
            dv=np.zeros_like(v[:,:3])
            dv[cursor:cursor+n]=digit(key,j,k)[0][:,:3]-v[cursor:cursor+n,:3]
            changes[name+suffix]=dv
        cursor+=n
    assert cursor==len(v)
    return changes

def sculpt(parts):
    for s,side in ((1,'L'),(-1,'R')):
        for mode in ('open','hand'):
            key='S_'+side+mode
            parts[key]=glove(key,s,mode=='hand')
            key='G_'+side+mode
            parts[key]=metal(key,parts[key],mode=='hand')
        # Pointing uses the old extended index. Match its parity to the glove.
        key='S_'+side+'point'
        v,t=parts[key]
        v=v.copy();v[:,[0,3]]*=-1.
        parts[key]=v,np.ascontiguousarray(t[:,::-1])
    return parts

def rotation(forward,palm):
    z=-norm(forward)
    x=norm(np.cross(palm,z))
    return np.stack([x,np.cross(z,x),z],axis=1)

def put(c,j,w,guide,forward,palm,size=1.,elbow=None):
    k=next(i for i in (j+2,j+3,j+4) if c.bones[i,3,3]>.5)
    a=c.bones[j,:3,3].astype(float)
    if elbow is None:elbow,w=armik(a,w,guide,.316,.283)
    R=rotation(forward,palm)
    # Clamp wrist extension before deriving the hand transform.
    fwd=norm(w-elbow)
    turn=np.arccos(np.clip(fwd@(-R[:,2]),-1.,1.))
    if turn>.813:
        R=Rotation.from_rotvec(norm(np.cross(-R[:,2],fwd))*(turn-.813)).as_matrix()@R
    e=norm(elbow-a);ax=norm(np.cross(e,fwd))
    # Conservative roll about the elbow avoids the pole discontinuity on
    # transversely folded forearms.
    upper=axis(a,elbow,ax)
    lower=axis(elbow,w,ax)
    if j in (3,12):
        upper=axis(a,elbow,X)
    c.bones[j]=tr(a,upper@np.diag([1.,1.,np.linalg.norm(a-elbow)/.316]))
    c.bones[j+1]=tr(elbow,lower@np.diag([1.,1.,np.linalg.norm(w-elbow)/.283]))
    c.bones[k]=tr(w,R*size)
    return k

def curl(c,k,weights,thumb):
    d=c.drive[k]
    d[:10]=0.
    for j,t in enumerate(weights):
        d[j*2]=1.-abs(2*t-1.)
        d[j*2+1]=max(.0,2*t-1.)
    d[8]=max(.0,2*thumb-1.)
    d[9]=1.-abs(2*thumb-1.)

def pose(c):
    f,i=c.f,c.key
    if i==0:
        # The palm turns upwards only *after* crossing his shirt. Tighten
        # from the little finger to the index, then latch across the PIPs.
        b=ramp(24.,31.,f)
        w=track(f,(0.,.344,-.112,.902),(12.,.345,-.149,.926),(16.,.225,-.303,1.093),
                (21.,.066,-.343,1.195),(24.,.059,-.343,1.217),(29.,.141,-.345,1.195),
                (38.,.142,-.345,1.189),(43.,.192,-.308,1.185),(47.,.273,-.111,1.195),(53.,.319,.131,1.156),(72.,.323,.133,1.16))
        direction=track(f,(0.,.018,-.123,-.864),(12.,-.53,-.33,-.719),(19.,-.854,-.181,-.059),(24.,-.974,-.118,.226),(30.,-.456,-.888,.251),(38.,-.42,-.893,.277),(43.,-.042,-.839,.663),(47.,.51,-.634,.499),(53.,.743,.435,.433))
        palm=track(f,(0.,-.935,.285,.112),(16.,-.211,.956,.071),(23.,-.22,.973,.01),(30.,.146,.25,.957),(39.,.073,.315,.933),(47.,-.225,.331,.912),(53.,-.152,.583,.898))
        pole=V(1.,.5,-.45)
        sh=c.bones[34,:3,3].astype(float)
        e,_=armik(sh,w,pole,.316,.283)
        arc=track(f,(38.,.135,-.191,-.217),(42.,.104,-.132,-.267),
                  (45.,.064,-.017,-.298),(48.,-.031,.143,-.281),(53.,-.055,.248,-.212))
        swing=track(f,(38.,-.232,-.141,.069),(42.,-.161,-.202,.128),(45.,-.074,-.226,.141),
                    (48.,.158,-.074,.131),(51.,.161,.127,.071),(55.,.156,.232,.035))
        t=ramp(38.,43.,f)
        e=sh+.316*norm(mix(e-sh,arc,t))
        w=e+.283*norm(mix(w-e,swing,t))
        k=put(c,34,w,pole,direction,palm,elbow=e)
        start=ramp(6.,15.,f)
        t=[.23*(1.-start)+(.194+.041*j)*ramp(24.-j*.33,30.-j*.4,f)+(.806-.041*j)*ramp(37.-.31*j,43.-.32*j,f) for j in range(4)]
        curl(c,k,t,.21*(1.-start)+.15*b+.85*ramp(39.,45.,f))
    elif i in (106,182):
        # Lower the rear elbow and swing it well behind the ribcage. The
        # knuckles and forearm now share an axis toward screen right.
        a=ramp(106.,179.,f)
        p=c.bones[34,:3,3].astype(float)
        put(c,34,p+V(.173+.023*a,.293,-.281+.004*a),V(-.611,.291,-1.),V(.956,.04,.33),V(-.19,.96,.142))
        x=c.bones[25,:3,3].astype(float)
        put(c,25,x+V(-.491-.031*a,-.198,-.279),V(-1.,.15,-.051),V(-.821,-.169,-.46),V(.0,.021,-1.))
        if i==106:
            # Hold the head crop through the end of the rising tilt.
            c.E[2]-=.111*ramp(134.,169.,f)
    elif i==4187:
        # Upper arm cups the opposite glove. Keep the two gauntlets in
        # separate depth layers, and settle both wrists toward the back.
        M=c.bones[1]
        O=M[:3,3].astype(float);B=norm(M[:3,:3].astype(float).T).T
        def local(p):return O+B@p
        a=.003*sin(f*.118)
        c.E+=c.B@V(-.054,.061,.041)
        c.bones[3,:3,3]-=B[:,1]*.034
        c.bones[12,:3,3]+=B@V(.032,-.081,.0)
        put(c,3,local(V(.056,-.171,-.376+a)),None,B@V(.81,.579,-.027),B@V(-.41,.893,-.14),V(.867,.557,.961),local(V(-.187,-.244,-.451+a)))
        put(c,12,local(V(-.054,-.129,-.465+a)),None,B@V(-.843,.341,.173),B@V(.28,.911,-.13),V(.774,.661,.893),local(V(.217,-.226,-.518+a)))
    elif i in (4520,4566):
        # One near palm slips in front of the lens. The rear fingers form
        # a staggered loose crescent and retain air between the joints.
        q=ramp(4520.,4529.,f)
        r=ramp(4525.,4537.,f)
        s=ramp(4533.,4565.,f)
        retreat=ramp(4565.,4570.,f)
        w=V(.099-.012*q+.006*s-.012*retreat,-.235-.032*q+.052*retreat,1.157+.131*q+.004*s+.007*retreat)
        k=put(c,34,w,V(.633,.02,-.79),V(-.81,-.525,.121),V(-.46,.689,-.72),1.116)
        curl(c,k,[.22+.056*q,.267+.057*q,.301+.083*q,.371+.085*q],.331)
        w=V(-.09+.08*r-.033*retreat,-.447-.042*r+.03*retreat,1.109+.106*q+.025*r+.022*retreat)
        k=put(c,25,w,V(-.511,-.023,-.611),V(.630,-.804,.533),V(.28,.595,-.654),1.38)
        curl(c,k,[.144+.03*r,.071+.042*r,.146+.04*r,.196+.09*r],.32)
    return c
