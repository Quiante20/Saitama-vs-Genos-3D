import numpy as np, math, os,sys,time
from pathlib import Path
from math import sin,cos,pi,sqrt,exp
root=Path(__file__).resolve().parents[1]
cache=root/'work'
cache.mkdir(exist_ok=True)
fps=30; length=199.2; nframes=round(length*fps)
def smooth(a,b,t):
    x=np.clip((t-a)/(b-a),0.,1.);return x*x*(3.-2*x)
def norm(v):
    return v/np.maximum(np.sqrt((v*v).sum(-1,keepdims=True)),1.e-9)
def Rz(a):
    ca,sa=np.cos(a),np.sin(a)
    return np.array([[ca,-sa,0],[sa,ca,0],[0,0,1.]])
def Rx(a):
    ca,sa=np.cos(a),np.sin(a)
    return np.array([[1.,0,0],[0,ca,-sa],[0,sa,ca]])
def Ry(a):
    ca,sa=np.cos(a),np.sin(a)
    return np.array([[ca,0,sa],[0,1.,0],[-sa,0,ca]])
sun=norm(np.array([.572,.684,.673]))
def ground(x,y):
    a=.58*np.sin(.185*x+.033*y+.11*np.sin(.4*x))+.29*np.sin(.23*y-.17*x)
    b=np.sin(2.33*x+.59*y)*np.sin(1.9*y-.18*x)+.59*np.cos(.91*y+.37*x)
    rim=np.maximum(0.,np.abs(x-3.*np.sin(.11*y))-16.-.052*y)
    h=.031*a+.009*b+.004*np.sin(10.9*x-1.2*y)*np.sin(7.2*y)
    h+=np.minimum(6.,.0105*rim**2)*(1.23+.28*np.sin(.3*y+.12*x)+.1*b)
    h+=np.minimum(.9,(.0011*(x*x+(y+4)**2)))*(.22+.25*np.sin(.24*x+.15*y)+.21*a+.035*b)
    return h
def grid(m,n,loop=False,rev=False):
    i,j=np.meshgrid(np.arange(m-1),np.arange(n if loop else n-1), indexing='ij')
    v0=i*n+j;v1=i*n+(j+1)%n
    f=np.stack([v0,v1,v1+n,v0,v1+n,v0+n],axis=-1).reshape(-1,3)
    return f[:,::-1] if rev else f
def normals(p,f):
    ab=p[f[:,1]]-p[f[:,0]];ac=p[f[:,2]]-p[f[:,0]]
    N=np.cross(ab,ac)
    out=np.zeros_like(p)
    for i in range(3): np.add.at(out,f[:,i],N)
    return norm(out)
def mesh(p,f,mid,vals=1.,normal=None):
    p=np.asarray(p,dtype='f').reshape(-1,3)
    f=np.asarray(f,dtype='i').reshape(-1,3)
    if normal is None: normal=normals(p,f)
    return (np.column_stack([p,normal,np.full(len(p),mid),np.broadcast_to(np.asarray(vals), (len(p),))]).astype('f'),f)
def combine(ms):
    off=0;v=[];idx=[]
    for vp,ff in ms:
        idx.append(ff+off);off+=len(vp);v.append(vp)
    return np.concatenate(v),np.concatenate(idx)
def save(m,key):
    v,f=m
    np.savez(cache/(key+'.npz'),v=v,f=f)
    print(key,len(v),len(f),flush=True)
def load(key):
    with np.load(cache/(key+'.npz')) as a:
        return a['v'],a['f']
def build_terrain():
    x=np.r_[-200.: -50.:2.,-50.:-12.:.35,-12.:12.:.068,12.:50.:.35,50.:201.:2.]
    y=np.r_[-30.:-9.:.4,-9.:8.:.064,8.:40.:.21,40.:120.:.48,120.:240.:2.]
    x,y=np.meshgrid(x,y); rng=np.random.default_rng(3)
    x+=rng.uniform(-.02,.02,x.shape);y+=rng.uniform(-.018,.018,y.shape)
    z=ground(x,y)+.0026*rng.normal(size=x.shape)
    save(mesh(np.stack([x,y,z],-1),grid(*x.shape),0),'bed')
def build_cliffs():
    from scipy.ndimage import gaussian_filter
    rng=np.random.default_rng(23);U=rng.uniform;ms=[]
    def tower(x,y,w,b,h,yaw=0.,quality=1,far=False):
        n=int(48*quality);m=int(56*quality)
        def field(s,t):
            r=gaussian_filter(rng.normal(size=(m,n)),(s,t),mode=('reflect','wrap'))
            return r/np.std(r)
        a=2*pi*np.arange(n)[None,:]/n
        frac=np.linspace(-.12,1,m)[:,None]
        f0,f1,f2,f3=field(m*.29,1),field(m*.081,2.2),field(.51,.57),field(.6,n*.69)
        taper=1.+U(-.22,.07)*frac+np.exp(-np.clip(frac,0,1)*6.)*U(.33,.79)
        taper=taper*(1-.19*smooth(.89,1.01,frac)**2)
        ridge=np.floor(U(5.,12.)*frac+U(0.,1.));rd=np.sin(ridge*31.303)
        rad=(1.+.092*f0+.066*f1+.018*f2+.014*f3+.037*rd)*taper
        rad-=.065*smooth(1.15,1.6,f0)*taper
        k=U(.52,.84)
        def squ(x):return np.sign(x)*np.abs(x)**k
        px=(rad*squ(np.cos(a))+frac*U(-.20,.20))*w
        py=(rad*squ(np.sin(a))+frac*U(-.25,.25))*b
        pz=frac*h+.58*(.48*f1+.21*f2)+h*(.023*f0+.024*f1)*smooth(.46,1.,frac)+px*U(-.066,.066)
        # bevel the crown into loose scree
        px=np.vstack([px,.65*px[-1:],.235*px[-1:]])
        py=np.vstack([py,.65*py[-1:],.235*py[-1:]])
        pz=np.vstack([pz,pz[-1:]*.65+h*.389,pz[-1:]*.28+h*.776])
        p=np.stack([px,py,pz],-1).reshape(-1,3)
        p=np.vstack([p,[0,0,1.05*h]])
        p=p@Rz(yaw).T+np.array([x,y,-.38])
        tri=grid(m+2,n,True)
        ids=np.arange(n)
        tri=np.vstack([tri,np.column_stack([n*(m+1)+ids,n*(m+1)+(ids+1)%n,np.full(n,len(p)-1)])])
        val=U(.81,1.135)
        colors=(np.clip(.95+.05*f1+.062*f0+.034*rd+.019*f2,.56,1.12)*val).ravel()
        ms.append(mesh(p,tri,1,np.r_[colors,np.full(n*2+1,val)]))
    # Broken sedimentary walls forming an asymmetrical wash
    for sign in (-1,1):
        for i in range(12):
            y=-7.+i*11.9+U(-2.5,2.5)
            x=sign*(U(38.,48.)+.092*y+6.*np.sin(.115*y+sign))
            h=U(23.,43.)-13.*np.cos(.078*y+sign)-min(21, .32*max(y,0))*(sign>0)
            h=max(12.,h)
            w=U(9.,16.)
            tower(x,y,w,U(12.,21.),h,U(-.55,.55),1.15 if y<60 else .72)
            for j in range(4):
                th=U(0.,2*pi);r=U(2.8,7.1)
                tower(x-sign*w*U(.55,1.03)+4.*sin(th),y+10*cos(th),r,r*U(1.,1.63),h*U(.28,1.13),th,.75)
    for x,y,w,b,h in [(-24,112,28,16,43),(-11,92,8,10,42),(-4,91,5,5,35),(-17,88,3,5,27),
                       (46,144,27,33,27),(11,177,29,14,24),(72,184,43,29,54),(-95,192,41,22,69)]:
        tower(x,y,w,b,h,.3,1.)
        for k in range(7):
            a=U(0,pi*2);tower(x+w*sin(a),y+b*cos(a),w*U(.15,.42),b*.52,h*U(.45,1.02),a,.62)
    save(combine(ms),'wall')

post=np.array([-2.32,-2.51,ground(-2.32,-2.51)])
def build_stones():
    from scipy.spatial import ConvexHull
    rng=np.random.default_rng(231);u=rng.uniform;ars=[]
    for _ in range(23):
        src=norm(rng.normal(size=(rng.integers(14,31),3)))
        src=np.sign(src)*np.abs(src)**.75*u(.70,1.09,size=(len(src),1))
        src[:,2]*=u(.49,.91)
        ch=ConvexHull(src);f=ch.simplices.copy()
        fb=src[f];mask=(np.cross(fb[:,1]-fb[:,0],fb[:,2]-fb[:,0])*ch.equations[:,:3]).sum(1)<0
        f[mask]=f[mask,::-1];ars.append((src,f))
    def weather(src,f,levels):
        seed=np.random.default_rng(372+len(src))
        v=src.copy()
        for l in range(levels):
            a,b,c=f.T
            ns=len(v);mapping={};edges=[]
            def midpair(s,t):
                out=[]
                for x,y in zip(s,t):
                    key=tuple(sorted((x,y)))
                    if key not in mapping:
                        mapping[key]=ns+len(edges); edges.append(key)
                    out.append(mapping[key])
                return np.array(out)
            ab,bc,ca=midpair(a,b),midpair(b,c),midpair(c,a)
            v0,v1=v[np.array(edges)].transpose(1,0,2)
            d=np.minimum(np.linalg.norm(v0-v1,axis=1,keepdims=True),.69/(1.96**l))
            mid=(v0+v1)*.5
            mid+=d*(seed.uniform(-.112,.144,(len(edges),1))*norm(mid)+seed.normal(0,.015,mid.shape))
            v=np.vstack([v,mid])
            f=np.concatenate([np.stack(t,1) for t in [(a,ab,ca),(ab,b,bc),(ca,bc,c),(ab,bc,ca)]])
        return v,f
    bank=[ars]+[[weather(q,f,j) for q,f in ars] for j in range(1,4)]
    ms=[]
    def place(x,y,r):
        if -9<x<6.51 and -4.9<y<3.1:r=min(r,.037)
        q,f=bank[3 if r>1.24 or (r>.35 and y<2.) else 2 if r>.38 or (r>.112 and y<3.) else 1 if r>.158 else 0][rng.integers(len(ars))]
        q=q*[r,r*u(.61,1.1),r*u(.59,1.41)]@Rz(u(-3.14,3.14)).T
        base=ground(x,y)+r*u(-.245,.235)
        ms.append(mesh(q+[x,y,base],f,2,u(.47,1.29)))
    for _ in range(130):
        x=u(-29,29);y=u(-7,73.)
        if abs(x)<6 and y<17:continue
        size=u(.22,1.1)+u(0,3.0)*smooth(8,24,abs(x))
        place(x,y,size)
        for i in range(13):
            place(x+rng.normal()*size*1.3,y+rng.normal()*size*1.3,size*u(.07,.40))
    for _ in range(200):
        side=rng.choice([-1,1])
        x=side*u(14,35);y=u(2,83)
        place(x,y,u(.6,3.4))
    for x,y,r in [(-3.64,-1.68,.64),(-3.44,-2.26,.375),(-2.95,-2.57,.26),(-2.17,-2.72,.15),
                  (-2.29,-2.40,.22),(-1.89,-2.84,.08),(.94,-4.76,.20),(1.5,-4.51,.24),(1.24,-4.40,.08),
                  (-1.33,-5.2,.152),(3.22,-1.22,.78),(4.,-.63,.53),(7.5,1.6,1.82),(-7.1,5.,1.35),
                  (2.,-3.,.22),(-.89,-3.31,.085),(-1.18,-2.79,.05)]:place(x,y,r)
    for _ in range(2900):
        x=u(-12,12);y=u(-6.5,17)
        r=u(.015,.141)**1.33*(1+smooth(3.,9.,abs(x))*.93)
        place(x,y,r)
    for _ in range(6900):
        x=u(-5,5);y=u(-6.3,4.3)
        place(x,y,u(.002,.021))
    save(combine(ms),'stones')
    for i in range(7):save(mesh(*ars[i],2,1.),'chip'+str(i))
def init():
    build_terrain();build_cliffs();build_stones()
if __name__=='__main__':init()

class Flight:
    """Ballistic gravel with linear drag and repeated inelastic ground contacts."""
    def draw(self,t,short=True):
        ml=[]
        for m,shape,faces,x,y,r,t0,vx,vy,vz,omega,spin,shade in self.groups:
            age=t-t0
            ok=(age>-.1) if short else np.ones(m,dtype=bool)
            if not ok.any():continue
            tt=np.maximum(age[ok],0)
            v=vz[ok]
            el=tt.copy();flight=2*v/9.81
            d=np.minimum(el,flight)
            for restitution in [.38,.34,.30,.21]:
                bounced=el>flight
                if not bounced.any():break
                el[bounced]-=flight[bounced]
                v[bounced]*=restitution;flight[bounced]=2*v[bounced]/9.81
                d[bounced]+=.48*restitution*np.minimum(el[bounced],flight[bounced])
            h=np.maximum(.0,(v-4.905*el)*el)
            dist=(1.-np.exp(-.51*d))/.51
            xx=x[ok]+vx[ok]*dist
            yy=y[ok]+vy[ok]*dist
            z=ground(xx,yy)+h+r[ok]*.58-(1.-smooth(-.059,.008,age[ok]))*(r[ok]+.58)
            pos=np.stack([xx,yy,z],axis=1)
            spin1=omega[ok]*d;spin2=spin[ok]*d
            co=np.cos(spin1);so=np.sin(spin1);ct=np.cos(spin2);st=np.sin(spin2)
            rots=np.stack([ct,-st*co,st*so,st,ct*co,-ct*so,0.*ct,so,co],axis=1).reshape(-1,3,3)
            points=np.einsum('nij,pj->npi',rots,shape[:,:3])*r[ok,None,None]+pos[:,None,:]
            normals3=np.einsum('nij,pj->npi',rots,shape[:,3:6])
            ff=faces[None,:,:]+np.arange(len(z))[:,None,None]*len(shape)
            vals=np.repeat(shade[ok],len(shape))
            ml.append(mesh(points,ff,2,vals,normals3.reshape(-1,3)))
        return combine(ml) if ml else None
