import json, re, wave, os, time
from pathlib import Path
import numpy as np
import torch, torchaudio
from scipy.io import wavfile
from scipy.signal import resample_poly
from pypinyin import lazy_pinyin
from demucs.apply import apply_model
from demucs.pretrained import get_model

torch.set_num_threads(min(10, os.cpu_count() or 4))
torch.set_num_interop_threads(1)
def vocals():
    cached = Path('voice16.npy')
    if cached.exists(): return np.load(cached)
    sr, data = wavfile.read('mix.wav')
    x = torch.from_numpy(data.T.copy())
    mono = x.mean(0)
    mean, std = mono.mean(), mono.std().clamp_min(1e-8)
    model = get_model('htdemucs').eval()
    t0=time.perf_counter()
    with torch.inference_mode():
        stems = apply_model(model, ((x-mean)/std)[None], shifts=0, split=True, overlap=.25, progress=False)[0]
    vo = (stems[model.sources.index('vocals')]*std+mean).mean(0)
    drums = stems[model.sources.index('drums')].mean(0).numpy()
    beat_sr=100
    def envelope(y):
        n=sr//beat_sr
        frames=y[:len(y)//n*n].reshape(-1,n)
        return np.sqrt(np.mean(frames**2,axis=1))
    np.savez('stem-energy.npz',drums=envelope(drums),voice=envelope(vo.numpy()),bass=envelope(stems[model.sources.index('bass')].mean(0).numpy()))
    v=resample_poly(vo.numpy(),160,441).astype('float32')
    np.save(cached,v)
    print('Separated vocals, seconds:',round(time.perf_counter()-t0,1),flush=True)
    return v

def lines():
    j=json.loads(Path('lyric.json').read_text(encoding='utf-8'))['lrc']['lyric']
    out=[]
    for m in re.finditer(r'(?m)^\[(\d+):([\d.]+)\](.+)$',j):
        out.append({'start':int(m[1])*60+float(m[2]),'text':m[3].strip()})
    return out

def process():
    v=vocals()
    bundle=torchaudio.pipelines.MMS_FA
    model=bundle.get_model(with_star=False).eval()
    vocab=bundle.get_dict(star=None); out=lines()
    for i,ln in enumerate(out):
        text=ln['text']; syms=[c for c in text if '\u3400'<=c<='\u9fff']
        syl=[s.replace('ü','u').replace('v','u') for s in lazy_pinyin(''.join(syms))]
        if len(syl)!=len(syms): raise ValueError((i,syl,syms))
        a=max(0,ln['start']-.38)
        b=min(out[i+1]['start']-.015 if i+1<len(out) else len(v)/16000,ln['start']+6.5)
        xa=max(0,a-.88); xb=min(len(v)/16000,b+.80)
        clip=torch.from_numpy(v[round(xa*16000):round(xb*16000)]).unsqueeze(0)
        with torch.inference_mode(): emission,_=model(clip)
        step=.02
        ia=max(0,round((a-xa)/step)); ib=min(emission.shape[1],round((b-xa)/step))
        emission=emission[:,ia:ib].contiguous()
        tok=[[vocab[c] for c in p if c in vocab] for p in syl]
        targets=torch.tensor([[u for p in tok for u in p]],dtype=torch.int32)
        paths,scores=torchaudio.functional.forced_align(emission,targets,blank=0)
        tokens=torchaudio.functional.merge_tokens(paths[0],scores[0].exp())
        assert len(tokens)==sum(map(len,tok))
        words=[]; k=0
        for c,sp in zip(syms,tok):
            t=tokens[k:k+len(sp)]; k+=len(sp)
            # MMS frames represent 20 ms hops, centered 12.5 ms into their receptive field.
            st=xa+(ia+t[0].start)*step+.0125; en=xa+(ia+t[-1].end)*step+.0125
            words.append({'c':c,'s':round(st,3),'e':round(en,3),'conf':round(float(np.mean([w.score for w in t])),3)})
        ln['words']=words
        print(i, round(ln['start'],2), 'begins',words[0]['s'], 'ends',words[-1]['e'],'onsets',' '.join(f"{w['s']-ln['start']:.2f}" for w in words),'confidence',round(float(np.mean([w['conf'] for w in words])),2),flush=True)
    Path('aligned.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf-8')
if __name__=='__main__': process()

