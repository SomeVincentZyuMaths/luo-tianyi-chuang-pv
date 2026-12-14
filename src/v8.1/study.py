"""Ride through the open sash, skirt the compass and rise past the armillary."""
from pathlib import Path

from coda import ReturnCut
from v5.camera import Camera
from v6.shots import TRACKS

HERE = Path(__file__).resolve().parent


class StudyCut(ReturnCut):
    def __init__(self, window):
        super().__init__(window)
        # The desk is on the right. The optical axis dips over the chart,
        # then gains height to bring the moon clear of the open sash.
        self.coda = Camera([TRACKS[-1][:2] + [
            (146.12, (-.28,.09,3.14), (.21,.10,-.54), 40., (.00,.018)),
            (147.10, (.15,.13,1.74), (.43,.08,-1.26), 47., (.00,.016)),
            (147.80, (.46,.15,.51), (.55,.00,-1.83), 53., (.00,.014)),
            (148.26, (.57,.14,-.35), (.88,-.24,-2.43), 56., (.00,.011)),
            (148.67, (.74,.13,-.89), (1.47,-.47,-2.53), 56., (.00,.008)),
            (149.08, (.94,.105,-1.09), (2.09,-.66,-2.17), 55., (.005,.008)),
            (149.52, (.99,.018,-1.32), (2.54,-.42,-1.81), 54., (.02,.009)),
            (149.99, (.79,-.09,-1.54), (2.47,.02,-1.44), 53., (.048,.012)),
            (150.40, (.45,-.21,-1.70), (2.21,.15,-.87), 54., (.089,.018)),
            (150.86, (.15,-.36,-1.78), (1.68,.14,-.195), 52., (.123,.022)),
            (151.48, (-.06,-.47,-1.79), (1.16,.085,.03), 48., (.152,.022)),
            (152.26, (-.15,-.515,-1.76), (.93,.05,.12), 45.5, (.160,.022)),
            (153.62, (-.18,-.53,-1.73), (.88,.035,.16), 44.5, (.163,.022)),
        ]])


def study_material(source):
    # Feather the inherited window projections across the depth of the room.
    # Both projections previously stopped on a visible vertical line on the side wall.
    for boundary in ('p.z<-1.65', 'p.z < -1.08', 'p.z < -1.30'):
        start = source.index(boundary)
        opening = source.index('{', start) + 1
        closing = source.index('\n    }', opening)
        z = float(boundary.split('-')[1])
        source = (source[:opening] + '\n        vec3 unlit = color.rgb;' + source[opening:closing] +
                  f'\n        color.rgb = mix(unlit, color.rgb, smoothstep({z}, {z+.48}, -p.z));' +
                  source[closing:])
    source = source.replace('void main()', 'void originalRoom()', 1)
    return source + '\n' + (HERE / 'study.glsl').read_text('utf8')
