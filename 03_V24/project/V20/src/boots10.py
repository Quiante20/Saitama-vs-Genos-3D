"""One tapered leather upper from welt to knee. Drive from the two adjoining bones."""
from world import mesh,grid,smooth,combine
import numpy as np
from scipy.interpolate import PchipInterpolator

def shoes(parts):
    from assets import idx,bones,spec,make,linear
    def hull(profile,kind,side):
        a=np.arange(64);phi=a*np.pi/32.;cs=np.cos(phi);sn=np.sin(phi)
        prof=np.array(profile)
        rings=np.unique(np.r_[np.linspace(prof[0,0],prof[-1,0],7 if kind=='Crimson' else 73),prof[:,0]])
        w,fore,aft=PchipInterpolator(prof[:,0],prof[:,1:])(rings).T
        z=rings[:,None]+0*phi
        fl=1.-smooth(-55.,21.,z)
        def curve(k,b):return np.sign(k)*abs(k)**b
        x=curve(cs,1.-.23*fl)*w[:,None]*(1.-.073*fl*sn)
        y=(aft-fore)[:,None]*.5+(aft+fore)[:,None]*.5*curve(sn,1.-.18*fl)
        x+=side*fl*(2.7*sn-1.3)
        if kind=='Glove':
            u=z+.27*x*side-.10*y
            fold=(2.8*np.cos(u*.138)+1.55*np.cos(u*.291+.57))*np.exp(-((u-69.)/59.)**2)
            crease=2.9*np.exp(-((u-43.)/6.)**2)+2.7*np.exp(-((z+.23*y-95.)/6.)**2)
            x=x+(fold-crease)*cs;y=y+(fold-crease)*sn
        z+=5.8*smooth(129.,196.,-y)*(1.-smooth(-53.,-21.,z))+3.8*np.exp(-((y-5.)/25.)**2)*(1.-smooth(-95.,-80.,z))
        p=np.stack([x,y,z],axis=-1).reshape(-1,3)
        f=grid(len(z),64,True)
        j=a+len(p)-64 if kind=='Glove' else a
        bases=np.stack([j,np.roll(j,-1),0*a+len(p)],1)
        if kind=='Crimson':bases=bases[:,::-1]
        p=np.vstack((p,p[j].mean(0)))*.001
        colour=linear(kind)*([1.16,1.03,.96] if kind=='Glove' else [.38,.47,.56])
        return make(mesh(p,np.vstack([f,bases]),idx(kind),spec[kind][2]),colour,bones.index(tag))
    for side in ('L','R'):
        tag='S_'+side+'shin'
        v,f=parts[tag]
        m=v[:,6]==idx('Suit')
        f=f[m[f].all(1)]
        v=v[m].copy();f=(np.cumsum(m)-1)[f].astype('i')
        v[:,2]=np.maximum(v[:,2],-.168)
        v[:,:2]*=(1.-.38*smooth(.08,.151,-v[:,2]))[:,None]
        parts[tag]=v,f
        tag='S_'+side+'boot';parity=1 if side=='L' else -1
        parts[tag]=combine([
            hull([(-105,53,192,70),(-103,57,195,72),(-99,60,196,73),(-87,62,197,73),(-84,61,196,72)],'Crimson',parity),
            hull([(-84,61,196,72),(-82,60,195,71),(-77,61,194,70),(-65,61,191,69),(-56,60,184,68),(-46,58,166,67),(-35,55,130,65),(-20,53,93,61),(0,51,67,58),(21,48,52,52),(55,46,45,48),(90,46,44,49),(152,53,51,59),(218,62,59,70),(277,66,63,71),(335,64,62,64),(340,63,61,63),(345,66,64,66),(349,65,63,65),(352,61,60,62)],'Glove',parity)])
    return parts

def shapes(v):
    w=smooth(-.017,.095,v[:,2])[:,None]*v[:,:3]
    return {'Ankle '+a+b:np.eye(3,dtype='f')[i]*(2.*w[:,j,None])
            for i,a in enumerate('XYZ') for j,b in enumerate('XYZ')}

def bend(c):
    if c.S.on:
        for j in (11,20):
            B=c.bones[j,:3,:3];K=c.bones[j-1,:3,:3]
            c.drive[j,:9]=((np.linalg.solve(B,K)-np.eye(3))*.5).ravel()
    return c
