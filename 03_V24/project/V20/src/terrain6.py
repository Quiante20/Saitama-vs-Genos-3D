"""Geometry queries shared by animation, contact bake and QA."""
from rig import *
from scipy.spatial import cKDTree
from functools import lru_cache
class Bed:
    def __init__(self):
        p,f=load('bed')
        xy=p[f,:3].mean(1)
        sel=(np.abs(xy[:,0])<12)&(xy[:,1]>-14)&(xy[:,1]<33)
        self.t=p[f[sel],:3].astype(float)
        self.tree=cKDTree(xy[sel,:2])
    def z(self,pt,k=10):
        Q=pt[:,:2]
        _,j=self.tree.query(Q,k=k)
        w=self.t[j]
        a=w[:,:,0];b=w[:,:,1]-a;c=w[:,:,2]-a;p=Q[:,None,:]-a[:,:,:2]
        def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
        det=cross(b,c)
        u=cross(p,c)/det;v=cross(b,p)/det
        mask=(u>=-1.e-6)&(v>=-1.e-6)&(u+v<=1.000001)
        miss=~mask.any(1)
        if miss.any() and k>=256:raise RuntimeError('outside mesh',pt[miss][0])
        y=a[:,:,2]+u*b[:,:,2]+v*c[:,:,2]
        h=y[np.arange(len(y)),np.argmax(mask,axis=1)]
        if miss.any():h[miss]=self.z(pt[miss],k*6)
        return h
@lru_cache(None)
def boot(bone):
    v=actors()[bone][0]
    return v[v[:,2]<-.054,:3].astype(float)

@lru_cache(None)
def terrain():return Bed()
@lru_cache(8000)
def pad(tag,x,y,yaw,pitch):
    M=Rz(yaw)@Rx(pitch)
    v=boot(tag)@M.T+V(x,y,0.)
    return float(np.max(terrain().z(v)-v[:,2]))+.0011
def touch(who,side,where,yaw,pitch=.0,lift=.0):
    name=who.name+('Lboot' if side==1 else 'Rboot')
    x,y=where[:2]
    z=pad(name,x,y,yaw,pitch)
    return V(x,y,z+lift),Rz(yaw)@Rx(pitch)
def plant(h,side,where,yaw,pitch=.0,lift=.0):
    h.absL[side]=touch(h,side,where,yaw,pitch,lift)
