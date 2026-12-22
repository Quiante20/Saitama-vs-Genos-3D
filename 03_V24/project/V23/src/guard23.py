import numpy as np
from rig import axis,tr,norm
from scipy.interpolate import PchipInterpolator
# Wrist recoil, in camera coordinates. The elbow is solved at true link lengths.
path=PchipInterpolator([2312.,2316.,2320.,2324.,2330.,2344.,2351.],
 [[-.207,-.16,-.85],[-.086,-.072,-.778],[.071,.014,-.761],[.137,.082,-.803],[.158,.091,-.838],[.154,.103,-.865],[.148,.109,-.876]])
def guard(m,eye,B,f):
 w=eye+B@path(f)
 a=m[34,:3,3].copy()
 D=norm(w-a)
 d=np.clip(np.linalg.norm(w-a),.088,.593)
 w=a+D*d
 pole=B@np.array([1.,.44,.11])
 side=norm(pole-D*(D@pole))
 run=(d*d+.316**2-.283**2)/(2*d)
 e=a+run*D+np.sqrt(max(0.,.316**2-run**2))*side
 plane=norm(np.cross(e-a,w-e))
 m[34]=tr(a,axis(a,e,plane));m[35]=tr(e,axis(e,w,plane))
 H=norm(norm(w-e)*.39+B@np.array([-.87,-.34,.04])*.61)
 m[36]=tr(w,axis(w,w+H,B[:,1]))
