"""Audit S8 using authorized observation arrays. No simulator dependency."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

def summarize(obs, when):
    # obs[step-1, observer, person] excludes the initial map scan
    seen = obs.any(axis=1)
    first = np.where(seen.any(0), seen.argmax(0)+1, 501)
    assert np.all(when >= first)
    assert all(seen[t-1,j] for j,t in enumerate(when) if t <= 500)
    missed = (first <= 500) & (first < when)
    immediate = (first == when) & (when <= 500)
    later = missed & (when <= 500)
    delays, new = [], 0
    for j in np.flatnonzero(missed):
        times = np.flatnonzero(seen[:,j])
        breaks = np.flatnonzero(np.diff(times)>1)
        if len(breaks):
            a,b = times[0],times[breaks[0]+1]
            delays.append(b-a)
            new += int((obs[b,:,j] & ~obs[a,:,j]).any())
    return first, [immediate.sum(),missed.sum(),later.sum(),(first==501).sum(),len(delays),new],delays

def audit(folder):
    rows, gaps = [], {}
    identical = 0
    for file in sorted(folder.glob('RA60_F*.npz')):
        with np.load(file,allow_pickle=False) as z:
            for m in (0,20):
                for arm in ('G0','G6','W0','W6','mapG6','mapW6','waitW0','waitW6'):
                    k = f'{arm}_{m}_'
                    obs,when,pos = z[k+'obs'],z[k+'when'],z[k+'p']
                    assert obs.shape==(500,10,20) and obs.dtype==bool
                    assert pos.shape==(501,10,2) and when.shape==(20,)
                    first,counts,delays = summarize(obs,when)
                    if arm=='G0':
                        ref = pos,first,when
                    if arm=='mapG6':
                        assert all(np.array_equal(a,b) for a,b in zip(ref,(pos,first,when)))
                        identical += 1
                    gaps.setdefault(arm,[]).extend(delays)
                    rows.append([file.stem,m,arm,*counts])
    assert identical==192
    d=pd.DataFrame(rows,columns='layout share arm immediate missed later unseen returns new'.split())
    assert d.layout.unique().tolist()==[f'RA60_F{l}_{i:02}' for l in [1,2,5,6] for i in range(24)]
    a=d.groupby('arm').sum(numeric_only=True).drop(columns='share')
    a['median']=[np.median(gaps[k]) for k in a.index]
    print(a.to_string())
    rng=np.random.default_rng(601)
    w=np.hstack([rng.multinomial(24,[1/24]*24,20000) for _ in range(4)])/96
    for field in ['immediate','later']:
        x=d.groupby(['layout','arm'])[field].mean().unstack()
        diff=5*(x.W6-x.W0-x.G6+x.G0)
        print(field,diff.mean(),np.quantile(w@diff,[.025,.975]))
if __name__=='__main__':
    audit(Path(sys.argv[1]))
