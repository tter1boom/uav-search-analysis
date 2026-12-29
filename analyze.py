"""Recompute local-trace study estimates from mission endpoints. No flight code."""
from pathlib import Path
import pandas as pd
import numpy as np
base=Path(__file__).resolve().parent
def weights(n,seed):
 rng=np.random.default_rng(seed)
 return np.hstack([rng.multinomial(n,[1/n]*n,20000) for _ in range(4)])/(4*n)
def report(x,alpha=.05):
 return np.round([x.mean(),*np.quantile(w@x,[alpha/2,1-alpha/2])],4)
def read(n):
 d=pd.read_csv(base/f'cohort{n}.csv')
 assert len(d)=={56:192,57:960,60:768,61:768}[n]
 assert not d.duplicated(['layout','seed','arm','radius','shared']).any()
 nlab=24 if n in [60,61] else 12
 prefix={56:'ST56',57:'TE57',60:'RA60',61:'RA60'}[n]
 assert sorted(d.layout.unique())==[f'{prefix}_F{l}_{j:02}' for l in [1,2,5,6] for j in range(nlab)]
 assert (d.groupby('layout').size()==len(d)//(4*nlab)).all()
 return d,d.filter(regex='^T').values
w=weights(12,5701)
d,t=read(57)
d['rmst']=np.minimum(t,500).mean(1);d['cap']=t.mean(1);d['found']=100*(t<=500).mean(1)
d['residual']=d.cap-d['first']
print(d.groupby('arm')[['rmst','cap','first','found','early','moves','unassigned']].mean().round(3).to_string())
for k in ['rmst','cap','first','residual','found','early','moves']:
 z=d.groupby(['layout','arm'])[k].mean().unstack()
 print(k,report(z.W-z.G,.025 if k in ['cap','found'] else .05))
 if k=='rmst':
  print('faster',sum(z.W<z.G))
  for a in 'WG':print(a,'detected only',t[(d.arm==a).values][t[(d.arm==a).values]<=500].mean())
for n in [60,56,61]:
 if not (base/f'cohort{n}.csv').exists():continue
 d,t=read(n);w=weights(24,601) if n!=56 else weights(12,5701)
 d['id']=d.arm+d.radius.astype(str)
 d['stop']=d.filter(regex='^L').min(axis=1)
 def pivot(k):return d.groupby(['layout','id'])[k].mean().unstack()
 if n==60:
  for k,a in d.groupby('id'):
   lim=a.filter(regex='^L').values;ties=lim==lim.min(1)[:,None]
   print(k,a.stop.mean(),a.stop.median(),a.stop.min(),a.stop.max(),(ties.sum(1)>1).sum(),ties.sum(0))
  z=pivot('stop');print('stop',report(z.W6-z.G6),report(z.W0-z.G0))
 for k in ([500,'own','matched',284,350,400,450] if n==60 else [500]):
  h=d.stop.values[:,None] if k=='own' else d.groupby(['layout','shared']).stop.transform('min').values[:,None] if k=='matched' else k
  d['rate']=(t<=h).mean(1)*100
  z=pivot('rate');x=z.W6-z.W0;y=z.G6-z.G0
  if k==500:ref=x-y
  print(n,k,np.round(np.mean(h),3),report(x),report(y),report(x-y),report(x-y-ref))
