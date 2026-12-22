"""Palette and local meshes. Mesh columns XYZ, normal, id, shader factor, pigment, bone."""
from world import *
from functools import lru_cache
spec={'Skin':('edb791',.53,0.),'SkinB':('ffdeba',.502,0.),'Eyes':('ffffff',.48,0.),'Ink':('271820',.67,0.),'Stud':('a7acbc',.21,.91),'Shade':('794633',.74,0.),'Brow':('453225',.616,0.),
'Hair':('fff3d1',.46,.116),'Root':('795430',.43,.09),'Fiber':('ffedc7',.36,.25),
'Boot':('181625',.61,.19),'Carbon':('181a25',.339,.468),'Gold':('e38c38',.252,.88),'Brass':('fcc373',.214,.79),
'Plate':('353443',.204,.872),'Chrome':('9ba4bc',.246,.953),'Trim':('575868',.188,.8),'Edge':('151722',.183,.739),'Haze':('3d4155',.372,.784),
'Fire':('ff7209',.33,0.),'Core':('ffda79',.271,0.),'Top':('f0f4fa',.65,.0),'Cloak':('fffdf5',.607,.0),'Tack':('e7e3dd',.607,.0),'Suit':('ffbd13',.559,.0),'Seam':('af661d',.581,.0),'Buckle':('272731',.294,.685),'White':('ffffff',.35,.14),'Glove':('ce2222',.34,.121),'Crimson':('821521',.42,.112),'Sole':('151420',.54,.014),'Denim':('292736',.49,.125),'Mouth':('390f18',.81,0.),'Cape':('fffdf9',.68,0.),'Burn':('ff7e0e',.31,0.),'Eddy':('ffcb51',.24,.11)}
names=list(spec)
joints=['head','chest','pelvis']+[s+x for s in 'RL' for x in ['upper','fore','hand','open','point','pauldron','thigh','shin','boot']]+['cloth']
bones=['S_'+k for k in joints]+['G_'+k for k in joints]
for side in 'RL':
    for piece,num in [('vanes',2),('shutter',6),('pod',6)]:
        bones.extend(['G_'+side+piece+str(j) for j in range(num)])
    bones.append('G_'+side+'visor')
def idx(k):return 10+names.index(k)
def linear(k):
    return (np.array(list(bytes.fromhex(spec[k][0])))/255.)**2.2
def make(m,basecol,unit):
    v,f=m
    return np.column_stack((v,np.broadcast_to(basecol,(len(v),3)),np.full(len(v),unit))).astype('f'),f
@lru_cache(None)
def actors():
    parts={k:[] for k in bones}
    with np.load(cache/'sculpt.npz') as data:
        for key in data.files:
            if not key.endswith('_p'):continue
            k=key[:-2]; who,part,M=k.split('_')
            i=who+'_'+part
            if M=='Skin' and who=='G':M='SkinB'
            v=data[key];f=data[k+'_f'];c=data[k+'_c']
            rgb=linear(M)*np.maximum(c,0.)**2.2
            if M=='Mouth':rgb=c
            if part=='head':
                from face9 import recut_head
                v,rgb=recut_head(who,M,v,rgb)
            parts[i].append(make(mesh(v,f,idx(M),spec[M][2]),rgb,bones.index(i)))
    # parameter surface. uv retained in XYZ and evaluated in garment space
    t,x=np.meshgrid(np.linspace(0.,1.,65),np.linspace(-1.,1.,73),indexing='ij')
    v=np.stack([x,t,x*0.],axis=-1)
    f=grid(len(v),v.shape[1])
    parts['S_cloth']=[make(mesh(v,f,idx('Cape')),linear('Cape'),bones.index('S_cloth'))]
    from hands10 import sculpt
    from boots10 import shoes
    from form11 import lean
    from ankle12 import shoes as shoes12
    return shoes12(lean(shoes(sculpt({k:combine(v) for k,v in parts.items() if v}))))
if __name__=='__main__':
    print(list(enumerate(names,10)));print(len(bones),list(enumerate(joints)))
    d=actors();print(sum(len(m[1]) for m in d.values()),len(d))
