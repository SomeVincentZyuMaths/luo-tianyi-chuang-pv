# /// script
# requires-python = ">=3.13,<3.14"
# dependencies = ["numpy==2.5.5", "pillow==13.0.0", "moderngl==5.13.0", "glcontext==3.1.0"]
# ///
"""Draw isolated V7.7 score layers for the README, using the original GPU programs."""
import json
from pathlib import Path
from types import SimpleNamespace

import moderngl as gl
import numpy as np
from PIL import Image

from film import WindowFolio, v76
from folio import LEFT, WHITE, arch
from layout import LABELS, Lane
from timeline import FPS

SRC = Path(__file__).resolve().parent.parent
OUT = SRC.parent / 'docs/preview'
BACKGROUND = (.055, .074, .133, 1.)


def make_score(ctx):
    rows = json.loads((SRC/'v1/data/aligned.json').read_text('utf8'))
    with np.load(SRC/'v7.2/data/arrangement.npz') as arrangement:
        # V7.7 reads its vocal contours directly; the legacy voice argument is unused.
        return WindowFolio(SimpleNamespace(ctx=ctx, width=1920, height=1080),
                           arrangement, None, rows)


def detail(page, layer, t, box, zoom):
    x, y, w, h = box
    size = (w*zoom, h*zoom)
    ctx = page.ctx
    target = ctx.simple_framebuffer(size, components=3)
    try:
        target.use()
        target.clear(*BACKGROUND)
        # Project original vector and shader coordinates directly onto the larger target.
        ctx.viewport = (-x*zoom, (y+h-1080)*zoom, 1920*zoom, 1080*zoom)
        page.fade = 1.
        frame = round(t*FPS)
        page.rows = page.layout.rows[frame]
        ctx.disable(gl.DEPTH_TEST | gl.BLEND)
        if layer in ('voices', 'ensemble'):
            for texture, unit in ((page.bg,0), (page.level,6), (page.bands,7), (page.timbre,8)):
                texture.use(unit)
            page.paper['clock'], page.paper['fade'] = t, 1.
            page.paper['lanes'].write(page.rows.tobytes())
            page.surface.render()
        ctx.enable(gl.BLEND)
        ctx.blend_func = (gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA)
        if layer == 'voices':
            page.melody(t, 0., 1., 1.)
            page.vocals.guides(page, (1., 1.))
        elif layer == 'ensemble':
            page.drums(t, 0., 0.)
            for lane in list(Lane)[Lane.PIANO:]:
                page.track_label(LABELS[lane], page.rows[lane,0]+arch(LEFT),
                                 v76.v75.v74.TRACK_INK[lane], page.layout.label_alpha[frame,lane])
        elif layer == 'spectrum':
            page.lyric(t)
            page.spectrum(None, t, 0.)
        elif layer == 'beat':
            page.metronome(t)
            page.add('mono','95 BPM',1737.+page.beat_offset_x,89.,WHITE,.84,scale=.86)
        else:
            raise ValueError(layer)
        page.draw_lines()
        page.text.draw()
        return Image.frombytes('RGB', size, target.read(components=3, alignment=1)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    finally:
        target.release()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ctx = gl.create_standalone_context(require=330)
    page = make_score(ctx)
    page.back.clear(*BACKGROUND)
    voices = detail(page, 'voices', 3.65, (445,425,1000,275), 2)
    voices.save(OUT/'vocal-score.png', optimize=True)
    ensemble = detail(page, 'ensemble', 83.5, (104,686,1570,292), 2)
    ensemble.save(OUT/'rhythm-section.png', optimize=True)
    detail(page, 'spectrum', 50.8, (190,75,1540,350), 2).save(OUT/'lyric-spectrum.png', optimize=True)
    # Consecutive beats alternate endpoints. The middle drawing is half a beat later.
    poses = [detail(page,'beat',page.beat_phase+p*page.beat,(1311,45,211,90),3)
             for p in (4.,4.5,5.)]
    strip = Image.new('RGB', (poses[0].width*3, poses[0].height))
    for index, pose in enumerate(poses):
        strip.paste(pose,(index*pose.width,0))
    strip.save(OUT/'metronome.png', optimize=True)
    ctx.release()


if __name__ == '__main__':
    main()
