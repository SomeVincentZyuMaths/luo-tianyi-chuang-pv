from pathlib import Path
import numpy as np,json
from scipy.ndimage import gaussian_filter1d, median_filter
d=np.load('voice16.npy'); hop=160;v=d[:len(d)//hop*hop].reshape(-1,hop)
db=20*np.log10(np.maximum(1e-7,np.sqrt(np.mean(v*v,axis=1))))
db=gaussian_filter1d(median_filter(db,5),2)
lines=json.loads(Path('aligned.json').read_text(encoding='utf-8'))
for i,ln in enumerate(lines):
    w=ln['words'][-1]; s=w['s']; prev=w['e']; maxend=lines[i+1]['start']-.085 if i+1<len(lines) else 148.5
    stop=min(maxend,s+5.84)
    hi=np.quantile(db[int((s+.04)*100):int(min(s+.68,stop)*100)],.80)
    thresh=max(-42.,hi-19.0)
    low=db<thresh
    begin=max(s+.15,min(prev-.12,stop-.20)); end=None
    for k in range(max(0,round(begin*100)),min(len(db)-15,round(stop*100))):
        if np.sum(low[k:k+15])>=14:
            end=k/100;break
    if end is None: end=stop
    end=max(s+.12,min(maxend,max(prev,end))) if prev<maxend else maxend
    w['e']=round(end,3)
    print(i,round(prev,2),'->',round(w['e'],2))
Path('aligned.json').write_text(json.dumps(lines,ensure_ascii=False,indent=1),encoding='utf8')

