"""Chest-space solutions for Genos. The elbow leads the draw to the back,
the wrist remains ahead of the elbow, and the thumb turns with the forearm.
Use bone-local axes of the animated rib cage, not camera axes.
"""
from rig import V, norm, track, ramp, mix, tr, bones
from hands10 import put
import numpy as np

def place(c,j,e0,w0,kn,palm,offset):
    b=c.bones
    k=next(i for i in (j+2,j+3,j+4) if b[i,3,3]>.5)
    C=b[23,:3,3].astype(float)
    R=norm(b[23,:3,:3].astype(float).T).T
    s=b[j,:3,3].astype(float)+R@offset
    v=44 if j==25 else 59
    b[v:v+2,:3,3]+=s-b[j+5,:3,3]
    b[j,:3,3]=b[j+5,:3,3]=s
    e=s+.316*norm(C+R@e0-s)
    u=norm(e-s)
    d=norm(C+R@w0-e)
    # Leave space between the thick armoured cuffs even at maximum draw.
    # Enforce a real elbow hinge rather than overbending to reach the mark.
    limit=np.cos(np.deg2rad(141. if c.key==0 else 136.))
    z=d@u
    if z<limit:
        d=limit*u+np.sqrt(1.-limit*limit)*norm(d-z*u)
    w=e+.283*d
    put(c,j,w,None,R@kn,R@palm,elbow=e)
    if b[v+14,3,3]>.5:
        # Knuckle shells are children of the newly solved hand.
        b[v+14]=b[k]@tr(V(0,.001,0),np.diag([1.025,1.018,1.032]))
    if c.G.on:
        t='R' if j==25 else 'L'
        for n in (j,j+1,j+5,k):c.G.pose[bones[n]]=b[n]
        c.G.hands[t+'Shoulder']=s
        c.G.hands[t+'Wrist']=w
        c.G.hands[-1 if j==25 else 1]=w-.121*b[k,:3,2]

def pose(c):
    f,i=c.f,c.key
    if i==0 and f>=38.:
        # Shoulder retreats first. Keep the closing knuckles up through the
        # accent, then let the elbow brake behind the ribs.
        a=ramp(38.,49.,f)
        e=track(f,(38.,.320,-.212,-.437),(41.,.313,-.167,-.478),
                      (44.,.270,-.029,-.524),(46.,.266,.111,-.525),
                      (50.,.208,.167,-.524),(56.,.213,.141,-.534),(72.,.211,.146,-.534))
        w=track(f,(38.,.070,-.333,-.378),(41.,.112,-.357,-.369),
                      (44.,.188,-.244,-.345),(46.,.271,-.111,-.363),
                      (50.,.275,-.088,-.384),(56.,.265,-.107,-.385),(72.,.264,-.107,-.388))
        kn=track(f,(38.,-.539,-.753,.378),(41.,-.406,-.768,.508),
                       (44.,-.175,-.631,.791),(46.,.104,-.815,.629),
                       (50.,.229,-.886,.381),(56.,.237,-.849,.448))
        palm=track(f,(38.,.117,.378,.918),(43.,-.071,.617,.748),
                         (50.,-.671,.351,.637),(56.,-.718,.181,.591))
        place(c,34,e,w,kn,palm,V(.007,.045,.005)*a)
        c.E+=c.B@V(.021,-.004,.032)*a
    elif i in (106,182):
        a=ramp(106.,174.,f)
        e=V(.259+.006*a,.191,-.536)
        w=V(.321,-.056,-.428)
        place(c,34,e,w,V(.302,-.846,.523),V(-.797,.14,.531),V(.007,.014,.003))
        c.E+=c.B@V(.021-.010*a,-.014*(1.-a),.008)
    elif i in (297,363):
        # Crouch against the jets. Let the elbows flare but keep the fists
        # ahead of each elbow in the sagittal plane.
        a=ramp(300.,357.,f)
        b=ramp(358.,390.,f)
        for j,s in ((25,-1),(34,1)):
            m=V(s,1.,1.)
            e=V(.329+.018*a,.168+.054*b,-.459+.039*b)
            w=V(.283-.028*a,-.087+.046*b,-.526+.119*b)
            place(c,j,e*m,w*m,(w-e)*m,V(-.88,-.06,.316)*m,V(0,0,0))
    elif i==428:
        # A short, broad silhouette. The original pole passed over its
        # singularity and flipped the elbow vertically in a single frame.
        a=ramp(430.,440.,f)
        e=V(-.545,.064-.083*a,-.283-.062*a)
        w=V(-.811,.023-.107*a,-.235-.058*a)
        place(c,25,e,w,w-e,V(.0,-.347,-.941),V(0,0,0))
    elif i in (1082,1093):
        # Recoil, free arm tucked in. The active beam hand is untouched.
        a=ramp(1089.,1101.,f)
        b=ramp(1104.,1125.,f)
        e=V(-.293-.02*a,.159+.039*a,-.481+.034*a)
        w=V(-.324,-.119+.018*a,-.425+.031*a-.027*b)
        place(c,25,e,w,w-e,V(.615,.25,.852),V(0,0,0))
    elif i in (1593,1652,1677):
        # The loading stroke tucks both fists down and the elbows go aft.
        # They sweep forward before lifting to the high guard.
        for j,s in ((25,-1),(34,1)):
            t=f-.55*s
            mirror=V(s,1.,1.)
            e=track(t,(1593.,.351,-.051,-.508),(1604.,.348,.039,-.499),
                 (1617.,.329,.199,-.361),(1648.,.314,.211,-.338),
                 (1657.,.307,.156,-.391),(1661.,.311,-.124,-.393),
                 (1666.,.212,-.272,-.084),(1675.,.201,-.255,-.078),
                 (1679.,.311,-.181,-.213),(1682.,.346,-.072,-.415))
            w=track(t,(1593.,.323,-.324,-.433),(1604.,.311,-.232,-.465),
                 (1617.,.322,-.071,-.334),(1648.,.329,-.057,-.354),
                 (1657.,.346,-.101,-.424),(1661.,.336,-.331,-.222),
                 (1666.,.202,-.248,.186),(1675.,.199,-.231,.192),
                 (1679.,.328,-.407,-.179),(1682.,.345,-.205,-.638))
            if s==1:
                k=ramp(1597.,1615.,t)
                e=mix(V(.303,-.319,-.154),e,k)
                w=mix(V(.277,-.494,.067),w,k)
            palm=track(t,(1593.,-.894,-.17,-.431),(1616.,-.712,-.14,.361),
                        (1656.,-.822,-.118,.406),(1665.,-.886,.561,.011),(1682.,-.829,.523,.015))
            if s==1:palm=mix(V(.318,-.691,-.721),palm,ramp(1595.,1616.,t))
            place(c,j,e*mirror,w*mirror,(w-e)*mirror,palm*mirror,V(0,0,0))
        from eighth import lens
        if i==1593:
            c.E+=c.B@V(.008,-.039,.016)*(1.-ramp(1594.,1616.,f))
        if i==1652:
            a=ramp(1658.,1669.,f)
            lens(c,c.G.head+V(0,-.089,.058-.051*a),[.021,-1.,-.15-.488*a],.812+.085*a,49.,.011)
        if i==1677:
            a=ramp(1677.,1682.,f)
            lens(c,c.G.hands['RShoulder']+V(-.048,-.042,-.029-.113*a),[.743,-1.,-.911],.655,49.,-.419)
    return c
