"""One continuous garment for the wide, planted stance in the rising closeup.
Coordinates in pelvis space. Along each leg, the outer contour and inseam
are paired before lofting elliptical cross sections. End rings are off lens.
"""
import numpy as np
from scipy.interpolate import CubicSpline
def trousers():
 # x,z at outer contour, x,z on inseam, depth, forward drape
 profile=np.array([
 [0,114, 0,-110,110,0],
 [63,112, 36,-114,107,1],
 [111,99, 70,-123,97,3],
 [137,65, 96,-131,89,7],
 [151,34, 117,-139,84,13],
 [171,6, 143,-149,81,22],
 [199,-11, 177,-164,80,31],
 [232,-31, 216,-181,78,44],
 [278,-57, 256,-202,74,58],
 [332,-95, 308,-233,69,76],
 [389,-146, 360,-267,63,96],
 [447,-195, 414,-312,57,115],
 [520,-263, 474,-368,52,136]])
 t=np.linspace(-12,12,337)[:,None]
 b=profile[::-1].copy();b[:,[0,2]]*=-1
 x,z,u,v,r,h=CubicSpline(np.arange(-12,13),np.vstack((b[:-1],profile)))(t).transpose(2,0,1)
 a=np.arange(112)[None,:]*(2*np.pi/112)
 q=.5+.5*np.cos(a)
 X=u+(x-u)*q
 Z=v+(z-v)*q
 Y=-h*(1-.16*np.tanh(X/80))-r*np.sin(a)*(1+.12*np.cos(a))
 # Shallow pull folds diffusing away from the two hip creases.
 A=np.abs(X)
 def ridge(d,w):return np.exp(-(d/w)**2)-.58*np.exp(-((d+w*1.24)/(w*1.08))**2)
 folds=(3.9*ridge(Z-10+.36*(A-102)+.0009*(A-102)**2,6.3)
       +2.2*ridge(Z-24+.20*(A-106),4.5)
       +3.2*ridge(Z+24-.46*(A-108),6)
       +1.9*ridge(Z+48-.24*(A-126),7))*np.exp(-((A-135)/52)**2)
 folds+=1.6*ridge(Z+60+.54*(A-212),9)*np.exp(-((A-220)/85)**2)
 Y-=folds*np.sin(a)*1.45
 Z+=folds*.61*np.cos(a)+np.tanh(X/115)*np.clip((A-68)*.066,0,15)
 X+=folds*.74*np.sign(X)*np.cos(a)
 p=np.stack([X,Y,Z],axis=-1)*.001
 n=-np.cross(np.gradient(p,axis=0),np.roll(p,-1,1)-np.roll(p,1,1))
 n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-10)
 assert n[len(t)//2,28,1]<-.9
 vv=np.zeros((X.size,12),'f')
 vv[:,:3]=p.reshape(-1,3);vv[:,3:6]=n.reshape(-1,3)
 vv[:,6:]=[41,0,.012,.011,.016,24]
 i=np.arange(X.size,dtype='i4').reshape(X.shape)
 j=np.roll(i,-1,1)
 faces=np.stack([i[:-1],i[1:],j[1:],i[:-1],j[1:],j[:-1]],axis=-1).reshape(-1,3)[:,::-1].copy()
 return vv,faces

def fit(chars):
 # Preserve original vertex order for all existing shape key offsets.
 out=dict(chars)
 for k in ('G_pelvis','G_Lthigh','G_Rthigh','G_Lshin','G_Rshin','G_Lboot','G_Rboot'):
  v,f=out[k];out[k]=(v,f[:0])
 out['G_denim22']=trousers()
 return out
