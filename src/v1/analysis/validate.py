import json, re, hashlib, sys
from pathlib import Path
from PIL import Image
from scipy.io import wavfile
import numpy as np

root=Path(sys.argv[1])
lines=json.loads(Path('aligned.json').read_text(encoding='utf8'))
raw=json.loads(Path('lyric.json').read_text(encoding='utf8'))['lrc']['lyric']
off=[r.split(']',1)[1].strip() for r in raw.splitlines() if r.startswith('[')]
assert len(lines)==len(off)
parsed=[r for r in Path('synced.lrc').read_text(encoding='utf8').splitlines() if re.match(r'^\[\d+:',r)]
assert len(parsed)==len(off)
yrc=[]
total=0
prior=-1
for ln,enh,orig in zip(lines,parsed,off):
    assert re.sub(r'<\d+:\d+\.\d+>','',enh.split(']',1)[1])==orig
    words=ln['words'];start=round(words[0]['s']*1000);end=round(words[-1]['e']*1000)
    assert prior<start<end; prior=end
    toks=[]
    j=0
    for ch in ln['text']:
        if not ('\u3400'<=ch<='\u9fff'):
            if toks:toks[-1]+=ch
            continue
        w=words[j];assert w['c']==ch
        ws=round(w['s']*1000); we=round(words[j+1]['s']*1000) if j+1<len(words) else end
        assert ws<we
        toks.append(f'({ws},{we-ws},0)'+ch);j+=1
    assert j==len(words);total+=j
    yrc.append(f'[{start},{end-start}]'+''.join(toks))
yc='\r\n'.join(yrc)+'\r\n'
assert [re.sub(r'\(\d+,\d+,0\)','',s.split(']',1)[1]) for s in yrc]==off
Path('synced.yrc').write_bytes(yc.encode('utf8'))
print('Validated synchronized lines',len(off),'ideographs',total,'last release',prior)
assets={'orig-720.mp4':'video/张卡斯 - 窗（洛天依）[B站原版].mp4','netease.mp3':'music/张卡斯、洛天依 - 窗.mp3','bili_cover.jpg':'image/窗 - B站视频封面.jpg','music_cover.jpg':'image/窗 - 网易云专辑封面.jpg','synced.lrc':'lyric/张卡斯、洛天依 - 窗（逐字·人声对齐）.lrc'}
for src,dst in assets.items():
    p=Path(src); d=root/dst
    assert hashlib.file_digest(p.open('rb'),'sha256').digest()==hashlib.file_digest(d.open('rb'),'sha256').digest()
    if p.suffix=='.jpg':
        with Image.open(d) as im: print('Cover',im.size);im.verify()
print('Source downloads and files matched.')

