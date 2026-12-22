"""Background and ballistic fragments. Recycled point sources fire only on their shot."""
from assets import *
@lru_cache(None)
def city():
    rng=np.random.default_rng(940);ms=[]
    def box(p,dim,l):
        q=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]],float)*np.array(dim)+p
        face=np.array([[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])
        V=q[face].reshape(-1,3);F=(np.arange(6)[:,None]*4+np.array([[0,1,2,0,2,3]])).reshape(-1,3)
        ms.append(mesh(V,F,3,l))
    for x in [-20.,-13.,-6.,1.,9.,16.]:
        y=rng.uniform(7.,13.); height=int(rng.integers(4,13))
        box([x,y,height],[3.,3.,height],.9)
        for i in range(height):
            box([x,y-3.07,i*2.],[3.12,.16,.078],1.36)
            for j in range(5):
                box([x-2.46+j*1.23,y-3.06,i*2.+1.],[.468,.09,.62],rng.uniform(.04,.48))
        box([x-1.,y,2.*height+.53],[1.21,1.4,.72],1.14)
    return combine(ms)
def grains():
    rng=np.random.default_rng(63);ms=[]
    for k in range(4):
        v,f=load('chip'+str(k))
        count=167
        u=lambda x,y:rng.uniform(x,y,(count,1))
        P=np.repeat(v[None],count,axis=0)
        P[:,:,:3]*=(.012+.098*rng.uniform(0.,1.,(count,1,1))**3)
        P[:,:,7]=u(.38,1.33)
        V=np.column_stack([P.reshape(-1,8),np.repeat(np.column_stack([u(-1,1),u(0.,1.),u(0.,1.)]),len(v),axis=0),np.full(count*len(v),-2.)])
        F=f[None,:,:]+np.arange(count)[:,None,None]*len(v)
        ms.append((V.astype('f'),F.reshape(-1,3).astype('i')))
    return combine(ms)
def emitter(f):
    # first frame, last frame, centre, strength
    for start,end,x,y,z,mag in [(75,151,-.18,0,.13,.39),(386,446,-1.,.0,.23,1.47),(486,536,0.,.1,.041,.73),(751,815,-.2,.0,.03,1.1),(911,1081,-.11,0.,.1,1.48),(1138,1340,1.,.0,.3,2.72),(1684,1787,0.,0.,.061,.79),(1870,1902,.0,1.1,.11,.937),(2041,2090,0.,0.,.01,1.62),(2149,2312,.0,.0,.01,1.38),(2797,2824,0.,0.,.04,.527),(2965,3027,-1.,0.,0.,1.73),(3262,3315,-4.,0.,.03,1.183),(4925,4950,.14,.0,.033,.377),(4950,5093,.0,.0,.0,2.13)]:
        if start<=f<end:
            dt=(f-start)/30.
            if start==911:dt*=.35
            if start==4950:dt=.251+.415*dt
            return (x,y,z,mag),dt
    return (0.,0.,0.,0.),0.

def fault():
    rng=np.random.default_rng(1227);ms=[]
    for ring,N in enumerate((13,19,23,29)):
        for j in range(N):
            a=(j+rng.uniform(-.16,.16))*2*np.pi/N
            seed=rng.uniform(0.,1.);h=.76+rng.random()*.67
            tang=(1.42+1.44*ring)*np.pi/N
            q=np.array([[-.925,-.53],[-.582,-1.],[.895,-.891],[.781,.741],[-.914,.961]])
            q+=rng.uniform(-.16,.16,q.shape)
            q[:,1]*=tang
            top=np.c_[q,rng.uniform(-.105,.135,5)]
            low=top*rng.uniform(.84,1.12,(5,3))-[0.,0.,h]
            P=np.vstack((top,low))
            faces=[[0,1,2],[0,2,3],[0,3,4],[5,7,6],[5,8,7],[5,9,8]]
            for k in range(5):
                m=(k+1)%5
                faces+=[[k,k+5,m],[m,k+5,m+5]]
            P=P[np.array(faces).ravel()]
            v,t=mesh(P,np.arange(len(P)).reshape(-1,3),2,rng.uniform(.49,1.31))
            v=np.column_stack((v,np.tile([a,ring,seed,-3.],(len(v),1)))).astype('f')
            ms.append((v,t))
    return combine(ms)
