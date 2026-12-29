from pathlib import Path
import numpy as np,pandas as pd
root=Path(__file__).resolve().parent
rng=np.random.default_rng(601)
w=np.hstack([rng.multinomial(24,[1/24]*24,20000) for _ in range(4)])/96
def ci(x):
 return '%.2f [%.2f, %.2f]'%(x.mean(),*np.quantile(w@x,[.025,.975]))
def load(file):
 d=pd.read_csv(root/file).sort_values(['layout','shared','arm','radius'])
 assert len(d)==768 and not d.duplicated(['layout','shared','arm','radius']).any()
 assert d.layout.unique().tolist()==[f'RA60_F{l}_{i:02}' for l in [1,2,5,6] for i in range(24)]
 assert np.array_equal(d.shared.values.reshape(96,8),np.tile([0]*4+[20]*4,(96,1)))
 assert (d.arm+d.radius.astype(str)).tolist()==['G0','G6','W0','W6']*192
 t=d[[f'T{i}' for i in range(20)]].values.reshape(96,2,4,20)
 s=d[[f'L{i}' for i in range(10)]].min(axis=1).values.reshape(96,2,4)
 assert (t>=1).all() and (t<=501).all()
 return t,s
def score(t,s,h):
 h=s if h=='limit' else s.min(2,keepdims=True) if h=='matched' else np.full_like(s,h)
 return (t<=h[...,None]).mean(3)*100,np.broadcast_to(h,s.shape)
def D(x):
 return x[...,3]-x[...,2]-x[...,1]+x[...,0]
def diff(x):return x[:,3]-x[:,2],x[:,1]-x[:,0],D(x)
ts={};rows=[];curves=[]
for name,file in [('persistent','cohort60.csv'),('redraw','cohort61.csv'),('wait','wait.csv'),('mid','mid.csv'),('seed','seed.csv'),('nomaps','nomaps.csv')]:
 if not (root/file).exists():
  if name in ['persistent','redraw']:raise FileNotFoundError(file)
  print('Skipping optional',file);continue
 t,s=load(file)
 ts[name]={}
 for h in [284,500,'limit','matched']:
  y,hz=score(t,s,h)
  x=y.mean(1);ts[name][h]=D(x)
  print(name,h,*map(ci,diff(x)))
  for k in [2,3,0,1]:
   rows.append([name,h,['G0','G6','W0','W6'][k],ci(x[:,k]),ci(hz.mean(1)[:,k])])
  if name=='persistent':
   for m in range(2):print('camera',m,*map(ci,diff(y[:,m])))
 if name in ['persistent','redraw']:
  y=np.array([score(t,s,h)[0].mean(1) for h in range(1,501)])
  a,b=y[:,:,3]-y[:,:,2],y[:,:,1]-y[:,:,0];v=a-b
  for start in range(0,500,50):
   q=np.quantile(w@v[start:start+50].T,[.025,.975],axis=0)
   for j in range(50):
    i=start+j;curves.append([name,i+1,a[i].mean(),b[i].mean(),v[i].mean(),*q[:,j]])
a=ts['persistent']
for name,b in list(ts.items())[1:]:
 print('original minus',name,*(ci(a[k]-b[k]) for k in [284,500]),'growth difference',ci((a[500]-a[284])-(b[500]-b[284])),'own growth',ci(b[500]-b[284]))
print('persistent growth',ci(a[500]-a[284]))
pd.DataFrame(rows,columns=['model','rule','arm','rate','duration']).to_csv(root/'absolute.csv',index=False)
pd.DataFrame(curves,columns=['model','step','W','G','D','lo','hi']).to_csv(root/'figure4.csv',index=False)

