"""Flashback blocking in the same 30 Hz source coordinates as the rest of the scene."""
from rig import V,Ry,Rz,tr,bones,ramp,pulse
from eighth import portrait

def blocklab(c):
    s,g,f=c.S,c.G,c.f
    if c.key==3999:
        # Set the flying pose in the character's upright space. Turn the whole
        # solved skeleton about the hips later, including the mechanical parts.
        u=ramp(4001.,4052.,f)
        k=pulse(f-4006.,4.2)
        g.absA.clear();g.absL.clear()
        g.set(-1.529,.048,-1.274,1.045,-.153,-.106,.083)
        g.look(.214,.235,-.106)
        g.leg(1,.232,.717,.832,-.274,.114)
        g.leg(-1,.238,.009,.267,.386,.111)
        g.arm(1,.213,-.339,-.048,1);g.arm(-1,-.177,.322,-.286)
        s.absA.clear();s.absL.clear()
        s.set(1.431,-.23,-2.299,.842,.604-.138*u,-.141+.271*u,.083)
        s.look(.232,-.126+.114*u,-.077)
        s.arm(-1,-.197,-.536,-.052-.108*u)
        s.arm(1,.232,.316,-.439+.028*u)
        s.leg(-1,.235,-.147);s.leg(1,.211,.183)
        s.wind=.332+.457*k-.176*u
        s.sway=-.356
        c.dust.clear()
    elif c.key==4051:
        s.talk=.0
    elif c.key==4090:
        # Hold on the shoulder line while following the energy peak.
        g.p[2]-=.183
        c.flares.clear();c.lines.clear();c.arc=.0

def finishlab(c):
    if c.key==3999:
        g=c.G
        age=ramp(3999.,4051.,c.f)
        R=Rz(.113)@Ry(3.084+.064*age)
        # A rigid world change preserves the solved knee and elbow angles.
        pivot=g.p.copy()
        offset=V(.015+.103*age,.0,-.024-.037*age)
        offset+=V(.064,-.361,-.172)
        T=tr(pivot-R@pivot+offset,R)
        for i,name in enumerate(bones):
            if name.startswith('G_') and c.bones[i,3,3]>.5:
                c.bones[i]=T@c.bones[i]
        for name,mat in g.pose.items():
            g.pose[name]=T@mat
        def tx(p):
            return R@(p-pivot)+pivot+offset
        for key,pos in g.hands.items():
            g.hands[key]=tx(pos)
        g.p,g.head,g.anchor=map(tx,(g.p,g.head,g.anchor))
        g.HR,g.axes,g.flat=R@g.HR,R@g.axes,R@g.flat
        # Set the lead shoulder against the sky. The entire character comes
        # towards camera as one rigid unit, maintaining all joint anchors.
        S=c.S
        shift=V(-.131,-.541,-.244)
        for j in range(22):
            if c.bones[j,3,3]>.5:c.bones[j,:3,3]+=shift
        for m in S.pose.values():m[:3,3]+=shift
        for k in S.hands:S.hands[k]=S.hands[k]+shift
        S.p,S.head,S.anchor=S.p+shift,S.head+shift,S.anchor+shift
    elif c.key==4051:
        portrait(c,c.S,.418-.026*c.progress,+.022,-.026,1.479,-.049,.016,58.)
        c.E+=.063*c.B[:,0]-.016*c.B[:,1]
        c.mm*=1.13
    elif c.key==4127:
        u=ramp(4130.,4161.,c.f)
        portrait(c,c.S,.488-.057*u,-.009,-.013,.079,-.089,-.156+.074*u,39.)
    return c
