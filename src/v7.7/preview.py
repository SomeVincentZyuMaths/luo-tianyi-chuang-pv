"""Render a listening excerpt and the credits from the prepared V7.7 scene."""
from pathlib import Path
import subprocess
import sys

from film import Film
from v4.film import AUDIO, COLOR, FPS

ROOT = Path(__file__).resolve().parents[2]
START, END = 42, 55
TAIL_START, TAIL_END = 150, 153
OUT = ROOT/'output/V7.7/窗（V7.7 双声部）- 16秒有声试片.mp4'


def render(work):
    film = Film(work)
    staged = work/'duet-preview.mp4'
    duration = END-START + TAIL_END-TAIL_START
    cmd = ['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p',
           '-s','1920x1080','-r',str(FPS),*COLOR,'-i','pipe:0','-ss',str(START),
           '-t',str(END-START),'-i',str(AUDIO),'-map','0:v','-map','1:a',
           '-af',f'afade=t=out:st={END-START-.12}:d=0.12,apad',
           '-t',str(duration),'-c:v','libx264','-preset','veryfast','-crf','16',
           *COLOR,'-c:a','aac','-b:a','320k','-movflags','+faststart',str(staged)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
        for a,b in ((START, END), (TAIL_START, TAIL_END)):
            for frame in range(a*FPS,b*FPS):
                encoder.stdin.write(film.yuv(frame))
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError('FFmpeg encoding failed')
    OUT.parent.mkdir(parents=True, exist_ok=True)
    staged.replace(OUT)
    print(OUT)


if __name__ == '__main__':
    render(Path(sys.argv[1]).resolve())
