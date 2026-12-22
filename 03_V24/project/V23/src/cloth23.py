"""One joined waist, shared gusset and two adaptive leg tubes. Units: metres.
Like the V22 close-up the garment is built by lofting elliptical sections.
Here the hem is driven by the boot and the knee has a moving bisector."""
import numpy as np
from world import normals
def unit(x):
 return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-7)
def swing(a,b,axes):
 # Shortest arc transports both cross-section axes without axial spin.
 v=np.cross(a,b)
 if a@b<-.9998:
  axis=unit(np.cross(a,np.eye(3)[np.argmin(abs(a))]))
  return 2*(axes@axis)[:,None]*axis-axes
 return axes+np.cross(v,axes)+np.cross(v,np.cross(v,axes))/(1+a@b)
class Pants:
 def __init__(self):
  M=24;N=32
  self.phi=np.linspace(-np.pi/2,np.pi/2,M+1)
  a=np.arange(N)*np.pi*2/N-3*np.pi/4
  self.co=np.cos(a);self.si=np.sin(a)
  self.belt=np.array([[.096,.121,.084],[.068,.134,.094],[.045,.141,.101],[.034,.145,.104],[.026,.144,.104],[.013,.149,.108],[-.006,.154,.111],[-.024,.157,.111],[-.044,.159,.109]])
  self.leg=np.array([[.135,.086],[.167,.085],[.20,.081],[.245,.075],[.29,.070],[.332,.065],[.36,.062],[.38,.060],[.397,.057],[.41,.057],[.427,.055],[.438,.054],[.454,.053],[.468,.054],[.485,.053],[.507,.053],[.53,.052],[.56,.053],[.59,.054],[.63,.051],[.67,.046],[.70,.044],[.73,.039],[.755,.029],[.778,.021]])
  # Share the waist centre lines and the entire inner bridge across both sides.
  faces=[];self.slices=[]
  count=0
  for side in [-1,1]:
   def block(n,m):
    nonlocal count
    ret=np.arange(count,count+n*m,dtype='i4').reshape(n,m);count+=n*m;return ret
   upper=block(len(self.belt),M+1)
   if side==-1:first=upper
   else:upper[:,[0,-1]]=first[:,[0,-1]]
   bridge=block(1,N-M-1)[0]
   if side==-1:middle=bridge
   else:bridge=middle
   tube=block(4+len(self.leg),N)
   self.slices.append((upper,bridge,tube))
   def connect(q,wrap):
    a=q[:-1];b=q[1:];c=np.roll(b,-1,1);d=np.roll(a,-1,1)
    tri=np.stack((a,b,c,a,c,d),-1)
    if not wrap:tri=tri[:,:-1]
    tri=tri.reshape(-1,3)
    faces.append(tri if side==1 else tri[:,::-1])
   connect(upper,False)
   connect(np.vstack([np.r_[upper[-1],bridge],tube]),True)
  self.f=np.ascontiguousarray(np.vstack(faces))
  self.v=np.zeros((count,12),'f')
  self.v[:,6:]=[41.,0.,0.,0.,0.,24.]
  self.pos=np.zeros((count,3))
  self.v[:,3]=1.
  from scipy.sparse import coo_matrix,diags
  m=coo_matrix((np.ones(self.f.size),(self.f.ravel(),np.roll(self.f,1,1).ravel())),shape=(count,count)).tocsr()
  m=m+m.T
  self.relax=diags(1./np.maximum(1,np.ravel(m.sum(axis=1))))@m
  self.smooth=np.zeros((count,1))
  for up,br,leg in self.slices:
   self.smooth[up[-4:]]=np.linspace(.07,.55,4)[:,None,None]
   self.smooth[br]=.54
   self.smooth[leg[:8]]=.56
   self.smooth[leg[10:20]]=.32
  self.last=-1
 def shape(self,B):
  R=B[24,:3,:3].astype(float);origin=B[24,:3,3].astype(float)
  pts=(B[[31,32,33,40,41,42],:3,3].astype(float)-origin)@R
  axis=np.array([0.,0.,-1.])
  dirs=unit(pts[[1,4]]-pts[[0,3]])
  spread=np.linalg.norm(dirs[0]-dirs[1])*.5
  bend=np.clip(-dirs[:,1].mean(),-.45,.68)
  z,w,d=self.belt.T
  angle=self.phi
  c,s=np.cos(angle),np.sin(angle)
  stretch=np.linalg.norm(pts[[1,4]]-pts[[0,3]],axis=1)/.438
  for i,sign in enumerate((-1,1)):
   up,br,leg=self.slices[i]
   H,K,A=pts[i*3:i*3+3]
   D=dirs[i];E=unit(A-K)
   X,Y=swing(axis,D,np.array([[sign,0.,0.],[0.,1.,0.]]))
   waist=self.pos[up]
   u=np.linspace(0,1,len(up))[:,None]
   waist[:,:,0]=sign*w[:,None]*c
   waist[:,:,1]=.003+d[:,None]*s-.017*bend*u**2
   waist[:,:,2]=z[:,None]+u**2*(.052*spread*c**2-.027*s**4)
   # Shallow asymmetric folds under the shirt and diagonally under tension.
   wave=.0036*np.sin(12*u+3*s+sign*.4)*np.sin(u*3.14)*c
   waist[:,:,0]+=sign*wave*c;waist[:,:,1]+=wave*s
   self.pos[up]=waist
   v=np.linspace(1,-1,len(br)+2)[1:-1]
   self.pos[br]=np.stack((0*v,.003+.109*v-.017*bend,-.071-(.047-.016*spread)*(1-v*v)),1)
   start=self.pos[np.r_[up[-1],br]]
   path=self.leg[:,0];radius=self.leg[:,1,None]
   radial=self.co[:,None]*X+self.si[:,None]*Y
   knee=unit(D+E)
   U,V=swing(D,E,np.array([X,Y]))
   lower=self.co[:,None]*U+self.si[:,None]*V
   offset=path-.438
   # Interpolate directions, soften sharp inside bends and maintain kneecap volume.
   t=np.clip(.5+offset[:,None]/.146,0,1);t=t*t*(3-2*t)
   ring=unit(radial[None,:,:]*(1-t[:,:,None])+lower[None,:,:]*t[:,:,None])
   centers=K+np.minimum(offset[:,None],0)*D*stretch[i]+np.maximum(offset[:,None],0)*E*(np.linalg.norm(A-K)/.431)
   flex=np.sqrt(max(0.,(1-D@E)*.5))
   centers+=(D-E)*np.exp(-(offset[:,None]/.048)**2)*.009*flex
   r=radius+.0021*np.sin(path[:,None]*157.+self.si*3.2+sign*.62)*np.exp(-((offset[:,None]+.022)/.069)**2)
   r+=.0016*np.sin(path[:,None]*71.+self.co*2.7)*np.exp(-((offset[:,None]+.265)/.081)**2)
   tube=centers[:,None,:]+ring*r[:,:,None]
   # Hermite panels from the pelvis to the moving upper leg.
   t=np.array([.16,.35,.56,.79])[:,None,None]
   tangent=unit(.64*D+.36*axis)*np.clip(np.linalg.norm(tube[0]-start,axis=1)[:,None],.026,.17)
   join=start+(tube[0]-start)*(3-2*t)*t*t+t*(1-t)*((1-t)*tangent-t*.091*D)
   join+=.003*np.sin(t*13+self.si[None,:,None]*2.8)*np.sin(t*np.pi)*radial
   self.pos[leg]=np.concatenate((join,tube))
  p=self.pos.copy()
  for _ in range(7):p+=self.smooth*(self.relax@p-p)
  # Preserve thigh volume at the root, particularly on the foreshortened kick.
  for i,(up,br,leg) in enumerate(self.slices):
   ids=np.concatenate((up[-4:,3:-3].ravel(),leg[:7].ravel()))
   H,K=pts[3*i:3*i+2];D=dirs[i]
   s=(p[ids]-H)@D
   ax=H+np.maximum(s,0)[:,None]*D
   delta=p[ids]-ax
   amount=np.maximum(0,.086-np.linalg.norm(delta,axis=1))*np.clip((s+.04)/.09,0,1)
   p[ids]+=unit(delta)*amount[:,None]
  for _ in range(2):p+=.69*self.smooth*(self.relax@p-p)
  return p
 def update(self,B,prev,index):
  if index!=self.last:
   self.last=index
   self.past=self.shape(prev) if prev[24,3,3] else self.shape(B)
  p=self.shape(B)
  self.v[:,:3]=p
  self.v[:,3:6]=normals(self.v[:,:3],self.f)
  self.v[:,8:11]=self.past
  return self.v
def hide_old(chars):
 ch=dict(chars)
 for k in ['G_pelvis','G_Rthigh','G_Lthigh','G_Rshin','G_Lshin']:
  v,f=ch[k];ch[k]=(v,f[:0])
 return ch
