"""Finger pose keys, plus a shared rigid-direction helper."""
import numpy as np
from scipy.spatial.transform import Rotation

def aim(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b)
    cross=np.cross(a,b)
    return Rotation.from_quat([*cross,1.+a@b]).as_matrix()

def grasp(v,t,sgn):
    from hands10 import motion
    return motion(v,sgn)
