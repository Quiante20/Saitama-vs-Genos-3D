"""Tailor the suit in bone space, retaining both pivots, the sewn cuff and the wrist."""
from world import normals
import numpy as np

def lean(parts):
    for side in 'LR':
        # Radius of each 21-vertex ring along the humerus, elbow to shoulder.
        # Round olecranon, narrow distal third, a low biceps belly, and one continuous cap.
        v,f=parts['S_'+side+'upper']
        p=v[:,:3]
        r=np.hypot(p[:,0],p[:,1])[:,None]
        ring=np.array([24,33,38.9,40.2,39.6,40.5,42.6,45.0,47.8,50.2,51.3,51.9,
                      53.8,57.1,60.4,62.9,63.8,63,61.6,58.8,53.3,45,33.6,25.8])
        assert len(p)==len(ring)*21
        target=np.repeat(ring,21)[:,None]*.001
        p[:,:2]*=target/np.maximum(1.e-5,r)
        belly=np.exp(-((p[:,2]+.151)/.073)**2)
        p[:,1]*=1.+.045*belly
        p[:,1]-=.0018*belly
        v[:,3:6]=normals(p,f)
        v,f=parts['S_'+side+'fore']
        p=v[:,:3]
        s=-p[:,2]*1000
        taper=np.interp(s,[-25,-6,10,35,62,88,123,163,205,244,281],[.71,.75,.774,.82,.856,.864,.874,.884,.91,.96,1.])
        p[:,:2]*=taper[:,None]
        v[:,3:6]=normals(p,f)
    return parts
