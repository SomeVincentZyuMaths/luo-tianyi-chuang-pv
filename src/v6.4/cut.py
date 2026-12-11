"""Exterior reveal and continuous impact geography. +Z leads from the room into the night."""
from bisect import bisect_right
import json
from pathlib import Path
from v5.camera import Camera

DATA=Path(__file__).resolve().parents[1]/'v1'/'data'/'aligned.json'
rows=json.loads(DATA.read_text('utf-8'))
HIT=next(w['s'] for w in rows[15]['words'] if w['c']=='撞')
THROUGH=next(w['s'] for w in rows[15]['words'] if w['c']=='在')
MOON,IMPACT,REVERSE,FLIGHT=16,17,18,19
LOOK_BACK=74.55
FLY_BY=78.55

def with_clock(keys):
    # Keep the old shot class's fixed 71.642 s rebound out of the actual crossing.
    return Camera([[(t+180.,*rest) for t,*rest in keys]])

class Cut:
    def __init__(self,window):
        self.window=window
        tracks=[
            (MOON,[
                (12.23,(-1.48,-.035,5.62),(-.17,.12,-.15),36.,(.055,.035)),
                (14.48,(-.91,.038,4.97),(-.12,.13,-.18),35.,(.029,.021)),
                (17.22,(-.24,.16,4.00),(-.02,.11,-.30),36.5,(.008,.025))]),
            (13,[
                (17.22,(.97,1.03,-1.54),(.08,.90,.11),44.,(.00,.025)),
                (19.77,(.28,.98,-1.33),(-.014,.92,.16),43.,(.01,.018)),
                (22.69,(-.72,.88,-1.12),(-.15,.91,.21),44.,(.012,.006))]),
            (IMPACT,[
                (66.8,(.19,-.26,-1.78),(.20,.28,.43),55.,(.015,.02)),
                (69.80,(.31,-.10,-1.47),(.34,.23,.62),55.,(.012,.008)),
                (70.63,(.39,-.025,-1.29),(.47,.205,.68),56.,(.008,.006)),
                (HIT,(.477,.072,-.87),(.625,.199,.43),56.,(.005,0.)),
                (HIT+.15,(.536,.136,-.56),(.649,.219,.70),61.,(.012,-.004)),
                (THROUGH,(.612,.185,.026),(.68,.229,1.6),65.,(.003,.0)),
                (72.38,(.695,.23,.97),(.70,.31,3.51),62.,(.0,.002)),
                (73.38,(.78,.28,1.91),(.46,.47,5.31),56.,(-.005,.007)),
                (LOOK_BACK,(.89,.32,2.61),(.22,.54,6.0),54.,(-.01,.009))]),
            (REVERSE,[
                (LOOK_BACK,(1.69,.43,4.35),(.38,.20,.07),44.,(-.07,.016)),
                (76.22,(1.20,.39,4.46),(.26,.19,.15),42.,(-.038,.012)),
                (FLY_BY,(.39,.32,4.72),(.10,.16,.30),39.,(.008,.015))]),
            (FLIGHT,[
                (FLY_BY,(1.03,.47,3.73),(1.31,.64,6.24),50.,(.01,.006)),
                (81.26,(1.46,.55,4.69),(1.35,.77,7.21),47.,(.008,.010)),
                (84.52,(2.02,.54,5.71),(1.68,.89,8.63),51.,(0.,.002))])]
        self.edits=[(k[0][0],k[-1][0],number,with_clock(k)) for number,k in tracks]
        self.begins=[start for start,_,_,_ in self.edits]
        self.starts=sorted((set(window.starts)-{75.86})|{12.23,17.22,22.69,LOOK_BACK,FLY_BY,84.52})
    def sample(self,t):
        i=bisect_right(self.begins,t)-1
        if i>=0:
            _,stop,number,cam=self.edits[i]
            if t<stop:
                pose=cam.sample(t+180.)
                pose.segment=number
                return pose
        return self.window.sample(t)
