import numpy as np
from pathlib import Path
import csv
class Jets:
 def __init__(self,cache,motion):
  mesh=np.load(cache/'meshes10.npz')
  sites=[(30,'Rpauldron',(-.014,.001,.094),1.16),
         (30,'Rpauldron',(-.079,-.043,.056),.29),
         (39,'Lpauldron',(.003,.006,.094),.94),
         (39,'Lpauldron',(.085,-.043,.049),.23),
         (25,'Rupper',(-.065,-.012,-.16),.49),
         (26,'Rfore',(-.058,.022,-.025),.81),
         (35,'Lfore',(.028,.036,-.245),.42),
         (35,'Lfore',(.045,.045,-.072),.21)]
  self.j=np.array([b for b,*_ in sites]);self.rate=np.array([a for *_,a in sites])
  self.local=[]
  for b,name,loc,amp in sites:
   v=mesh['G_'+name+'_v'][:,:3]
   i=np.argmin(np.sum((v-np.array(loc))**2,axis=1))
   self.local.append([*v[i],1.])
  self.local=np.asarray(self.local)
  self.prev=np.einsum('ntij,tj->nti',motion[:526,self.j,:3],self.local)
  self.log=[]
 def values(self,joints,t):
  src=np.einsum('tij,tj->ti',joints[self.j,:3],self.local)
  ix=int(np.clip(round(t*60),212,525))
  self.log.append([ix,*src.ravel()])
  out=np.zeros((3,8,4),'f')
  out[0,:,:3]=src;out[0,:,3]=self.rate
  for k,age in enumerate([10,24],1):
   delta=self.prev[max(212,ix-age)]-self.prev[ix]
   out[k,:,:3]=src+delta
  return out.tobytes()
 def save(self,folder):
  with open(folder/'steam_sources.csv','w',encoding='utf-8-sig',newline='') as f:
   w=csv.writer(f);w.writerow(['frame']+[name+'_'+axis for name in ['Rcap','Rseam','Lcap','Lseam','Rupper','Relbow','Lwrist','Lelbow']for axis in 'xyz']);w.writerows(self.log)
