"""Check a V4 montage against the song and the uncompressed render on both sides of each cut."""
from fractions import Fraction
import math
from pathlib import Path
import subprocess
import sys

import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[1]/'v2.1'))
from verify import audio_alignment, decoded_audio, ffprobe
from score import AUDIO


def verify(film, file, starts, shot, fps, source_frame):
    streams = ffprobe(file,'-show_streams')['streams']
    v = next(s for s in streams if s['codec_type']=='video')
    a = next(s for s in streams if s['codec_type']=='audio')
    video_format = (v['codec_name'],v['width'],v['height'],v['pix_fmt'],v.get('color_range'),
                    v.get('color_space'),v.get('color_primaries'),v.get('color_transfer'),Fraction(v['avg_frame_rate']))
    if video_format != ('h264',1920,1080,'yuv420p','tv','bt709','bt709','bt709',fps):
        raise ValueError(f'Unexpected picture format {video_format}')
    if (a['codec_name'],int(a['sample_rate']),a['channels']) != ('aac',48000,2):
        raise ValueError('Expected a stereo 48 kHz AAC track')
    duration = shot*len(starts)
    for s in (v,a):
        if abs(float(s['start_time']))>.0001 or abs(float(s['duration'])-duration)>.001:
            raise ValueError(f"Unexpected {s['codec_type']} start/duration {s['start_time']} / {s['duration']}")
    pts = sorted(int(p['pts']) for p in ffprobe(file,'-select_streams','v:0','-show_packets',
                 '-show_entries','packet=pts')['packets'])
    step = Fraction(1,fps)/Fraction(v['time_base'])
    if step.denominator!=1 or pts!=list(range(0,duration*fps*int(step),int(step))):
        raise ValueError('Missing, duplicate or discontinuous presentation timestamps')
    subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(file),
                    '-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
    print(f'{len(pts)} continuous frames. Video and stereo audio both {duration:.3f}s.',flush=True)

    original = decoded_audio(AUDIO)
    check_frames = set()
    for i,start in enumerate(starts):
        at = i*shot
        audio_alignment(file,original,start-at,[at+.025,at+1.52,at+shot-.745])
        check_frames.update((at*fps,(at+shot)*fps-1))
    for event in (film.collision,film.open_on):
        index = next(i for i,start in enumerate(starts) if start <= event < start+shot)
        instant = index*shot+event-starts[index]
        onset_frame = math.ceil(instant*fps-1e-9)
        if not 0 <= source_frame(onset_frame)/fps-event < 1/fps+.00001:
            raise ValueError(f'Wrong original-time mapping for {event}s')
        check_frames.update((onset_frame-1,onset_frame,onset_frame+6))
        print(f'  Song {event:.3f}s -> preview {instant:.3f}s, first frame {onset_frame}',flush=True)
    pixels = film.width*film.height
    worst_error = np.zeros(3)
    worst_bias = np.zeros(3)
    for frame in sorted(check_frames):
        reference = film.yuv(source_frame(frame))
        seek = max(0.,(frame-.25)/fps)
        raw = subprocess.check_output(['ffmpeg','-nostdin','-v','error','-ss',f'{seek:.8f}',
                                      '-i',str(file),'-map','0:v:0','-frames:v','1','-an',
                                      '-pix_fmt','yuv420p','-f','rawvideo','pipe:1'])
        if len(raw)!=len(reference):
            raise ValueError(f'Incomplete picture at frame {frame}')
        diff = np.frombuffer(raw,'u1').astype('i2')-np.frombuffer(reference,'u1')
        planes = np.split(diff,[pixels,pixels+pixels//4])
        bias = np.array([abs(float(p.mean())) for p in planes])
        error = np.array([float(np.abs(p).mean()) for p in planes])
        if max(bias)>1.25 or max(error)>3.0:
            raise ValueError(f'Picture mismatch at frame {frame} ({bias=}, {error=})')
        worst_error = np.maximum(worst_error,error)
        worst_bias = np.maximum(worst_bias,bias)
    print(f'  {len(check_frames)} pictures checked across cuts and syllables. '
          f'Peak mean Y/U/V error {worst_error.round(3)}, bias {worst_bias.round(3)}.',flush=True)
