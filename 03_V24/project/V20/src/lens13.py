"""Half-frame camera rig. Segmented quaternion filter, with independent tracks at the insert."""
import numpy as np
from pathlib import Path
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation
folder=Path(__file__).resolve().parents[1]/'work'

def build():
    with np.load(folder/'raw13.npz') as d:
        data={k:d[k] for k in d.files}
    p,q,F,cuts=[data[k] for k in ('p','q','f','cuts')]
    smooth=np.asarray(sorted((set(cuts)-{364})|{884}),int)
    def blur(x,s):
        return gaussian_filter1d(x,s,axis=0,mode='nearest',truncate=3.3)
    for a,b in zip(smooth,smooth[1:]):
        dt=np.arange(a,b)/2.
        # Suppress subframe jitter. Blend a broader kernel only around discontinuities.
        sigma=.69 if a//2 in (428,442,2519,2178,4895,840,3172,1829,1902,4609,4611) else .92
        if a//2 in (1922,1929,2020,2069,2788,3855,2148,4701,4775):sigma=.72
        if a//2 in (106,0,72,750):sigma=.47
        alt=np.zeros(len(dt))
        for key,tau,w in [(437.5,2.2,.95),(691.,3.21,1.),(621.,3.8,.46)]:
            alt+=w*np.exp(-((dt-key)/tau)**2)
        def motion(x):
            z=blur(x,sigma)
            return z+(blur(x,2.21)-z)*alt[:,None]
        orient=motion(q[a:b,-1])
        orient/=np.linalg.norm(orient,axis=1)[:,None]
        Q=Rotation.from_quat(q[a:b,-1][:,[1,2,3,0]]).as_matrix()
        B=Rotation.from_quat(orient[:,[1,2,3,0]]).as_matrix()
        # Smooth target and logarithmic focus distance independently. This
        # avoids a change of perspective in a fast track around a face.
        v=F[a:b,1:2]
        target=motion(p[a:b,-1]-v*Q[:,:,2])
        d=np.exp(motion(np.log(v)))
        p[a:b,-1]=target+d*B[:,:,2]
        q[a:b,-1]=orient
        F[a:b,1]=d[:,0]
        F[a:b,0]=np.exp(motion(np.log(F[a:b,0:1])))[:,0]
    np.savez(folder/'take13.npz',**data)
    np.savez(folder/'cam13.npz',p=p[:,-1],q=q[:,-1],f=F,cuts=smooth)
    # Shared temporal tessellation of the cape. Limit Hermite tangents
    # where a panel changes direction, so the edge cannot overshoot at contact.
    silk=np.load(folder/'cape4.npy')
    # V14 over-shoulder shot. Gravity draws the hem down as the gust subsides.
    s=silk[1454:1529]
    tt=np.arange(len(s))[:,None,None]
    r=np.linspace(0.,1.,33)[None,:,None]
    wave=np.sin(.089*tt+3.7*r+np.linspace(-1.,1.,33)[None,None,:])
    s[:,:,:,2]-=(.357+.028*wave)*r**1.62
    s[:,:,:,1]*=1.-r*(.394+.037*wave)
    s[:,:,:,0]+=(.18+.041*wave)*r**1.32
    out=np.empty((len(p),33,33,3),'f')
    for a,b in zip(cuts//2,cuts[1:]//2):
        strip=silk[a:b]
        out[2*a:2*b:2]=strip
        delta=np.diff(strip,axis=0)
        slope=np.zeros_like(strip)
        slope[1:-1]=np.where(delta[1:]*delta[:-1]>0.,np.sign(delta[1:])*np.minimum(abs(delta[1:]),abs(delta[:-1])),0.)
        if a in (486,2178,4895,2713):slope.fill(0.)
        out[2*a+1:2*b-1:2]=.5*(strip[1:]+strip[:-1])+.125*(slope[:-1]-slope[1:])
        out[2*b-1]=strip[-1]
    np.save(folder/'silk13.npy',out)
    print('camera and cloth',len(out),len(smooth)-1,'segments')
class Travel:
    def __init__(self):
        with np.load(folder/'cam13.npz') as d:
            self.p=d['p'];self.f=d['f'];self.c=set(d['cuts'])
            self.b=Rotation.from_quat(d['q'][:,[1,2,3,0]]).as_matrix()
    def set(self,c,u):
        k=int(u);a=u-k
        j=k if k+1 in self.c else k+1
        c.E=self.p[k]*(1.-a)+self.p[j]*a
        c.mm,c.focus=self.f[k,:2]*(1.-a)+self.f[j,:2]*a
        axes=self.b[k]*(1.-a)+self.b[j]*a
        c.B=axes@(.5*(3.*np.eye(3)-axes.T@axes))
if __name__=='__main__':build()
