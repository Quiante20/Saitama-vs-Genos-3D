"""Procedural alternative to the broadcast title insert. No source pixels."""
import numpy as np

def stamp():
    y,x=np.mgrid[-540:540,-960:960].astype('f')
    x+=y*.19
    a=np.arctan2(y,x)
    r=np.hypot(x*.83,y)
    rng=np.random.default_rng(173)
    edge=328+42*np.sin(a*3.2)+7*np.cos(a*19)+rng.normal(0,8,r.shape)
    ring=np.abs(r-edge)<(21+18*np.cos(a-1))
    slash=(abs(y-.49*x)<26)*(np.abs(x)<559)
    return np.ascontiguousarray((ring|slash)*235,dtype='u1')
