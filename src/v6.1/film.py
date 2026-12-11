"""V6.1 lead vocal typography, shallow side lettering and a wider glass-mounted spectrum."""
from pathlib import Path
import sys

from PIL import ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from v6.film import Film as StarFilm, main
from v6.subtitles import EM, OpticalType


class Film(StarFilm):
    title = '窗 · V6.1 星幕'
    comment = StarFilm.comment + ' V6.1 主字幕使用得意黑。'
    meter_bar = (.025, .016, .011, .122)
    meter_origin = (-1.0525, -.695)

    def make_lettering(self, ctx, rows, duration):
        face = ImageFont.truetype(str(HERE/'assets'/'smiley-sans'/'SmileySans-Oblique.otf'), EM)
        return OpticalType(ctx, rows, duration, lyric_font=face, echo_bend=.20, lyric_slant=0.)


if __name__ == '__main__':
    main(Film)
