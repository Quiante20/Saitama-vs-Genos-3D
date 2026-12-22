"""Master image gate. Pan impulses use picture heights, evaluated at 60 Hz.
Relieve the camera before rig evaluation, then transform the composed optical image once.
"""
import math
from bisect import bisect_right
# f, amplitude in 1080p pixels, falloff in reference ticks, dominant rate
pulses={
  297: [(354,1.64,7,1.)],
  363: [(373,3.8,8,.91),(385.5,6.,7,1.2)],
  395: [(398.,8.,12,1.09),(407.,10.1,11,.97),(417.,4.,7,1.3)],
  428: [(431.5,5.3,6,1.)],
  477: [(483.,2.7,4,1.)],
  815: [(830.,1.1,5,1.)],840:[(841.,1.23,6,1.)],
  1082:[(1084.,3.8,6,.9)],1093:[(1094.,5.8,9,1.14),(1107.,1.9,10,1.)],
  1136:[(1136,5.2,12,1.)],1147:[(1149,4.7,8,1.)],
  1166:[(1169.,6.6,9,.9)],1175:[(1176.,4.2,8,.93)],
  1929:[(1942.,2.4,7.,1.)],
  2020:[(2042.,4.7,7.,1.)],2058:[(2066.,7.,7.,1.)],2069:[(2070.,7.,8.,1.),(2081.,3.,6.,1.)],
  2148:[(2158.,7.8,8.,.84)],
  2178:[(t,3.3 if t!=2256 else 4.69,2.41,1.35) for t in [2182,2191,2200,2209,2218,2228,2238,2248,2256]],
  2260:[(2264.,8.7,11.,1.),(2284.,2.71,11.,1.)],
  2788:[(2800.,5.63,5.,1.32)],
  2965:[(2967.,12.6,13.,1.),(2975.,6.42,12.,.941),(2987.,4.71,11.,1.08),(3001.,2.17,10.,1.37),(3014.,1.3,7.,1.)],
  3026:[(3026.,2.74,17.,1.),(3077.,4.96,7.,1.18)],
  3256:[(3260.,4.,4.,1.)],3262:[(3266.,5.16,9.,1.)],
  4090:[(4101.,3.51,6.,1.)],4950:[(4951.,6.3,14.,1.)]
}
def gate(t,marks):
    j=bisect_right(marks,t)-1
    from cuts import codes
    a=codes[j];events=pulses.get(a)
    if not events:return (0.,0.,1.)
    end=marks[j+1]
    x=y=0.
    for no,(f,g,r,k) in enumerate(events):
        d=t-f
        q=((d/max(1.,r*.27))**2 if d<0 else d/r*1.48)
        amp=math.exp(-q)*g
        z=d*k
        x+=amp*(.53*math.sin(1.21*z+.52*no)-.29*math.cos(.624*z)+.18*math.sin(2.52*z))
        y+=amp*(.61*math.cos(1.38*z+.23*no)+.262*math.cos(.732*z+.21*no)+.127*math.sin(2.066*z))
    if a==1147 and t>1164.5:return (0.,0.,1.)
    if a==1166 and t<1167.:return (0.,0.,1.)
    gain=1.04*max(g for _,g,_,_ in events)
    # Reserve the same guard band for the entire take, independent of the oscillation.
    return (x/1080.,y/1080.,1.+(2.64*gain+1.42)/1080.)
def store_gate(folder,marks):
    import numpy as np
    A=np.asarray([gate(i*.5,marks) for i in range(11952)])
    bounds=np.array([16/9,1.])*0.5
    margin=(bounds-bounds/A[:,2,None]-abs(A[:,:2]))*1080
    assert margin.min()>=-1.e-7
    print('shake range, px',np.round(abs(A[:,:2]).max(0)*1080,3),'edge margin, px',round(margin[A[:,2]>1].min(),3))
    np.save(folder/'gate15.npy',A)
