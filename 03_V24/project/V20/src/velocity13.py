"""Project previous joint positions through the current camera, staying inside one cut."""
from world import *
from scipy.spatial.transform import Rotation
class Motion:
    def __init__(self):
        with np.load(cache/'take13.npz') as d:
            p=d['p']; q=d['q'];on=d['on']
            self.cuts=d['cuts']//2
        self.centres=p[:,[2,24],:].copy()
        self.enabled=on[:,[2,24]]
        self.wakes=np.zeros((2,52,4),'f')
        idx=np.arange(len(p))
        self.tracks=np.zeros((len(p),6,3),'f')
        for num,base in enumerate([27,36,33,42,5,14]):
            isfoot=num in (2,3)
            ii=base if isfoot else base+on[:,base:base+3].argmax(1)
            Q=q[idx,ii]
            T=Rotation.from_quat(Q[:,[1,2,3,0]])
            self.tracks[:,num]=p[idx,ii]+T.apply([.0,-.131,-.051] if isfoot else [.0,.0,-.096])
        self.buff=np.zeros((18,4),'f')
    def get(self,c):
        planar={428:(0,1),486:(2,3),549:(1,),570:(1,),582:(1,),604:(1,0),633:(0,1),650:(0,1),663:(0,1),
            815:(3,),840:(3,),886:(3,),1136:(4,),1529:(1,),1652:(0,1),1829:(0,1),1922:(0,4),1929:(0,4),
            1969:(0,4),2020:(0,4),2058:(0,),2106:(1,),2148:(0,),2178:(0,1),2260:(0,1),2312:(1,),
            2713:(1,),2788:(2,3),2816:(5,),3256:(0,),3262:(4,),4566:(4,),4609:(3,),4895:(4,)}
        self.buff.fill(0.)
        track=planar.get(c.key)
        if not track:return self.buff
        a=np.searchsorted(self.cuts,c.f+.5,'right')
        first=self.cuts[a-1];end=self.cuts[a]-1
        # Trail length and velocity are in world metres, independent of camera rotation.
        stride=.33 if c.key in (1922,1929,1969,4895) else .58 if c.key in (4609,2178,2260) else .853
        t=np.clip(c.f-np.arange(9)*stride,first,end+.49)*2.
        f0=t.astype(int);f1=np.minimum(f0+1,end*2+1)
        for i,num in enumerate(track):
            v=self.tracks[:,num]
            path=v[f0]+(t-f0)[:,None]*(v[f1]-v[f0])
            dist=np.linalg.norm(path[1:]-path[:-1],axis=1)
            strength=smooth(.029,.168,dist/stride)*smooth(.0,2.241,c.f-first)
            if not np.max(strength)>.01:continue
            h=self.buff[9*i:9*i+9]
            h[:,:3]=path
            h[:-1,3]=strength
        return self.buff
    def contrail(self,c):
        seq=self.wakes;seq.fill(0.)
        t=c.f;first=self.cuts[np.searchsorted(self.cuts,t+.5,'right')-1]
        f=np.arange(52).astype(float)
        if c.key==750:
            from pursuit9 import aerial
            a=np.maximum(t-.763*np.arange(52),744.)
            seq[1,:,:3]=aerial(a)
            seq[1,:,3]=1.
            return seq
        if c.key==1969:
            from seventh import skyS,skyG
            for i,path in enumerate((skyS,skyG)):
                x,y,z=path(np.maximum(t-f*.421,1961.)).T
                seq[i,:,:3]=c.E+np.c_[(x-320.)*z*36./640./c.mm,(180.-y)*z*36./640./c.mm,-z]@c.B.T
                seq[i,:,3]=1.
            return seq
        t0=np.maximum(t-f*({1922:.107,1929:.41,1969:.59,2020:.213}.get(c.key,.41)),first)
        h=(t0*2).astype(int);d=(t0*2-h)[:,None,None]
        high=min(self.cuts[np.searchsorted(self.cuts,t+.5,'right')]*2-1,2*nframes-1)
        P=self.centres[h].copy()+d*(self.centres[np.minimum(h+1,high)]-self.centres[h])
        if c.key in (1929,1922):
            P[:,:,2]=np.maximum(.115,P[:,:,2]-.713)
        elif c.key==1969:P[:,:,2]+=.073
        if c.key==2020:P[:,:,2]+=.113
        seq[:,:,:3]=P.transpose(1,0,2)
        seq[:,:,3]=self.enabled[h].T*(t0-first>.01)[None,:]
        return seq
