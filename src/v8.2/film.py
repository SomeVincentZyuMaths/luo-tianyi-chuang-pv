"""Overlay each singer's colour bands and pitch on the V8.1 moving score."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

previous = Path(__file__).resolve().parents[1] / 'v8.1'
sys.path.insert(0, str(previous))
spec = spec_from_file_location('window81', previous / 'film.py')
v81 = module_from_spec(spec)
spec.loader.exec_module(v81)

from layout import Lane


def merge_vocals(rows, pitch_heights):
    # Reuse the four rows' full allocation on each frame. The cursor uses
    # the combined bounds, while the two colour bands each follow one singer.
    pitch = rows[:, Lane.PITCH]
    tones = rows[:, Lane.LEAD_TONE:Lane.PIANO]
    top = pitch[:, 0] - pitch[:, 1] * .5
    heights = pitch_heights + tones[:, :, 1]
    pitch[:, 1] = heights.sum(axis=1)
    pitch[:, 0] = top + pitch[:, 1] * .5
    tones[:, :, 1] = heights
    tones[:, :, 0] = top[:, None] + heights.cumsum(axis=1) - heights * .5
    return heights


class WindowFolio(v81.WindowFolio):
    # V8.0 attenuates the spectrogram under the syllables and pitch traces.
    paper_source = v81.v80.WindowFolio.paper_source

    def __init__(self, film, arrangement, previous_voice, rows):
        super().__init__(film, arrangement, previous_voice, rows)
        self.voice_heights = merge_vocals(self.layout.rows, self.voice_heights)

    def timbre_labels(self, frame):
        # Each singer's existing name, key and level meter label the whole row.
        pass


class Film(v81.Film):
    folio_class = WindowFolio
    title = '窗 · V8.2 观星室'
    comment = v81.Film.comment + ' V8.2. Pitch and timbre share one adaptive staff per voice.'


if __name__ == '__main__':
    from publish import main
    main(Film)
