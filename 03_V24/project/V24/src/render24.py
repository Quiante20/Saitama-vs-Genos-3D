import moderngl as gl
import sys,subprocess,os
from world import *
from cuts import *
from debris import city,grains,emitter
from PIL import Image
import time
from timing16 import build as sampleRig, units, change, folder14
from lens13 import Travel
from retime20 import remap
from gate15 import gate
local24=Path(__file__).resolve().parent
here=local24.parents[1]/'V23/src'
lib=here.parents[1]/'V20/src'
out23=local24.parent/'work'
from cloth23 import Pants,hide_old
def textures():
    from scipy.ndimage import gaussian_filter
    from scipy.spatial import cKDTree
    if not (cache/'noise.npz').exists():
        rng=np.random.default_rng(128)
        def rnd3():
            a=gaussian_filter(rng.normal(size=(128,128,128)).astype('f'),.47,mode='wrap')
            return np.clip(.5+.245*a/a.std(),.0,1.)
        nm=(np.stack([rnd3() for _ in range(4)],axis=3)*255).astype(np.uint8)
        np.savez(cache/'noise.npz',n=nm)
    if not (cache/'earth.npz').exists():
        rng=np.random.default_rng(66)
        dim=2048
        def rn(scale):
            g=gaussian_filter(rng.normal(size=(dim,dim)).astype('f'),scale,mode='wrap')
            return g/max(g.std(),.001)
        def field(s):
            return 1.6*rn(.82)+3.6*rn(3.54)+7.*rn(12.5)+s*rn(38.)
        # periodic warped Voronoi dry silt
        y,x=np.mgrid[0:dim,0:dim].astype('f')
        pts=np.stack([(y+field(15))%dim,(x+field(15))%dim],-1)
        tree=cKDTree(rng.random((750,2))*dim,boxsize=dim)
        d,ix=tree.query(pts,k=2,workers=10)
        diff=np.abs(d[:,:,0]-d[:,:,1])
        chink=np.maximum(0.,1.-diff*.144)
        mask=smooth(.19,1.9,rn(44.)+.4*rn(8.)+.36)
        h=.59*rn(.48)+.57*rn(1.6)+.67*rn(4.)+.73*rn(8.7)+1.28*rn(32.)-5.5*chink*mask
        y,x=np.gradient(h)
        tex=np.stack([.46+.064*h+.104*rn(.49)+.081*rng.normal(size=750)[ix[:,:,0]],.5-.18*x,.5-.18*y,1.-chink*mask],-1)
        np.savez(cache/'earth.npz',t=np.uint8(np.clip(tex,0.,1.)*255))
    return np.load(cache/'noise.npz')['n'], np.load(cache/'earth.npz')['t']
def matrix(data):
    return np.ascontiguousarray(data.T,dtype='f').tobytes()
def lightcam(w,center):
    z=sun;x=norm(np.cross([0,0,1.],z));y=np.cross(z,x)
    vp=np.eye(4);vp[:3,:3]=np.stack([x/w,y/w,-z/270])
    vp[:3,3]=-vp[:3,:3]@np.array(center)
    return vp
def projection(eye,B,focal,aspect,cj):
    view=np.eye(4);view[:3,:3]=B.T;view[:3,3]=-B.T@eye
    n=.042;f=640.
    return np.array([[focal/18.,0.,cj[0],0.],[0.,focal/18.*aspect,cj[1],0],[0,0,-(f+n)/(f-n),-2*n*f/(f-n)],[0,0,-1,0]])@view
class History:
    """Surface motion. Track the immediately preceding pose through its own camera."""
    def __init__(self,filename,aspect):
        from scipy.spatial.transform import Rotation
        with np.load(filename) as d:
            p=d['p'];q=d['q'];on=d['on'];f=d['f'];s=d['scale']
            cuts=d['cuts'];n,m=on.shape
        Q=Rotation.from_quat(q.reshape(-1,4)[:,[1,2,3,0]]).as_matrix().reshape(n,m,3,3)
        M=np.zeros((n,m-1,4,4),'f')
        M[:,:,:3,:3]=Q[:,:-1]*s[:,:-1,None,:]
        M[:,:,:3,3]=p[:,:-1]
        M[:,:,3,3]=on[:,:-1]
        self.echo=np.ascontiguousarray(M[9238].transpose(0,2,1)).tobytes()
        self.camera=np.array([projection(a,b,c,aspect,(0.,0.)) for a,b,c in zip(p[:,-1],Q[:,-1],f[:,0])],dtype='f')
        self.motion=M
        self.keys=(set(cuts)-{364})|{884}
    def get(self,n):
        k=n if n in self.keys else max(n-1,0)
        return self.camera[k],np.ascontiguousarray(self.motion[k].transpose(0,2,1)).tobytes()

def main(w,h,times,ss=1,video=False):
    from velocity13 import Motion
    gaze20=np.load(cache/'take13.npz')['mood']
    active20=np.load(cache/'actor20.npy')
    teethG=np.load(cache/"take13.npz")["mood"][:,6]
    drives18=np.load(cache/'take13.npz')['drive'];face18=drives18[:,22];motion=Motion();travel=Travel();history=History(cache/"take13.npz",w/h);cues=np.load(cache/"cues.npy")
    ctx=gl.create_standalone_context(require=430)
    # A continuous rack up the body used to cross two independent exposure grades.
    a,b=164,203
    for pick12 in range(a+1,b):
        t=(pick12-a)/(b-a);t=t*t*(3.-2.*t)
        cues[pick12,:2]=(1.-t)*cues[a,:2]+t*cues[b,:2]
    common=(lib/'common.glsl').read_text('utf8')
    import touch11
    vert=touch11.skin((lib/'skin.glsl').read_text(encoding='utf-8'))
    import acting12
    vert=change('skin',vert)
    if os.getenv('PASS')=='18':vert=vert.replace('float halo9=recoil9', 'p.z+=fringe9*recoil9*.012; p.y+=.006*fringe9*recoil9; p.x+=sign(p.x)*fringe9*recoil9*.005; float halo9=recoil9')
    vert=vert.replace('float ax=abs(p.x);','if(kind==42.||(kind==15.&&pos.z<-.067&&abs(pos.x)<.013)){gl_Position=vec4(2.,2.,2.,1.);return;} float ax=abs(p.x);')
    frag=change('surface',acting12.surface((lib/'surface.glsl').read_text(encoding='utf-8')))
    assert 'col=vec4(c,category);' in frag and 'if(kind==42.||' in vert
    frag=frag.replace('float n=length(q);','float n=length(q);').replace('float e=mix(1.51,2.183,closed)-.376*E.w;', 'float e=mix(1.51,2.183,closed)-.376*E.w; if(shot==450.||shot==710.||shot==1341.||shot==3172.||shot==3743.||shot==4379.||shot==5093.)e*=.84;')
    frag=frag.replace('if(shot==5633.)radius+=.37;', 'if(shot==5633.)radius+=.91; if(shot==5267.)radius*=.92; if(shot==4581.)radius*=1.13;')
    frag=frag.replace('col=vec4(c,category);',(lib/'oral20.glsl').read_text('utf-8-sig')+'\n col=vec4(c,category);')
    vert=vert.replace('world=(M*vec4(p,1.)).xyz;', '''if(a==15 && shot==5093.){
            float t=window(source,5123.,5131.,5172.,5178.);
            float h=max(0.,-p.z-.091);
            float w=smoothstep(.0,.047,h)*(1.-smoothstep(.05,.076,-pos.x))*t;
            float phi=h*10.8*t;
            float y=p.y;
            p.y+=w*h*.68;
            p.z+=w*h*(.17+abs(p.x)*1.1);
            p.x*=1.-.54*w;
            N.yz=mat2(cos(phi),sin(phi),-sin(phi),cos(phi))*N.yz;
        }
        world=(M*vec4(p,1.)).xyz;''')
    vert=vert.replace('if(a<44 && b!=21)deform(p,N,a);','if(a<44 && b!=21 && a!=24)deform(p,N,a);')
    vert=vert.replace('pastVP*pastJoint[a]*vec4(p,1.);','pastVP*pastJoint[a]*vec4(a==24?pigment:p,1.);')
    frag=frag.replace('col=vec4(c,category);',(here/'fabric.glsl').read_text('utf-8-sig')+(here/'heat23.glsl').read_text('utf-8-sig')+(here/'performance.glsl').read_text('utf-8-sig')+'\n col=vec4(c,category);')
    frag=frag.replace('float half19=open19*arc19;', '''if(g19 && (shot==2411.||shot==3196.||shot==4641.)){
        open19=max(open19,3.4+.54*x19);arc19=pow(arc19,.68);mid19-=.92*sq19;
    }
    float half19=open19*arc19;''').replace('vec3 oral19=mix','''if(g19 && (shot==2411.||shot==3196.||shot==4641.)){
        float clenched=1.-smoothstep(.10,.46,speak19);
        white19=max(white19,clenched);enamel19=max(enamel19,.94*clenched);
    }
    vec3 oral19=mix''')
    frag=frag.replace('col=vec4(enamel*clamp',"""vec3 c=enamel;
    """+(here/'heat23.glsl').read_text('utf-8-sig')+"""
    col=vec4(c*clamp""")
    vert=vert.replace('if(a<44 && b!=21 && a!=24)deform(p,N,a);','if(a<44 && b!=21 && a!=24)deform(p,N,a);'+(local24/'iris24.inc').read_text('utf-8-sig'))
    assert 'length24' in vert
    frag=frag.replace('void main(){','void main(){if(val>123.5 && val<125.5 && id==91. && source>355. && source<385.){col=vec4(1.2,.94,.66,.833);surf=vec4(.5,.5,1.,1.);velocity=vec2(.0);return;}')
    base=ctx.program(vertex_shader=common+vert,fragment_shader=common+'\nuniform vec4 jawG19,jawS19,lipG19,lipS19;\n'+frag)
    shadow=ctx.program(vertex_shader=common+vert,fragment_shader='#version 430\nvoid main(){}')
    vs='#version 430\nout vec2 uv;void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0.,1.);}'
    modules = '\n'.join((lib/(name+'10.glsl')).read_text(encoding='utf-8') for name in ['lab','run','dash'])
    modules+='\n'+(lib/'canyon11.glsl').read_text(encoding='utf-8')
    modules+='\n'+(lib/'wake12.glsl').read_text(encoding='utf-8')
    import importlib
    src=(lib/'finish.glsl').read_text(encoding='utf-8')
    names=os.getenv('EFFECTS','fire13,scree13,dust13,arc13,sky13').split(',')
    final=''
    for name in names:
        if not name or not (lib/(name+'.glsl')).exists():continue
        if (lib/(name+'.py')).exists():
            module=importlib.import_module(name)
            if hasattr(module,'patch'):src=module.patch(src)
        modules+='\n'+(lib/(name+'.glsl')).read_text(encoding='utf8')
        final+='  rgb='+name+'(rgb,(uv-.5)*vec2(1.77778,1.),rd,dist);\n'
        print('effect',name,flush=True)
    src=change('patch',src)
    modules=change('effects',modules)
    for name in folder14:
        if (lib/(name+'.glsl')).is_file():
            modules+='\n'+(lib/(name+'.glsl')).read_text(encoding='utf8')
            final+='  rgb='+name+'(rgb,(uv-.5)*vec2(1.77778,1.),rd,dist);\n'
    modules+='\n'+(lib/'stage17.glsl').read_text(encoding='utf8')
    final+='  rgb=stage17(rgb,(uv-.5)*vec2(1.77778,1.),rd,dist);\n'
    if (lib/'stage18.glsl').exists() and os.getenv('PASS','17')=='18':
        src=src.replace('if(shot==750.||shot==1922.||shot==1929.||shot==2020.)','if(shot==750.||shot==2020.)')
        modules=modules.replace('if(shot==1929.&&!man){','if(false){').replace('if(shot==2020.&&!man){','if(false){')
        src=src.replace('if(shot==1922.||shot==1929.){','if(false){')
        modules+='\n'+(lib/'stage18.glsl').read_text(encoding='utf8')
        final+='  rgb=stage18(rgb,(uv-.5)*vec2(1.77778,1.),rd,dist);\n'
    modules+='\n'+(lib/'stage20.glsl').read_text('utf-8-sig')
    final+='  rgb=ground20(rgb,(uv-.5)*vec2(1.77778,1.),rd,dist);\n'
    src=src.replace('  frag=vec4(rgb+',final+'  frag=vec4(rgb+')
    modules+='\n'+(here/'fx23.glsl').read_text('utf-8-sig')
    src=src.replace('  frag=vec4(rgb+', '  rgb=detail23(rgb,(uv-.5)*vec2(1.77778,1.),rd,dist);\n  frag=vec4(rgb+')
    # Replace both historical plume emitters. Preserve the flash at the cut.
    modules=modules.replace('if(shot==363.)return f13Ignite','if(shot==363.&&t<383.6)return c; if(shot==363.)return f13Ignite')
    modules=modules.replace('c+=vec3(.99,.71,.27)*beam*(body?.09:.78);','')
    src=src.replace('c+=vec3(2.63,.489,.026)*q','c+=vec3(.0)*q').replace('vec3(5.39,3.54,1.567)*q*q','vec3(.0)*q*q').replace('c+=vec3(.759,.331,.019)*bell(d*12.)','c+=vec3(.0)*bell(d*12.)')
    modules=modules.replace('float ro=R+.048*(ray-.481)+.234*smoothstep(.57,.81,streak)*(1.-detach);','float ro=R+.038*(ray-.481)+(.039*sin(7.0*theta+sec*2.2)+.027*sin(13.*theta-sec*3.)+.036*(streak-.47)+.07*(ray-.5))*smoothstep(401.,404.,t)*(1.-detach);')
    modules=modules.replace('float wave=R-.007+.033*detach;', 'float wave=R-.007+.033*detach+.009*(ray-.5);')
    modules=modules.replace('.578*detach*smoothstep(.121,.217,length(p))','.135*detach*smoothstep(.27,.4,length(p))')
    modules=modules.replace('float surge=smoothstep(397.,416.,t)','float surge=smoothstep(397.,410.,t)').replace('float shad=bell((a.x+.23*floorD)/(.019+abs(floorD)*.44))*smoothstep(.003,.127,-floorD);','float shad=bell((a.x-.05+.24*floorD)/(.013+abs(floorD)*.27))*smoothstep(-.012,.038,-floorD)+.72*bell((a.x+.024-.36*floorD)/(.013+abs(floorD)*.19))*smoothstep(-.012,.038,-floorD);')
    modules=modules.replace('c*=1.-.81*shad*(1.-detach);','c*=1.-.87*sat(shad)*(1.-smoothstep(415.,418.,t));')
    modules+='\n'+(local24/'jet24.glsl').read_text('utf-8-sig')
    src=src.replace('  frag=vec4(rgb+', '  rgb=fx24(rgb,(uv-.5)*vec2(1.77778,1.));\n  frag=vec4(rgb+')
    post=src.replace('void main(){',modules+'\nvoid main(){')
    if hasattr(touch11,'post'):post=touch11.post(post)
    pp=ctx.program(vertex_shader=vs,fragment_shader=common+post)
    scr=ctx.vertex_array(pp,[])
    surf=ctx.texture((w,h),4,dtype='f2')
    normal=ctx.texture((w,h),4)
    depth=ctx.depth_texture((w,h));depth.compare_func=''
    for buf in [surf,normal,depth]:
        buf.filter=(gl.NEAREST,gl.NEAREST);buf.repeat_x=buf.repeat_y=False
    vectors=ctx.texture((w,h),2,dtype='f2')
    vectors.repeat_x=vectors.repeat_y=False
    vectors.filter=(gl.NEAREST,gl.NEAREST)
    gb=ctx.framebuffer([surf,normal,vectors],depth)
    accum=ctx.texture((w,h),4,dtype='f2')
    acc=ctx.framebuffer([accum])
    fb=ctx.simple_framebuffer((w,h),components=4)
    lens=ctx.program(vertex_shader=vs,fragment_shader=common+(lib/'lens.glsl').read_text('utf8').replace('vec2 realMove=-mv*material;', 'if(shot==297.||shot==363.||shot==395.||shot==428.||shot==815.||shot==886.)material=.0;vec2 realMove=-mv*material;'))
    glass=ctx.vertex_array(lens,[])
    lens['film'].value=7
    lens['depth'].value=4
    accum.use(7)
    vectors.use(10);lens['vectors'].value=10
    surf.use(11);lens['actorID'].value=11
    noise,earth=textures()
    noiseTex=ctx.texture3d(noise.shape[:3],4,noise)
    groundTex=ctx.texture(earth.shape[:2],4,earth);groundTex.build_mipmaps()
    groundTex.anisotropy=8.
    def objects(m):
        v,f=m
        if v.shape[1]==8:v,f=make(m,[1.,1.,1.],-1)
        b1=ctx.buffer(v);b2=ctx.buffer(f)
        return (ctx.vertex_array(base,[(b1,'3f 3f 1f 1f 3f 1f','pos','normal','kind','value','pigment','joint')],b2),
                ctx.vertex_array(shadow,[(b1,'3f 12x 1f 16x 1f','pos','kind','joint')],b2),b1,b2)
    def release(group):
        for item in group:
            for buf in item:buf.release()
    sta=[objects(load(k)) for k in ['bed','wall','stones']]
    from canyon11 import valley_mesh
    valley=[objects(valley_mesh())]
    from debris import fault
    for u in units:
        if hasattr(u,'fault'):fault=u.fault
    plates=objects(fault())
    from chips23 import Chips
    chips=Chips();flight23=objects((chips.v,chips.f))
    chunks=objects(grains());skyline=objects(city())
    extras=[]
    for unit in units:
        if hasattr(unit,'assembly'):extras.append(objects(combine(list(unit.assembly().values()))))
    import smoke14
    trim14=objects(combine(list(smoke14.trim_parts().values())))
    from armor16 import cast
    chars=hide_old(cast())
    # V24 chest mesh has two isolated strands that detach in head turns.
    # Remove their triangles before both the shadow and colour passes.
    verts,faces=chars['S_chest']
    strands=(faces>=4080)&(faces<4494)
    if len(verts)!=22981 or not np.all(verts[4080:4494,6]==10) or np.any(strands.any(1)!=strands.all(1)):
        raise ValueError("Check S_chest topology before filtering neck strands")
    chars['S_chest']=(verts,faces[~strands.all(1)])
    pants=Pants();garment=objects((pants.v,pants.f))
    men=[objects(combine([m for k,m in chars.items() if k.startswith(s)])) for s in ['S','G']]
    # Afterimages use the actor mesh itself and a previous arm pose.
    fields=np.load(cache/os.getenv('CLOTH_FIX','')/'fields.npy',mmap_mode='r')
    disp=ctx.buffer(fields)
    disp.bind_to_storage_buffer(4)
    nS=sum(len(m[0]) for k,m in chars.items() if k.startswith('S'))
    for program in (base,shadow):program['vertexOffset'].value=nS
    logo=ctx.texture((1920,1080),1,__import__('impact').stamp())
    logo.use(8);pp['paint'].value=8
    cape=np.load(cache/os.getenv('CAPE13','silk19.npy'),mmap_mode='r')
    clothTex=ctx.texture((33,33),3,dtype='f4')
    clothTex.repeat_x=clothTex.repeat_y=False
    clothTex.filter=(gl.LINEAR,gl.LINEAR)
    clothTex.use(9)
    for pr in [base,shadow]:pr['silk'].value=9
    texs=[noiseTex,groundTex,surf,normal,depth]
    matrices=[lightcam(141.,[0.,51.,12.]),lightcam(8.,[-.5,.41,1.])]
    def draw_shadow(framebuf,mt,objs,do_clear=True):
        framebuf.use()
        if do_clear:framebuf.clear(depth=1.)
        shadow['mvp'].write(matrix(mt))
        for m in objs:m[1].render()
    ctx.enable(gl.DEPTH_TEST)
    def shmap():
        d=ctx.depth_texture((4096,4096));d.compare_func='';d.repeat_x=d.repeat_y=False
        return ctx.framebuffer(depth_attachment=d)
    sf0=shmap();sf1=shmap();sf2=shmap()
    draw_shadow(sf0,matrices[0],sta)
    draw_shadow(sf1,matrices[1],sta)
    texs+=[sf0.depth_attachment,sf2.depth_attachment]
    for i,key in enumerate(['tex','earth','colors','normalBuffer','depth','shadow1','shadow2']):
        texs[i].use(i)
        for shader in [base,pp]:
            if key in shader: shader[key].value=i
    def setval(key,v):
        for shader in [base,shadow,pp]:
            if key in shader:
                if isinstance(v,bytes):shader[key].write(v)
                elif isinstance(v,np.ndarray) and v.ndim==2:shader[key].write(matrix(v))
                else:shader[key].value=v
    setval('vpBig',matrices[0]);setval('vpSmall',matrices[1])
    setval('sun',tuple(sun));setval('size',(float(w),float(h)))
    def sample(t,dx,dy):
        from track24 import poseTime,frame24
        orig=round(t*30.,9)
        tpose=poseTime(orig)
        c=sampleRig(remap(tpose))
        if 517.<t*30.<533.5:c.f=t*30.
        u=min(11951.,max(.0,round(t*60.,9)))
        if not os.getenv('TRIAL14'):travel.set(c,tpose*2.)
        frame24(c,orig)
        n60=min(11951,max(0,int(u+.5)))
        if c.key in (72,553,570,1922,1929,3743,4187,5093):
            a=int(u);b=a if (a+1 in history.keys or a>=11951) else a+1
            indices=[3,12] if c.key==4187 else [3,4,5,12,13,14,25,26,27,34,35,36]
            if c.key in (72,553,570):indices=[34,35,36 if c.key==72 else 37]
            if c.key==3743:indices=list(range(22))
            if c.key==5093:indices=[3,4,5,6,7,12,13,14,15,16]
            m0=history.motion[a,indices];m1=history.motion[b,indices]
            M=m0+(m1-m0)*(u-a)
            B=M[:,:3,:3]
            lens16=np.linalg.norm(B,axis=1,keepdims=True)
            B[:]=B/lens16
            B[:]=B@(.5*(3.*np.eye(3)-B.transpose(0,2,1)@B))*lens16
            c.bones[indices]=M
            if c.key not in (3743,4187,5093):
                for k in (25,34):
                    side='R' if k==25 else 'L'
                    c.G.pose['G_'+side+'fore']=c.bones[k+1]
                    c.G.hands[side+'Wrist']=c.bones[k+2,:3,3]
        # Playback for the edited 60 Hz transforms. Carry every articulated part
        # through the shutter. Hold visibility across substitutions and cuts.
        if c.key in (1298,2574,3262,3316,1922,1929,2020,2058,2069,549,570,582,4609,2178,4641,4895,5267,3560,4379) or (c.key==5093 and 5119.5<c.f<5178.):
            a=int(u);b=a if a+1 in history.keys else min(a+1,11951)
            U,V=history.motion[a],history.motion[b]
            M=U+(V-U)*(u-a)
            mask=U[:,3,3]!=V[:,3,3]
            M[mask]=U[mask]
            A=M[:,:3,:3];L=np.linalg.norm(A,axis=1,keepdims=True)
            A/=np.maximum(L,.0001)
            A[:]=A@(.5*(3.*np.eye(3)-A.transpose(0,2,1)@A))*L
            c.bones[:]=M
            c.S.on=bool(M[1,3,3]);c.G.on=bool(M[23,3,3])
            if c.key==5267:c.drive[22]=face18[n60]
            if c.key==3316 and os.getenv('PASS')=='18':
                for face in (0,22):
                    c.drive[face]=drives18[a,face]+(drives18[b,face]-drives18[a,face])*(u-a)
                for j in (11,20):
                    c.drive[j,:9]=((np.linalg.solve(M[j,:3,:3],M[j-1,:3,:3])-np.eye(3))*.5).ravel()
            if c.key==5093:c.drive[15]=drives18[n60,15]
            if c.key==1298:c.key=1341
            if c.key==3262:c.lines=[];c.flares=[]
            if c.key in (2058,2069):c.dust=[];c.flares=[];c.lines=[]
            if c.key in (1922,1929):c.lines=[];c.flares=[];c.dust=[]
        from direction import stage,acting
        stage(c,orig)
        eye,B,f,focus=c.E,c.B,c.mm,c.focus
        if 553<=c.f<570:
            # Bring the shoulder and back into the low camera, retaining the lead-in.
            eye=eye+B[:,1]*(-.22*20.25*focus/f)+B[:,0]*(-.25*20.25*focus/f)
            B=B@Rz(-.31)
            f*=.84
        if 4581<=c.f<4611:
            eye=eye+B[:,0]*(-.284*20.25*focus/f)+B[:,1]*(.052*20.25*focus/f)
            f*=1.52
        if 2089<=c.f<2106:
            a=(c.f-2089.)/17
            f*=1.015+.15*a
            eye=eye+B[:,1]*((.092*(1.-a)**4+.009*sin(c.f*2.32))*20.25*focus/f)
        if 2312<=c.f<2351:
            from guard23 import guard
            guard(c.bones,eye,B,c.f)
        lens["focus"].value=focus
        n=min(5975,max(0,int(c.f+.5)))
        adjacent=n+(1 if c.f>n else -1)
        diff=abs(n-c.f)
        ci=cues[n] if adjacent<0 or adjacent>=5976 or max(adjacent,n) in marks else cues[n]*(1.-diff)+cues[adjacent]*diff
        setval('beat',tuple(ci[:4]));setval('pan',tuple(ci[4:]))
        for key,value in [('beat',tuple(ci[:4])),('pan',tuple(ci[4:])),('shot',float(c.key))]:
            if key in lens:lens[key].value=value
        S,G=c.S,c.G
        if S.on:
            f0=n60
            f1=max(0,min(11951,f0+(1 if u>f0 else -1)))
            if max(f0,f1) in history.keys or max(f0,f1)>=11952:f1=f0
            clothTex.write(np.ascontiguousarray(cape[f0]+(cape[f1]-cape[f0])*np.float32(abs(u-f0)),dtype='f').tobytes())
        actors=([men[0]] if S.on else [])+([men[1]] if G.on else [])
        if G.on and c.bones[24,3,3]>.5:
            prev=n60 if n60 in history.keys else max(0,n60-1)
            garment[2].write(pants.update(c.bones,history.motion[prev],n60))
            actors.append(garment)
        if c.key in (2862,2889,2965):actors+=extras
        if c.key in (1454,1529):actors+=[trim14]
        env=sta if c.mode not in (1,2) else []
        event,age=emitter(c.f)
        if event[3]>.0:actors.append(chunks)
        if c.key in (910,941,989,2058,2069,2351):actors.append(plates)
        if 999<=c.f<1053:
            flight23[2].write(chips.update(eye,B,f,c.f));actors.append(flight23)
        if c.key==1886:env=[]
        if c.city:env=[sta[0],sta[2],skyline]
        if c.mode==6:env=[]
        if c.key==5775:env=valley
        setval('launch',event);setval('age',age)
        setval('tm',float(t));setval('source',float(c.f));setval('shot',float(c.key))
        PV,historyData=history.get(n60)
        setval('pastVP',PV)
        if 2312<=c.f<2351:
            z=history.motion[max(4624,n60-1)].copy()
            guard(z,eye,B,max(2312.,(n60-1)/2))
            historyData=np.ascontiguousarray(z.transpose(0,2,1)).tobytes()
        setval('pastJoint',historyData)
        setval('residue',.0)
        setval('joints',np.ascontiguousarray(c.bones.transpose(0,2,1)).tobytes())
        dub=6834<=n60<7120 or 7710<=n60<7998 or 8572<=n60<8758
        if dub:c.drive[22]=face18[n60]
        for b20,actor in enumerate((S,G)):
            if not active20[n60,b20]:continue
            j20=22*b20
            ka=int(u);kb=ka if ka+1 in history.keys else min(ka+1,11951)
            va=drives18[ka,j20];vb=drives18[kb,j20]
            c.drive[j20]=va+(vb-va)*(u-ka)
            actor.talk,actor.blink,actor.anger,actor.pupil=map(float,c.drive[j20,:4])
            sl=slice(4*b20,4*b20+4)
            look20=tuple(gaze20[ka,sl]+(gaze20[kb,sl]-gaze20[ka,sl])*(u-ka))
            if b20:c.lookG=look20
            else:c.lookS=look20
        acting(c,orig)
        setval('drive',np.ascontiguousarray(c.drive).tobytes())
        for unit,tag,look in [(0,'S',c.lookS),(22,'G',c.lookG)]:
            values=c.drive[unit]
            base['jaw'+tag+'19'].value=tuple(values[[0,4,5,6]])
            base['lip'+tag+'19'].value=(*values[[7,9,11]],teethG[n60] if dub and unit==22 else look[2])
        setval('lookG',c.lookG);setval('lookS',c.lookS);setval('tech',(c.heat,c.unfold,c.sail,c.air))
        setval('trail',motion.get(c).tobytes())
        if c.key in (750,1922,1929,1969,2020):
            from pursuit18 import trail
            setval('flight',(trail(c) if c.key in (1922,1929) else motion.contrail(c)).tobytes())
        setval('wind',(S.wind,S.sway,c.scar,c.red))
        setval('expressA',(S.talk,S.blink,S.anger,S.pupil));setval('expressB',(G.talk,G.blink,G.anger,G.pupil))
        setval('meta',(float(c.mode),c.flash,c.scan,c.arc))
        setval('status',(c.light,c.speed,c.blast,c.debris))
        fl=np.zeros((6,4),'f');du=np.zeros((8,4),'f');du2=du.copy();bm=np.zeros((12,4),'f')
        for j,p in enumerate(c.flares[:6]):fl[j]=[*p[:3],p[3]*p[4]]
        for j,p in enumerate(c.dust[:8]):du[j]=p[:4];du2[j,0]=p[4]
        for j,p in enumerate(c.lines[:6]):bm[2*j:2*j+2]=np.reshape(p,(2,4))
        setval('spots',fl.tobytes());setval('dustA',du.tobytes());setval('dustB',du2.tobytes());setval('beams',bm.tobytes())
        ctx.enable(gl.DEPTH_TEST)
        ctx.copy_framebuffer(sf2,sf1)
        draw_shadow(sf2,matrices[1],actors,False)
        gb.use();gb.clear()
        vp=projection(eye,B,f,w/h,(2*dx/w,2*dy/h))
        for k,v in [('mvp',vp),('basis',B),('eye',tuple(eye)),('focal',float(f)),('tm',t),('cj',(dx,dy))]:setval(k,v)
        if c.arc>.0:
            pins=np.zeros((6,4),'f')
            if G.on:
                for m,side in enumerate(('R','L')):
                    for j,p in enumerate((G.hands[side+'Shoulder'],G.pose['G_'+side+'fore'][:3,3],G.hands[side+'Wrist'])):
                        h0=vp@np.r_[p,1.]
                        pins[3*m+j,:2]=h0[:2]/max(.045,h0[3])*(.5*w/h,.5)
                        pins[3*m+j,2:]=h0[3],max(.03,min(.31,.096*h/20.*f/max(.14,h0[3])/h))
            setval('pins',pins.tobytes())
        for ob in env+actors:ob[0].render()
        if c.key==2178 and n>2178:
            # Render the moving arm only. Recovery trails expire as soon as the fist stops.
            old=max(4356,n60-2)
            A=history.motion[old].copy()
            A[:,3,3]=0.
            for j in (25,34):
                a=history.motion[old,j+2,:3,3];b=c.bones[j+2,:3,3]
                v=np.linalg.norm(a-b)
                if v<.123:continue
                A[j:j+3,3,3]=1.
            if A[:,3,3].any():
                setval('residue',.044)
                setval('joints',np.ascontiguousarray(A.transpose(0,2,1)).tobytes())
                men[1][0].render()
                setval('residue',.0)
        if c.key==1902 and 1910.5<c.f<1912.5:
            # Re-expose the last intact silhouette. Keep the old cloth, too.
            amount=.987-.083*(c.f-1911.)
            setval('residue',max(.0002,amount))
            setval('joints',np.ascontiguousarray(history.motion[3808].transpose(0,2,1)).tobytes())
            clothTex.write(np.ascontiguousarray(cape[3808]).tobytes())
            men[0][0].render()
            setval('residue',.0)
        if c.key==4609 and 4614.6<c.f<4628.3:
            # The vanishing foreground figure is a second exposure of the 3D pose.
            amount=ramp(4614.6,4617.6,c.f)*(1.-ramp(4619.,4628.3,c.f))*.84
            ghost=history.motion[9238].copy();ghost[:22,:3,3]-=B@np.array([.49,.02,0.])
            history.echo=np.ascontiguousarray(ghost.transpose(0,2,1)).tobytes()
            setval('residue',amount)
            setval('joints',history.echo)
            clothTex.write(np.ascontiguousarray(cape[9238]).tobytes())
            men[0][0].render()
            setval('residue',.0)
        ctx.disable(gl.DEPTH_TEST)
        acc.use()
        ctx.enable(gl.BLEND);ctx.blend_func=(gl.ONE,gl.ONE)
        scr.render(vertices=3)
        ctx.disable(gl.BLEND)

    start=time.time()
    if video:
        dest=out23/os.getenv('VIDEO','picture.mp4')
        args=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','60','-i','pipe:0','-vf','vflip,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-vcodec','libx264','-preset','fast','-crf','15','-threads','10','-g','60','-force_key_frames',os.getenv('FORCED','expr:eq(n,0)'),'-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(dest)]
        enc=subprocess.Popen(args,stdin=subprocess.PIPE)
    try:
        for i,t in enumerate(times):
            acc.use()
            acc.clear()
            count=ss
            if video:
                count=int(os.environ.get('MOVIE_SAMPLES','4'))
                frame=int(t*fps+.0001)
                if count>=3 and (385<=frame<535 or 570<=frame<710 or 815<=frame<870 or 1593<=frame<1683 or 1818<=frame<1969 or 2148<=frame<2312 or 2862<=frame<3128 or 4566<=frame<4950 or 5093<=frame<5210):
                    count=max(count,4)
                if count>=4 and (428<=frame<447 or 486<=frame<534 or 653<=frame<710 or 1868<=frame<1886 or 2178<=frame<2262 or 4611<=frame<4641 or 4895<=frame<4904):
                    count=max(count,6)
            if count==1:jit=[(0.,0.)]
            elif count==2:jit=[(-.25,-.1875),(.25,.1875)]
            elif count==3:jit=[(-.34,-.12),(.105,.34),(.235,-.265)]
            elif count==4:jit=[(-.375,-.125),(.375,.125),(-.125,.375),(.125,-.375)]
            elif count==6:jit=[((x+.5)/6-.5,(y+.5)/6-.5) for x,y in [(1,3),(5,2),(2,0),(3,5),(0,1),(4,4)]]
            else:jit=[(((j+.5)*.754877666+.19)%1.-.5,((j+.5)*.569840291+.39)%1.-.5) for j in range(count)]
            shutter=(.281 if count>=10 else .378)
            if video and (2178<=frame<2262 or 4611<=frame<=4621 or 4895<=frame<4904):shutter=.587 if frame not in (2182,2191,2200,2209,2218,2228,2238,2248,2257,4619,4899) else .187
            if video and 2178<=frame<2262:shutter=.183 if cues[frame,2]>.498 else .271
            if video and 4609<=frame<=4641:shutter=.214
            if video and frame in (4899,4900,4901,4619,4620,2182,2191,2208,2217,2227,2237,2247,2256):shutter=.136
            if video and (428<=frame<447 or 1869<=frame<=1876 or 1922<=frame<=2060 or 2788<=frame<2816):
                shutter=.211 if frame not in (431,440,1872,1931,1937,1942,1948,1954,2042,2797,2802) else .107
            if video and frame in (23,43,81,237,440,494,551,573,581,657,674,857,876,1095,1872,2182,2191,2199,2208,2217,2228,2238,2247,2256):shutter=.078
            if video and 106<=frame<263:shutter=.46
            for j,(dx,dy) in enumerate(jit):
                subt=t+((j+.5)/count-.5)*shutter/fps if video else t
                if video:
                    # Do not straddle the splice. Re-seed velocity and the exposure at the cut.
                    subt=t+(subt-t)*.584
                    if round(t*60) in history.keys:subt=max(subt,t)
                    if round(t*60)+1 in history.keys:subt=min(subt,t)
                sample(subt,dx,dy)
            lens['tm'].value=t
            lens['gate15'].value=gate(t*30.+.0000001,marks) if not os.getenv('FLAT15') else (0.,0.,1.)
            fb.use();glass.render(vertices=3)
            fr=fb.read(components=3,alignment=1)
            if video:
                enc.stdin.write(fr)
            if not video or i%180==0:
                image=Image.frombytes('RGB',(w,h),fr).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                frid=int(round(t*fps))
                if video:image.resize((640,360),Image.Resampling.LANCZOS).save(out23/f'check_{frid:04}.jpg',quality=92)
                else:
                    out=out23/os.getenv('STILLDIR','')
                    out.mkdir(exist_ok=True,parents=True)
                    image.save(out/f'v{frid:04}.png')
            if i%60==0 or i==len(times)-1:print('frame',i,round(t,4),'elapsed',round(time.time()-start,2),flush=True)
    finally:
        if video:
            enc.stdin.close()
            if enc.wait()!=0: raise RuntimeError('FFmpeg failed')
