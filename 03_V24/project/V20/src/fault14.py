"""Expanding rim, individual sheared cells, near dust lifts and thrown rocks."""
import numpy as np
def apply(c):
    if c.key not in (910,941,989):return c
    t=c.f
    c.mode=1;c.dust.clear();c.flares.clear();c.lines.clear();c.arc=0.
    def mix(a,b,t):return a+(b-a)*t
    def ramp(a,b):u=np.clip((t-a)/(b-a),0.,1.);return u*u*(3.-2.*u)
    if c.key==910:
        k=ramp(911,929)
        # Look over the back at the landing.
        b=c.bones[22:];rot=np.diag([-1.,-1.,1.]);b[:,:3,3]=b[:,:3,3]@rot.T;b[:,:3,:3]=rot@b[:,:3,:3]
        tilt=mix(.605,.456,k)
        roll=.029-.054*ramp(913,917)+.058*ramp(918,925)
        B=np.array([[1.,0.,0.],[0.,np.sin(tilt),-np.cos(tilt)],[0.,np.cos(tilt),np.sin(tilt)]])
        a=np.sin(roll);b=np.cos(roll)
        c.B=B@np.array([[b,-a,0],[a,b,0],[0,0,1]])
        c.focus=5.96+3.78*ramp(912.3,917)+.21*ramp(918,923)+2.65*ramp(922.5,929.4)-2.67*ramp(929,934)
        shake=.041*np.sin((t-910)*2.56)*(ramp(911,915)-ramp(919,931))
        c.E=np.array([-.123,.0,.414+.238*ramp(912,916)+shake])+c.B[:,2]*c.focus
        c.mm=52.76
        c.bones[22:,2,3]-=.368*ramp(913.,918.)
        c.bones[22:,0,3]-=.104
    if c.key==941:
        c.E=np.array([-.23,-10.3,.251])
        p=-.237-.021*ramp(968,979)
        a=-.094
        c.B=np.array([[1.,0.,0.],[0.,np.sin(p),-np.cos(p)],[0.,np.cos(p),np.sin(p)]])@np.array([[np.cos(a),-np.sin(a),0.],[np.sin(a),np.cos(a),0.],[0,0,1.]])
        c.mm=36.+3.6*ramp(944,951)+6.*ramp(969,989)
        c.focus=8.72-3.*ramp(970,989)
    return c

def fault():
    from debris import fault as old
    from world import mesh,combine
    from scipy.spatial import Voronoi
    rng=np.random.default_rng(731)
    ms=[old()]
    def block(q,k,r,seed,zheight=2.32):
        q=np.array(q)
        ctr=np.mean(q,0)
        ph=np.arctan2(*(q-ctr).T[::-1])
        q=q[np.argsort(ph)]
        q=(q-ctr)*.996+ctr
        # Asymmetric chipped corners, aligned top plane. Cut a small bevel.
        ring=[]
        for j,x in enumerate(q):
            ring.append(x+(q[j-1]-x)*rng.uniform(.0,.126))
            ring.append(x+(q[(j+1)%len(q)]-x)*rng.uniform(.0,.096))
        q=np.array(ring);n=len(q)
        q-=ctr
        q=q@np.array([[1.,rng.uniform(-.104,.104)],[rng.uniform(-.071,.101),1.]])
        top=.947*q
        h=top@rng.uniform(-.128,.128,2)+rng.uniform(-.009,.009,n)
        points=np.r_[np.c_[top,h],np.c_[q,h-rng.uniform(.011,.049,n)],np.c_[q*rng.uniform(.84,1.01,(n,1)),h-zheight]]
        faces=[]
        for j in range(1,n-1):faces.extend([(0,j,j+1),(n*2,n*2+j+1,n*2+j)])
        for b in [0,n]:
            for j in range(n):
                a=j+b;e=(j+1)%n+b
                faces.extend([(a,a+n,e),(e,a+n,e+n)])
        P=points[np.array(faces).ravel()]
        v,t=mesh(P,np.arange(len(P)).reshape(-1,3),k,seed)
        v=np.column_stack((v,np.tile([*ctr,r,-4.],(len(v),1)))).astype('f')
        ms.append((v,t))
    # Staggered non-radial strata. Raised inner crown forms an open rectangular well.
    inn=[-1.62,-1.12,-.5,-.18,.27,.75,1.38]
    for j,(a,b) in enumerate(zip(inn,inn[1:])):
        block([[a,.837],[b,.837],[b*1.35,2.11],[a*1.35,2.11]],70,1,rng.random())
    for side in (-1,1):
        for j,(a,b) in enumerate(zip([-1.05,-.14],[-.14,.847])):
            block([[side*1.03,a],[side*1.07,b],[side*2.25,b+.11],[side*2.26,a-.14]],70,2,rng.random())
    for a,b in zip([-2.05,-.47,.486],[ -.47,.486,1.93]):
        block([[a,-.713],[b,-.713],[b*1.15,-1.756],[a*1.15,-1.756]],70,3,rng.random())
    pts=np.array([(i*1.13+rng.uniform(-.451,.434)+.24*(j%2),j*1.15+rng.uniform(-.356,.35)) for i in range(-12,13) for j in range(-12,13)])
    vor=Voronoi(pts)
    for i,pt in enumerate(pts):
        x,y=pt
        a=vor.regions[vor.point_region[i]]
        if not a or min(a)<0 or abs(x)>8.5 or abs(y)>9.5 or (abs(x)<1.64 and -1.64<y<1.71):continue
        block(vor.vertices[a],70,4,rng.random())
    # Foreground rocks on the low-angle cut.
    for j in range(3):
        x=-5.77
        while x<5.61:
            w=rng.uniform(.57,1.22)
            y=-1.86-1.17*j+rng.uniform(-.09,.18)
            block([[x,y],[x+w,y],[x+w+.16,y-1.22],[x-.07,y-1.16]],71,j,rng.random(),1.87)
            x+=w
    # Thrown chunks. Positional and angular velocity are per solid.
    for j in range(83):
        a=rng.uniform(-1,1);b=rng.uniform(-1,1)
        z=.019+.185*rng.random()**3 if j else .149
        corners=np.linspace(0.,6.283,6,endpoint=False)+rng.uniform(-.21,.21,6)
        q=np.stack([np.cos(corners),np.sin(corners)],1)*rng.uniform(.72,1.24,(6,2))*z
        block(q+[a,b],72,j,rng.random(),z*1.56)
    return combine(ms)
def effects(s):
    return s.replace("if(shot==910.||shot==941.||shot==989.||shot==2058.||shot==2069.||shot==2351.)","if(shot==2058.||shot==2069.||shot==2351.)")
def skin(s):
    return s.replace("    if(joint< -2.5) {",'''    if(joint< -3.5){
        float f=source;
        float seed=value;
        float r=pigment.z;
        int k=int(kind+.5);
        if(k==70&&shot==910.){
            vec2 pos0=pigment.xy;
            float d=length(pos0);
            float t=f-910.;
            float onset=(r<3.1?1.82:2.39+d*.612)+.74*seed;
            float strength=smoothstep(onset,onset+3.67,t);
            float shatter=smoothstep(927.,935.,f);
            float shock=bell((t-onset-3.)/2.31);
            float h=(.063+1.138*seed)*max(.026,1.68-.141*d);
            if(r==1.)h=1.553+.462*seed;
            if(r==2.)h=.682+.541*seed;
            if(r==3.)h=abs(pos0.x)<.63?1.005:.85+.204*seed;
            if(r==4.&&pos0.y<-.62&&abs(pos0.x)<1.33)h*=.397;
            if(r==4.&&abs(pos0.x)<1.04&&pos0.y<-.61)h*=.64;
            float j=(seed-.437)*strength;
            float a=(r==4.?.99:.54)*j+shatter*.441;
            float b=(r==4.?.88:.37)*j+shatter*.37;
            mat2 A=mat2(cos(a),sin(a),-sin(a),cos(a));
            mat2 B=mat2(cos(b),-sin(b),sin(b),cos(b));
            world.xz=A*world.xz;world.yz=B*world.yz;nor.xz=A*nor.xz;nor.yz=B*nor.yz;
            if(r==1.){world.x+=world.z*.099*sign(pos0.x);world.y+=world.z*.043;}
            if(r==2.){world.x-=.124*strength*sign(pos0.x);world.z+=.119*seed;}
            if(r<3.5){
                world.xy*=vec2(1.24,1.082);
                pos0.xy*=vec2(1.249,1.086);
                if(r==3.){
                    float slope=1.-smoothstep(.02,.08,abs(world.x+.133+.071*world.y));
                    world.z-=.159*strength*slope;
                }
            }
            world.xy+=pos0+normalize(pos0)*(.034*strength+.031*shock+.56*shatter);
            world.z+=.057+strength*h+.124*shock+(.381+1.4*seed)*shatter;
        }else if(k==71&&shot==941.){
            float ti=smoothstep(962.+2.*r+7.*seed,979.+3.*r+2.*seed,f);
            float a=(.181+.371*ti)*(seed-.38)*2.;
            float b=(.21+.364*ti)*(seed-.433);
            mat2 A=mat2(cos(a),sin(a),-sin(a),cos(a));
            mat2 B=mat2(cos(b),-sin(b),sin(b),cos(b));
            world.xz=A*world.xz;world.yz=B*world.yz;nor.xz=A*nor.xz;nor.yz=B*nor.yz;
            world.xy+=pigment.xy;
            world.y-=.221*ti;
            world.z+=.326-.085*r+.216*seed+.297*smoothstep(944.,953.,f)+.32*ti*(.35+seed)+.14*sin(pigment.x*1.39);
        }else if(k==72&&f>924.&&f<943.){
            float life=(f-925.)/18.;
            float rise=life*(2.61-1.01*life);
            float depth=2.49+7.06*seed;
            float size0=max(.056,.691*life);
            float a=life*(1.53+5.66*seed);
            mat2 A=mat2(cos(a),sin(a),-sin(a),cos(a));
            world.xz=A*world.xz;world.xy=A*world.xy;nor.xz=A*nor.xz;nor.xy=A*nor.xy;
            vec2 v=pigment.xy*vec2(.49+.74*life,.713);
            v.y+=rise-.982+seed*.164;
            if(r==0.){
                v=vec2(-.075,-.031)+(life-.911)*vec2(.04,2.12);
                size0=2.04*smoothstep(.43,1.,life);
            }
            world=eye+basis*vec3((v+world.xy*size0)*depth*20.25/focal,-depth+world.z*size0);
            nor=basis*nor;
        }else{gl_Position=vec4(2.,2.,2.,1.);return;}
    }else if(joint< -1.5&&(shot==910.||shot==941.||shot==989.)){
        gl_Position=vec4(2.,2.,2.,1.);return;
    }else if(joint< -2.5) {''')
def surface(s):
    return s.replace("    if(k==64){",'''    if(k==70||k==71||k==72){
        vec3 L=normalize(vec3(-.46,.371,.78));
        vec3 wn=normalize(N);
        float r=.22*rock(local*vec3(2.9,2.9,11.1)+11.*val)+.079*n(26.*local+11.*val);
        float lit=dot(L,wn)*.55+.5+.41*(r-.156);
        float hard=.346+.166*smoothstep(.23,.277,lit)+.283*smoothstep(.619,.667,lit)+.231*smoothstep(.789,.813,lit);
        float bevel=smoothstep(.12,.19,abs(N.z))*(1.-smoothstep(.841,.936,abs(N.z)));
        vec3 stone=vec3(.642,.592,.491)*(.698+.34*val+r)*hard+.092*bevel;
        if(k==71)stone+=vec3(.122,.12,.103);
        col=vec4(stone,k==72?.289:.295);surf=vec4(wn*.5+.5,val);return;
    }
    if(k==64){''')
