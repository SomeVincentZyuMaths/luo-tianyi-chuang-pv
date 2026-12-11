"""Frame boundaries in the release recording and the five review excerpts."""
FPS = 60
SONG_FRAMES = 8917
TAIL_FRAMES = 5*FPS
PREVIEW = ((1115,192), (4752,132), (5535,174), (6789,222),
           (SONG_FRAMES+TAIL_FRAMES-480,480))
