"""Original night-sky artwork, vector reflection, and measured audio controls."""
from pathlib import Path
import math
import re
import subprocess

import numpy as np
from PIL import Image, ImageDraw

FPS = 60
DURATION = 148.608979
FRAMES = math.ceil(FPS * DURATION)


def sky_image():
    width, height = 3072, 1536
    rng = np.random.default_rng(19731)
    x = (np.arange(width, dtype='f4')[None, :] / width - .5) * (2*np.pi)
    lat = (.5 - np.arange(height, dtype='f4')[:, None] / height)*np.pi
    def cloud(sz):
        field = rng.integers(0, 256, (sz, sz*2), dtype='u1')
        field[:, -1] = field[:, 0]
        img = Image.fromarray(field).resize((width, height), Image.Resampling.BICUBIC)
        return np.asarray(img, dtype='f4') / 255
    noise = .53*cloud(13) + .27*cloud(34) + .14*cloud(91) + .06*cloud(245)
    grad = np.clip((lat + .035)/.73, 0, 1)**.64
    horizon = np.array([178, 146, 158], dtype='f4')
    zenith = np.array([34, 29, 65], dtype='f4')
    rgb = horizon + (zenith-horizon)*grad[..., None] + np.zeros((1,width,1),'f4')
    ridge = .22 + .21*np.sin(x*2.+.6) + .086*np.sin(x*4.0-.45)
    milky = np.exp(-((lat - ridge + .10*(noise-.5))/.14)**2)*np.clip((noise-.25)*2.0,0,1)
    filament = np.exp(-((lat-ridge-.009+.055*np.sin(x*9)+.078*(noise-.5))/.029)**2)
    rgb += milky[...,None] * np.array([24,22,40],dtype='f4')
    rgb += (filament*milky*.52)[...,None]*np.array([18,15,27],dtype='f4')
    rgb += ((noise-.49)*11)[...,None]
    afterglow=np.exp(-((lat-.025)/.091)**2) * (.52+.48*np.cos(x-.72))
    rgb += afterglow[...,None]*np.array([19,10,3],dtype='f4')
    image=Image.fromarray(np.uint8(np.clip(rgb,0,255)))
    # Point stars are drawn at output resolution in the sky shader.
    return image


def reflection_image():
    # An authored three-quarter portrait. Paths are in the glass painter's 440 x 510 space.
    scale=2
    img=Image.new('RGBA',(440*scale,510*scale))
    draw=ImageDraw.Draw(img)
    def path(commands, fill=None, outline=None, weight=1):
        tokens=re.findall(r'[MLQCZ]|-?\d+(?:\.\d+)?',commands)
        pts=[]; current=np.zeros(2); i=0
        while i<len(tokens):
            action=tokens[i];i+=1
            if action=='Z':
                if pts:pts.append(pts[0])
                continue
            if action=='M' and pts:
                coords=[(round(x*scale),round(y*scale)) for x,y in pts]
                if fill:draw.polygon(coords,fill)
                if outline:draw.line(coords,outline,width=round(weight*scale),joint='curve')
                pts=[]
            count={'M':2,'L':2,'Q':4,'C':6}[action]
            values=np.array([float(v) for v in tokens[i:i+count]]).reshape(-1,2);i+=count
            if action in ('M','L'): pts.append(tuple(values[0]))
            else:
                for u in np.linspace(0,1,15)[1:]:
                    if action=='Q':v=(1-u)**2*current+2*(1-u)*u*values[0]+u*u*values[1]
                    else:v=(1-u)**3*current+3*(1-u)**2*u*values[0]+3*(1-u)*u*u*values[1]+u**3*values[2]
                    pts.append(tuple(v))
            current=values[-1]
        coords=[(round(x*scale),round(y*scale)) for x,y in pts]
        if fill:draw.polygon(coords,fill)
        if outline:draw.line(coords,outline,width=round(weight*scale),joint='curve')
    # Left-facing profile: the brow, nose, lips and high collar read in silhouette even
    # with the stars visible through the face. The two looped buns identify Tianyi.
    hair='#47516d'; strand='#65768d'; rim='#a4c4c7'; tint='#a2dfd1'
    path('M 196 150 C 218 96 301 89 329 150 C 359 205 322 255 345 310 Q 352 336 382 359 Q 359 357 344 345 Q 367 384 398 391 Q 353 396 326 370 Q 329 396 348 418 Q 297 400 282 361 Q 271 398 284 422 Q 246 391 244 351 Q 225 387 192 394 Q 214 362 202 330 Q 174 291 184 234 Z',hair,'#8da5b4',1.4)
    path('M 55 505 C 63 465 87 439 128 421 L 159 397 Q 178 385 185 357 L 250 331 Q 245 373 271 398 Q 309 416 341 448 L 371 510 Z','#55687b',rim,1.3)
    path('M 180 398 Q 192 369 181 334 L 207 297 L 257 292 Q 238 353 252 381 L 216 414 Z','#999da1')
    path('M 196 335 Q 222 325 247 297 Q 235 330 221 343 Q 208 356 191 360 Z','#818896')
    path('M 178 114 C 142 126 129 155 130 180 Q 133 193 127 200 L 110 222 Q 107 227 113 229 L 126 231 Q 125 239 121 244 Q 124 247 132 247 Q 123 252 126 255 Q 130 260 135 261 Q 135 280 148 287 Q 167 296 186 290 Q 203 307 203 325 Q 240 311 264 275 L 283 202 Q 273 140 232 122 Z','#c5beb0','#bec9c3',1.5)
    path('M 136 259 Q 154 272 171 267 Q 162 279 150 281 Q 139 280 136 273 Z','#b8b1a7')
    path('M 178 115 C 161 90 167 67 187 56 C 211 43 242 56 251 74 Q 261 95 239 111 L 226 104 Q 243 84 225 72 Q 204 61 190 76 Q 182 88 196 106 Z','#677c90',rim,2.0)
    path('M 241 108 C 235 81 257 55 284 59 Q 315 63 317 88 Q 316 109 293 121 L 281 112 Q 300 99 299 87 Q 297 72 282 72 Q 259 71 257 101 Z','#60798a',tint,2.1)
    path('M 124 176 Q 119 130 151 102 Q 185 73 230 86 C 282 79 319 111 326 154 Q 338 197 313 234 Q 307 179 278 159 Q 265 148 250 142 Q 241 164 221 180 Q 230 157 228 139 Q 211 167 178 178 Q 190 163 195 148 Q 173 165 149 174 Q 139 177 127 188 Z',strand,rim,1.7)
    path('M 139 149 Q 150 116 185 106 Q 157 122 146 150 Z','#80919f')
    path('M 152 154 Q 184 143 202 121 Q 188 146 163 156 Z','#889aa4')
    path('M 213 155 Q 229 128 225 108 M 247 108 Q 285 111 305 137',None,'#a3b5bf',1.25)
    path('M 246 137 Q 274 128 289 157 Q 301 189 280 232 Q 264 265 271 295 Q 246 265 258 232 Q 267 200 252 185 Q 238 218 208 234 Q 227 211 229 191 Q 235 159 246 137 Z','#65798c',rim,1.35)
    path('M 197 161 Q 206 188 185 228 Q 170 256 174 280 Q 167 306 149 326 Q 160 301 155 282 Q 148 255 166 222 Q 185 187 183 169 Z','#758896','#afc0c2',1.25)
    path('M 152 180 Q 164 173 177 175',None,'#76818b',2.0)
    path('M 134 198 Q 145 190 160 193 Q 151 201 137 201 Z','#d4d4c9')
    path('M 140 195 Q 144 191 148 194 Q 149 199 145 200 Q 141 200 140 195 Z','#6b9292')
    path('M 131 193 Q 136 197 142 194 Q 151 190 162 192',None,'#566477',2.35)
    path('M 130 242 Q 137 243 143 241 M 128 252 Q 135 253 139 249',None,'#96919a',1.15)
    path('M 266 156 Q 277 145 289 142 L 291 146 L 271 163 Z',tint)
    path('M 272 166 L 294 149 L 296 153 L 277 169 Z','#8fbeb6')
    path('M 291 173 Q 299 186 287 203 Q 281 192 291 173 Z','#a6d6c7')
    path('M 292 202 Q 307 246 295 287 M 296 202 Q 314 245 309 271',None,tint,1.3)
    path('M 295 282 Q 301 294 296 311 L 291 299 Z',tint)
    path('M 186 376 L 210 394 L 220 417 L 184 399 L 174 393 Z','#809f9e',tint,1.6)
    path('M 246 364 L 209 395 L 217 417 L 258 389 Z','#688b90',tint,1.6)
    path('M 217 416 Q 243 434 264 474 L 274 504 M 189 403 Q 145 431 129 471',None,'#adbbb6',2.35)
    path('M 220 419 Q 226 414 234 420 Q 239 427 232 429 Q 224 430 219 423',None,tint,1.6)
    path('M 291 260 Q 285 320 310 352 M 317 260 Q 318 315 346 344 M 202 342 Q 211 368 200 384',None,'#8498a5',1.25)
    # Feather the bottom into the glass and shape the light across the face.
    arr=np.asarray(img,dtype='f4').copy()
    xx=np.arange(img.width,dtype='f4')[None,:]/scale
    yy=np.arange(img.height,dtype='f4')[:,None]/scale
    glow=np.exp(-((xx-135)/88)**2-((yy-195)/105)**2)
    grading=(.82+.12*glow+.07*np.clip((275-xx)/220,0,1))[...,None]
    arr[:,:,:3]*=grading
    arr[:,:,3]*=np.clip((508-yy)/85,0,1)
    img=Image.fromarray(np.uint8(np.clip(arr,0,255)))
    return img.resize((512,594),Image.Resampling.LANCZOS)


def make_controls(audio, work):
    """24 log-spaced, independently measured bands, sampled at the displayed frame's time."""
    out=Path(work)/'bands.npy'
    proc=subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-i',str(audio),'-vn',
                         '-ac','1','-ar','24000','-f','f32le','pipe:1'],check=True,stdout=subprocess.PIPE)
    wave=np.frombuffer(proc.stdout,'<f4')
    fft_size=2048; hop=400
    padded=np.pad(wave,(fft_size//2,fft_size//2+hop))
    windows=np.lib.stride_tricks.sliding_window_view(padded,fft_size)[::hop]
    freq=np.fft.rfftfreq(fft_size,1/24000)
    bounds=np.geomspace(48,9700,26);weights=[]
    for low,centre,high in zip(bounds,bounds[1:],bounds[2:]):
        w=np.maximum(0,np.minimum((freq-low)/(centre-low),(high-freq)/(high-centre)))
        w/=max(w.sum(),1e-6);weights.append(w)
    weights=np.stack(weights,axis=1).astype('f4');window=np.hanning(fft_size).astype('f4')
    result=[]
    for start in range(0,len(windows),360):
        energy=np.abs(np.fft.rfft(windows[start:start+360]*window,axis=1))**2
        result.append(energy.astype('f4')@weights)
    db=10*np.log10(np.maximum(np.vstack(result),1e-9))
    ref=np.percentile(db,97,axis=0)
    norm=np.clip((db-ref+26)/26,0,1)**1.52
    p=np.pad(norm,((0,0),(1,1)),mode='edge')
    norm=.21*p[:,:-2]+.58*p[:,1:-1]+.21*p[:,2:]
    state=np.zeros(24,'f4');smooth=[]
    for row in norm:
        state+=np.where(row>state,.62,.19)*(row-state)
        smooth.append(state.copy())
    bands=np.asarray(smooth,dtype='f4')
    if len(bands)<FRAMES:bands=np.pad(bands,((0,FRAMES-len(bands)),(0,0)),mode='edge')
    np.save(out,bands[:FRAMES])
