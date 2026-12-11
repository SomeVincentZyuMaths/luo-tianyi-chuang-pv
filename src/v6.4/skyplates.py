"""从 NASA Photojournal 原始 JPEG 重建三张随片保存的艺术调色星野。"""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

ASSETS = Path(__file__).resolve().parent / 'assets'
# Emission highlights, warm dust, and cool hydrogen filaments receive different film colours.
GRADES = {
    'm45': ((.34,.49,.77), (.72,.66,.84), (.27,.49,.68)),
    'rho': ((.39,.36,.67), (.86,.53,.56), (.31,.60,.70)),
    'm31': ((.42,.51,.73), (.86,.71,.61), (.45,.65,.81)),
}

def grade(path, name):
    # JPEG draft decoding keeps a native 100-megapixel mosaic out of working memory.
    with Image.open(path) as image:
        image.draft('RGB',(2900,2300))
        image.thumbnail((3072,2816),Image.Resampling.LANCZOS)
        rgb=np.asarray(image.convert('RGB'),dtype='f4')/255.
    r,g,b=rgb.transpose(2,0,1)
    strength=.66*np.max(rgb,axis=2)+.34*(.25*r+.52*g+.23*b)
    base,warm,cool=[np.array(v,dtype='f4') for v in GRADES[name]]
    hue=np.broadcast_to(base,(*strength.shape,3)).copy()
    heat=np.clip((r-b)*2.4+.12,0.,1.)[:,:,None]
    haze=np.clip((g-r)*2.0+(b-r)*1.4,0.,1.)[:,:,None]
    hue=hue*(1.-heat)+warm*heat
    hue=hue*(1.-haze)+cool*haze
    value=strength**.78
    sheen=np.clip((strength-.58)/.42,0.,1.)[:,:,None]
    colour=(hue*(1.-sheen*.72)+np.array([.98,.95,1.],'f4')*sheen*.72)*value[:,:,None]
    if name=='m31':
        # GALEX's circular pointings leave unexposed scallops at the edge of the published mosaic.
        # Feather just the footprint of the exposure before projecting it onto the background stars.
        footprint=Image.fromarray(np.uint8(np.max(rgb,axis=2)>.012)*255)
        small=footprint.resize((320,238),Image.Resampling.BOX).point(lambda x:255 if x>27 else 0)
        soft=small.filter(ImageFilter.MinFilter(19)).filter(ImageFilter.GaussianBlur(6))
        colour*=np.asarray(soft.resize((colour.shape[1],colour.shape[0]),Image.Resampling.BILINEAR),
                           dtype='f4')[:,:,None]/255.
    ASSETS.mkdir(exist_ok=True)
    Image.fromarray(np.rint(np.clip(colour,0.,1.)*255).astype('u1')).save(
        ASSETS/(name+'.webp'),quality=96,method=6)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('originals',type=Path,help='包含 m45.jpg、rho.jpg、m31.jpg 的目录')
    args=parser.parse_args()
    for name in GRADES: grade(args.originals/(name+'.jpg'),name)
