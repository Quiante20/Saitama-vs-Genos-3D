"""V14. Articulated CG hand shells. Each half has fifteen animated local transforms."""
from rig import *
from functools import lru_cache
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation
I=np.eye(3)
# Panel enamel, black rubber, edge bevel, satin nickel, amber inlay, reactor light.
carbon,ebony,titan,steel,gold,amber,lamp,black,ivory=range(80,89)
def facebox(w,h,r):
    w*=.5;h*=.5;r=min(r,min(w,h)*.85)
    return np.array([[-w+r,-h],[w-r,-h],[w,-h+r],[w,h-r],[w-r,h],[-w+r,h],[-w,h-r],[-w,-h+r]])
class Geo:
    def __init__(self,j):
        self.j=j
        self.list=[]
    def add(self,v,f,k):
        v=np.asarray(v,dtype='f')
        a=v[np.asarray(f).reshape(-1,3)]
        normals=norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]))
        pts=a.reshape(-1,3)
        z=np.empty((len(pts),12),'f');z[:,:3]=pts;z[:,3:6]=normals.repeat(3,axis=0)
        z[:,6]=k;z[:,7]=1.;z[:,8:11]=.1;z[:,11]=self.j
        self.list.append(z)
    def profile(self,at,contours,depths,k,rot=I):
        n=len(contours[0])
        v=np.asarray([np.c_[q[:,0],np.full(n,y),q[:,1]] for q,y in zip(contours,depths)]).reshape(-1,3)
        f=grid(len(contours),n,loop=True)
        caps=np.stack([np.zeros(n-2,int),np.arange(1,n-1),np.arange(2,n)],axis=-1)
        self.add(v@rot.T+np.array(at),np.vstack([f,caps,caps[:,::-1]+len(v)-n]),k)
    def box(self,at,size,k,b=.002,rot=I,end=1.):
        w,d,h=size
        e=min(b,.34*d,.22*w,.22*h)
        a=facebox(w,h,1.84*e);rim=facebox(w-2*e,h-2*e,.98*e)
        self.profile(at,[rim,a,a*end,rim*end],[-d*.5,-d*.5+e,d*.5-e,d*.5],k,rot)
    def cyl(self,at,r,L,k,rot=I,n=14):
        t=np.arange(n)*2*pi/n
        q=np.stack([np.cos(t),np.sin(t)],-1)
        self.profile(at,[q*(r*.858),q*r,q*r,q*(r*.902)],np.array([-.5,-.396,.413,.5])*L,k,rot)
    def pipe(self,u,v,r,k):
        u=np.array(u);v=np.array(v);l=norm(v-u)
        a=norm(np.cross(l,Z if abs(l[2])<.88 else X))
        self.cyl(.5*(u+v),r,np.linalg.norm(v-u),k,np.stack([a,l,np.cross(a,l)],axis=1),8)
    def joint(self,x,y,z,r,face=amber,rays=0):
        for m,(k,h) in enumerate([(ebony,1.),(steel,.87),(carbon,.77),(gold,.506),(black,.392),(face,.279)]):
            self.cyl((x,y-r*.107*m,z),h*r,(.44-.048*m)*r,k,n=16)
        if rays:
            for a in np.arange(rays)*pi*2/rays:
                self.box((x+r*.579*sin(a),y-.403*r,z+r*.579*cos(a)),(.122*r,.131*r,.244*r),amber,.00046,Ry(a))
    def emit(self,s):
        a=np.concatenate(self.list)
        a[:,[0,3]]*=s
        b=np.arange(len(a),dtype=np.int32).reshape(-1,3)
        return a,b[:,::-1].copy() if s<0 else b

@lru_cache(None)
def assembly():
    parts={}
    for side,s,u in [('R',-1,44),('L',1,59)]:
        g=[Geo(u+i) for i in range(15)]
        palm=g[0]
        palm.box((.0,-.029,-.01),(.144,.14,.228),ebony,.022)
        palm.box((.014,-.054,-.009),(.125,.108,.212),carbon,.015)
        palm.cyl((.0,.093,.004),.091,.121,carbon,n=12)
        palm.cyl((.0,.063,.004),.095,.018,steel,n=12)
        palm.cyl((.0,.054,.004),.093,.008,amber,n=12)
        # Segmented digit plates and a shallow U of amber at the knuckle.
        for i in range(4):
            k=g[i+1]
            x=.0;z=.0
            k.box((-.019,-.046,0),(.136,.09,.052),ebony,.006)
            k.box((-.028,-.085,0),(.116,.039,.05),black,.006)
            k.box((-.077,-.057,0),(.043,.075,.049),ebony,.006)
            k.box((-.092,-.036,0),(.024,.039,.046),titan,.003)
            k.box((-.028,-.104,.019),(.085,.003,.00094),steel,.00027)
            for sign in [-1,1]:
                k.cyl((-.062,-.105,.0065*sign),.0038,.0022,black,n=7)
            k.box((.052,-.052,0),(.059,.073,.05),titan,.007,Rz(.221))
            k.box((.048,-.094,0),(.042,.017,.04),carbon,.004)
            k.box((.036,-.105,0),(.014,.008,.014),lamp,.0018)
            k.box((.064,-.105,0),(.018,.008,.02),black,.0018)
            k.box((.064,-.11,0),(.011,.003,.012),gold,.0012)
            for sign in (-1,1):
                k.cyl((-.057,-.106,.007*sign),.0027,.0037,titan,n=8)
                k.cyl((-.057,-.108,.007*sign),.0019,.0013,black,n=8)
            k.box((-.072,-.08,.0),(.028,.03,.046),black,.004)
            for d in (-1,1):
                k.box((.056,-.107,d*.018),(.016,.003,.003),steel,.00058)
            # Outer armoured edge remains readable in both profile and front view.
            zz=.071-i*.053
            palm.box((.104,-.043,zz),(.067,.114,.052),carbon,.008,Rz(.224))
            palm.box((.116,-.098,zz),(.039,.014,.032),black,.003,Rz(.233))
            for j in (-1,1):palm.box((.116+.011*j,-.103+.002*j,zz),(.004,.003,.019),amber,.0006)
            palm.box((.116,-.103,zz-.009),(.025,.005,.004),amber,.0007)
            palm.box((.117,-.104,zz+.003),(.008,.004,.012),gold,.0009)
            palm.box((.084,-.097,zz),(.012,.013,.029),steel,.0017)
            palm.box((.085,-.105,zz),(.009,.008,.013),lamp,.001)
            palm.cyl((.14,-.071,zz),.012,.009,steel,Rz(1.57),10)
        thumb=g[5]
        thumb.box((-.032,.0,.009),(.097,.082,.072),carbon,.013,Ry(.308))
        thumb.box((-.068,-.023,-.017),(.06,.074,.057),ebony,.008,Ry(-.322))
        thumb.box((-.089,-.055,-.011),(.028,.015,.042),titan,.005,Ry(-.38))
        thumb.cyl((.001,-.043,.0),.021,.008,steel)
        thumb.cyl((.001,-.051,.0),.016,.007,ebony)
        # Nested warm cuff with concealed fillets.
        collar=g[6]
        for j in range(4):
            collar.cyl((0.,.028*j,0.),.091-.003*j,.024,titan if j%2 else ebony,n=16)
            collar.cyl((0.,.028*j-.014,0.),.093-.003*j,.006,amber,n=16)
        for j in range(10):
            a=2*pi*j/10.
            R=Ry(a)
            collar.box(R@V(.0,.031,.092),(.036,.128,.014),carbon,.004,R)
            collar.box(R@V(.0,.028,.101),(.007,.096,.003),lamp,.001,R)
        # Vanes ride on different joints, with a bright bevel and recessed ribbing.
        for i in (7,8):
            leaf=g[i]
            L=.227 if i==7 else .208
            outline=np.array([[-.028,.0],[.033,.0],[.029,L*.54],[.012,L],[-.01,L*.982],[-.034,L*.38]])
            leaf.profile((.0,.0,.0),[outline*.96,outline,outline,outline*.961],[-.013,-.009,.01,.013],titan)
            leaf.profile((.0,-.014,.0),[outline*[.79,.948],outline*[.83,.959]],[-.003,.001],carbon)
            for d in [-.012,0.,.012]:
                leaf.pipe([d,-.017,.019],[d*.46,-.017,L*.88],.0026,steel)
            leaf.joint(.0,-.016,.02,.021)
        for i in [9,10,11,12,13]:
            pod=g[i]
            r={9:.057,10:.048,11:.032,12:.032,13:.028}[i]
            L=r*2.73
            pod.cyl((.0,.018,.0),r,L,ebony,n=12)
            pod.cyl((.0,.039,.0),r*1.04,L*.597,carbon,n=12)
            pod.cyl((.0,.026-L*.34,.0),r*1.065,L*.058,steel,n=12)
            for j in range(10):
                R=Ry(.6283185*j)
                pod.box(R@V(0.,.035,r*1.01),(.239*r,L*.474,.123*r),gold if j%2 else amber,.00081,R)
            pod.joint(.0,.016-L*.5,0.,r*1.024,lamp if i!=9 else gold,7 if i in (9,11) else 0)
            if i in (10,12,13):pod.cyl((.0,.016-L*.5-.633*r,.0),.414*r,r*.065,lamp)
            for j in (-1,1):
                a=V(r*.582*j,.045,-.14*r)
                t=V(-.068+r*.292*j,.053,-.58*r)
                pod.pipe(a,t,r*.216,steel)
                pod.pipe(t,V(-.091+r*.296*j,.037,-1.08*r),r*.232,ebony)
            if i in (9,11,12):
                for j in range(3):
                    pod.box((.002,.079-j*.019,r),(.071,.015,.031),carbon,.004)
                    pod.box((.002,.079-j*.019,r+.015),(.054,.009,.003),amber,.0006)
            if i in (9,10):
                z0=.088 if i==9 else -.077
                pod.pipe((-.039,.012,.0),(-.059,.013,z0*.83),.013,black)
                pod.pipe((-.051,.012,.0),(-.07,.012,z0*.78),.003,amber)
                for j in range(3):
                    pod.box((-.048,j*.021-.006,z0*.623),(.031,.014,.064),carbon,.004,Ry(-.26))
                    pod.box((-.044,j*.021-.013,z0*.61),(.006,.003,.025),gold,.001,Ry(-.26))
                pod.joint(-.064,-.021,z0*.556,.017)
            if i in (10,11,12,13):
                for j in (-1,1):
                    pod.box((-.027+.024*j,.007,.037),(.007,.038,.006),titan,.001)
                pod.cyl((-.026,.006,.042),.018,.047,ebony,n=10)
                pod.cyl((-.026,-.019,.042),.017,.005,steel,n=10)
                pod.cyl((-.026,-.022,.042),.012,.003,black,n=10)
                pod.cyl((-.026,-.024,.042),.006,.005,lamp,n=10)
            if i in (10,11,12):
                C=Rz(.209)@Ry(.373)
                pod.box((-.024,-.011,.015),(.053,.113,.068),carbon,.006,C)
                for j in range(3):
                    pod.box((-.013,-.071,.038-.015*j),(.036,.006,.007),amber,.001,C)
            # Curved hinge strap, with inlaid segments spaced along the arc.
            path=[V(-.027,.079,-.14),V(-.0,.054,-.078),V(.013,.044,-.024),V(0.,.045,0.)]
            if i in (9,10,11):
                for a,b in zip(path,path[1:]):
                    pod.pipe(a,b,.018,carbon)
                    pod.pipe(a+V(.0,-.016,.0),b+V(.0,-.016,.0),.004,steel)
                pod.joint(-.002,.036,-.077,.017)
        # Shoulder epaulet loops.
        shoulder=g[14]
        shoulder.box((.0,-.043,.019),(.126,.086,.101),ebony,.016,Rx(-.37))
        for j in range(2):
            p0=V(.0,-.032-.06*j,.074-.018*j)
            M=Rx(.16)
            shoulder.box(p0,(.16,.074,.093),carbon,.014,M)
            shoulder.box(p0+V(.0,-.034,.01),(.109,.016,.062),gold,.006,M)
            shoulder.box(p0+V(.0,-.042,.01),(.088,.009,.042),ebony,.004,M)
            shoulder.box(p0+V(.0,-.048,.01),(.056,.005,.023),lamp,.0021,M)
        for j in range(2):
            shoulder.box((.0,-.131+.018*j,.086-.009*j),(.148,.011,.011),titan,.002,Rx(-.08))
            shoulder.cyl((.071-.142*j,-.121,.04),.009,.023,steel,n=8)
        for j,geo in enumerate(g):parts[u+j]=geo.emit(s)
    return parts

def apply(c):
    if c.key not in (2862,2889):return c
    t=c.f;b=c.bones
    swing=ramp(2864.12,2868.63,t)
    settle=ramp(2869.9,2875.4,t)
    flare=ramp(2941.,2964.7,t)
    lock=ramp(2865.,2871.,t)
    open1=ramp(2886.8,2890.6,t)
    open2=ramp(2901.,2908.,t)
    flash=pulse(t-2870.61,1.26)
    pitch=.421+.109*ramp(2864.,2868.,t)-.071*ramp(2889.,2909.,t)
    yaw=-.453+.127*(1.-swing)-.001*open1
    roll=.109-.056*open1
    E=V(sin(yaw)*cos(pitch),-cos(yaw)*cos(pitch),sin(pitch))
    right=norm(np.cross(Z,E))
    B=np.stack([right,np.cross(E,right),E],1)@Rz(roll)
    # Use the head as composition anchor. Keep the right pauldron nearer to camera.
    distance=1.081+.013*(1.-swing)+.068*open1+.129*open2-.045*flare+.038*flash
    c.mm=34.-2.1*open2
    a=.151-.281*swing-.047*open2
    h=-.188+.561*ramp(2862.,2866.9,t)+.009*swing+.047*open1+.032*open2
    c.B=B
    c.E=b[22,:3,3]+B@V(-a*distance*20.25/c.mm,-h*distance*20.25/c.mm,distance)
    c.focus=distance-.322*lock
    c.mode=0;c.lines.clear();c.flares.clear();c.dust.clear();c.flash=0.;c.arc=.0;c.blast=.0
    c.light=.78;c.heat=.617+.282*flare;c.lookG=(.861,1.,.758,.0)
    b[22,:3,:3]=b[22,:3,:3]@Rx(-.289*(1.-lock)-.142*lock+.054*flare)@Rz(-.23*(1.-lock)-.095*lock)
    c.G.HR=b[22,:3,:3]
    c.drive[22,2]=.927;c.drive[22,4]=.79
    c.drive[22,8]=.408+.451*flare
    c.drive[22,0]=.029+.194*flash
    pivot=(b[25,:3,3]+b[34,:3,3])*.5
    mid=pivot+V(-.011,-.538+.049*flash+.009*pulse(t-2889.5,1.92),.061+.019*settle-.025*open2+.009*sin((t-2871.)*.127)+.023*flare)
    packet=Rz(.001)@Ry(-.088)@Rx(-.212)
    for j,(s,u,side,base) in enumerate([(-1,44,'R',25),(1,59,'L',34)]):
        shoulder=b[base,:3,3].copy()
        goal=mid+packet@V(.1042*s,.0,.0)
        p=mix(shoulder+V(.358*s,.329,-.017+.125*s),goal,swing)
        p+=V(.179*s,-.147,.002)*sin(pi*swing)
        e,w=armik(shoulder,p,V(.58*s,.183,-.42+.208*s),.316,.283)
        b[base]=tr(shoulder,axis(shoulder,e,X))
        b[base+1]=tr(e,axis(e,w,X))
        b[base+2:base+5]=0.
        c.G.pose['G_'+side+'fore']=b[base+1]
        c.G.hands[side+'Wrist']=w
        c.G.hands[s]=w+packet@V(0.,-.125,0.)
        # As the forearms converge, a common contact frame prevents the two
        # sets of fingers opening a gap at the wrists.
        H=packet@Rz(s*(1.-swing)*.68)@Rx(-.324*(1.-swing))
        def bind(idx,p,R=I,scale=1.):
            mirror=np.diag([s,1.,1.])
            b[u+idx]=tr(w+H@mirror@np.array(p),H@mirror@R@mirror@np.diag(np.broadcast_to(scale,(3,))))
        bind(0,(0.,0.,0.))
        for i in range(4):
            close=ramp(2868.2+.47*i+.12*j,2872.9+.432*i+.071*j,t)
            ang=(1.-close)*(1.05+.097*i)
            bind(1+i,(.001,-.086+.003*i,.071-i*.053),Rz(ang)@Ry((1.-close)*(.88-.465*i)+.027*(i-1.5)))
        bind(5,(.011,-.112,.111),Ry(.12+.829*(1.-ramp(2869.,2874.,t))))
        bind(6,(.0,.038,.0),Ry(.12*open1))
        for i in range(2):
            k=ramp(2885.1+.71*i,2889.7+.716*i,t)
            d=.09*pulse(t-2890.1-i*.427,1.3)
            bind(7+i,(.021+.021*k,.183-.015*i,.059+.021*k),Ry((.179+.963*i)*k+d)@Rx(1.31*(1.-k)+.319*k),(.91,.79,.44+.56*k))
        for i,(x,y,z,sideAngle,tilt) in enumerate([(.21,.108,.037,-.32,.17),(.156,.028,-.082,.13,.075),(.072,.076,.159,.121,-.136),(.111,-.021,.102,.081,-.144),(.173,.042,.12,-.148,-.172)]):
            a=2886.+.721*i if i<3 else 2901.6+(i-3)*1.243
            k=ramp(a,a+4.73,t)
            phase=.038*pulse(t-(a+5.),1.12)
            r=.097+.903*k
            bind(9+i,(.018*(1.-k)+x*(k+phase),mix(.107,y,k),z*(k+phase)),Rz(sideAngle*k)@Rx(tilt*k-.45*(1.-k)),r)
        b[u+14]=tr(shoulder+V(.011*s,-.006,-.012),Rz(s*.25)@Rx(-.262)@Ry(s*.39))
    return c

def skin(src):
    return src.replace('int b=a%22;', '''int b=a%22;
        if((shot==2862.||shot==2889.||shot==2965.)&&a>=44&&kind<79.5){gl_Position=vec4(2.,2.,2.,1.);return;}''')
def patch(src):
    return src.replace('if(shot==2862.||shot==2889.){','if(false){')
def surface(src):
    return src.replace('    if(k==64){','''    if(k>=80&&k<=88){
        vec3 D=normalize(eye-w);
        vec3 B=N*basis;float v=abs(dot(N,D));
        float l=sat(dot(N,normalize(vec3(-.46,-.37,.801)))*.52+.478);
        float fres=pow(1.-v,3.);
        vec3 R=reflect(-D,N);
        float polish=R.z-.143*R.x;
        float bevel=smoothstep(.594,.678,polish)*(1.-smoothstep(.84,.96,polish));
        float spec=pow(sat(dot(R,normalize(vec3(-.38,-.57,.779)))),38.);
        float cut=window(source,2885.,2892.,2964.,2965.);
        float glow=smoothstep(2942.,2963.,source);
        float hot=glow*glow+.28*cut;
        float phase=.13*sin(17.*tint.x+tm*25.+float(unit11));
        float warm=.081+hot*.82+phase*.13;
        float grit=(fb(local*71.)-.5);
        float A=(k==80?.028:k==81?.009:k==82?.087:k==83?.441:k==84?.24:k==87?.002:.11);
        float m=.21+.21*l+.491*smoothstep(.47,.52,l)+.33*smoothstep(.79,.87,l);
        float h=(m+.34*bevel+grit*.161)*A;
        vec3 dye=vec3(.926,.808,.774);
        vec3 steel14=dye*h;
        steel14+=vec3(.737,.691,.638)*(fres*.131+bevel*.047+.291*spec);
        steel14+=vec3(.527,.184,.051)*warm*(.069+.214*sat(R.x+.19)+.373*fres);
        steel14+=(.072+glow)*vec3(.438,.226,.062)*pow(sat(-R.z),5.);
        if(k==87)steel14*=vec3(.116,.118,.132)+.79*smoothstep(.593,.861,1.-v);
        if(k==84)steel14*=vec3(1.4,.572,.163);
        if(k==85)steel14=vec3(1.92,.412,.018)*(.341+warm+glow);
        if(k==86)steel14=vec3(3.73,1.84,.431)*(.651+1.032*warm);
        col=vec4(steel14,.846);surf=vec4(.5*N+.5,.18);return;
    }
    if(k==64){''')
