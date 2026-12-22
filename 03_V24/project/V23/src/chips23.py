"""Broken canyon stone on independent ballistics in shot 30."""
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.spatial import ConvexHull
from world import norm
class Chips:
 def __init__(self):
  rng=np.random.default_rng(23999);N=43
  self.anchor=np.column_stack((rng.choice([-1.,1.],N)*rng.uniform(.36,1.29,N),rng.uniform(-.89,.88,N),-rng.uniform(1.4,3.5,N)))
  self.anchor[0]=[-.769,.047,-1.75]
  self.anchor[1]=[-.55,-.425,-1.34]
  self.vel=rng.uniform([-.14,.31,-.3],[.2,.87,.18],(N,3))
  self.spin=rng.uniform(-2.4,2.4,(N,3));mesh=[];self.ids=[]
  for j in range(N):
   pts=norm(rng.normal(size=(12,3)))*rng.uniform(.84,1.13,(12,1))
   faces=ConvexHull(pts).simplices
   m=pts[faces]
   flip=(np.cross(m[:,1]-m[:,0],m[:,2]-m[:,0])*m[:,0]).sum(1)<0
   m[flip]=m[flip,::-1]
   size=[.124,.052][j] if j<2 else rng.uniform(.009,.061)
   mesh.append(m*size*rng.uniform(.66,1.21,3))
   self.ids.extend([j]*len(m))
  self.geom=np.concatenate(mesh)
  self.v=np.zeros((self.geom.size//3,12),'f');self.f=np.arange(len(self.v),dtype='i4').reshape(-1,3)
  self.v[:,6]=2;self.v[:,7]=rng.uniform(.49,.95,len(self.geom)).repeat(3);self.v[:,11]=-1.
  self.v[:,8:11]=.38
 def update(self,cam,axes,focal,f):
  t=(f-999.)/30.
  p=self.anchor.copy()
  p[:,:2]*=-p[:,2:]*20.25/focal
  p+=self.vel*t;p[:,1]-=.39*t*t
  m=self.geom@Rotation.from_rotvec(self.spin*t).as_matrix()[self.ids]+p[self.ids,None]
  m=m@axes.T+cam
  self.v[:,:3]=m.reshape(-1,3)
  self.v[:,3:6]=norm(np.cross(m[:,1]-m[:,0],m[:,2]-m[:,0])).repeat(3,0)
  return self.v
