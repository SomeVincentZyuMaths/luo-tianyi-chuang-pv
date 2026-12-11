"""Create the bundled V6 star panorama from NASA SVS Deep Star Maps 2020 (8K Galactic EXR)."""
import argparse
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image, ImageFilter


def grade(source, output):
    width, height = 8192, 4096
    cmd = ['ffmpeg','-nostdin','-v','error','-gamma','1','-i',str(source),'-frames:v','1',
           '-pix_fmt','gbrpf32le','-f','rawvideo','pipe:1']
    raw = subprocess.check_output(cmd)
    green, blue, red = np.frombuffer(raw,'<f4').reshape(3,height,width)
    light = .2126*red + .7152*green + .0722*blue
    tone = np.round(255*np.power(-np.expm1(-27*np.clip(light,0.,2.)),.68)).astype('u1')
    diffuse = np.asarray(Image.fromarray(tone).filter(ImageFilter.MedianFilter(3)))
    points = np.linspace(0,1,256)
    stops = [0,.10,.29,.49,.72,1.]
    colours = [[8,12,31],[18,25,51],[44,56,101],[84,89,141],[140,128,171],[211,177,188]]
    palette = np.stack([np.interp(points,stops,np.asarray(colours)[:,c]) for c in range(3)],axis=1)
    sparks = np.clip((tone.astype('f4')-diffuse)/132.,0.,1.)
    # Resolved stellar cores retain their measured temperature. The dust has a separate indigo/rose curve.
    hot = Image.fromarray(np.uint8(255*sparks**1.9))
    halo = np.asarray(hot.filter(ImageFilter.GaussianBlur(2.4)),dtype='f4')*.17
    halo += np.asarray(hot.filter(ImageFilter.GaussianBlur(6.8)),dtype='f4')*.13
    out = np.empty((height,width,3),'u1')
    u = (np.arange(width,dtype='f4')/width-.5)[None,:]
    for y in range(0,height,128):
        sl = slice(y,y+128)
        q = diffuse[sl]/255.
        lat = (np.arange(y,min(y+128,height),dtype='f4')/height-.5)[:,None]
        core = np.exp(-(u/.146)**2-(lat/.127)**2) * q**.90
        temp = np.clip(.46+.58*(red[sl]-blue[sl])/(light[sl]+.003),0,1)
        star = np.minimum(1.,sparks[sl]**.78)
        for c,(cool,warm,rose) in enumerate(zip((205,227,255),(255,227,201),(39,6,3))):
            base = palette[:,c][diffuse[sl]]+core*rose
            peak = cool+(warm-cool)*temp
            out[sl,:,c] = np.uint8(np.clip(base+(peak-base)*star+halo[sl],0,255))
    output.parent.mkdir(parents=True,exist_ok=True)
    Image.fromarray(out).save(output,format='WEBP',lossless=True,method=3)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('exr',type=Path)
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    grade(args.exr,args.output)
