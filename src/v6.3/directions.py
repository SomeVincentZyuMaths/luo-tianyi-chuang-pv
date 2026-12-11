from bisect import bisect_right
from v5.camera import Camera


OBSERVATORY,PLATFORM,BEACON=13,14,15
TRACKS=[
    (OBSERVATORY,[
        (12.23,(.97,1.03,-1.54),(.08,.90,.11),44.,(.00,.025)),
        (14.64,(.28,.98,-1.33),(-.014,.92,.16),43.,(.01,.018)),
        (17.22,(-.72,.88,-1.12),(-.15,.91,.21),44.,(.012,.006))]),
    (PLATFORM,[
        (103.21,(1.24,1.24,-4.82),(-.57,1.98,3.92),47.,(.00,-.015)),
        (105.74,(.92,1.36,-2.82),(-.67,2.12,4.20),47.,(.00,.00)),
        (108.23,(.52,1.53,-.44),(-.70,2.20,4.32),47.,(.00,.00))]),
    (PLATFORM,[
        (108.23,(.76,.55,2.78),(.31,1.16,12.6),53.,(.00,.030)),
        (111.31,(.82,.72,5.84),(.72,1.35,15.7),52.,(.00,.024)),
        (115.82,(1.01,1.08,10.72),(1.38,1.53,22.6),47.,(.00,.015))]),
    (BEACON,[
        (120.78,(3.55,.52,-8.74),(.20,2.10,5.70),46.,(.00,.024)),
        (123.13,(1.35,.95,-6.10),(.18,2.36,5.80),44.,(.00,.020)),
        (125.88,(-2.13,2.07,-3.51),(-.17,2.76,5.62),41.,(.00,.010))]),
]


class Director:
    def __init__(self,window):
        self.window=window
        self.cuts=[keys[0][0] for _,keys in TRACKS]
        self.inserts=[(keys[-1][0],location,Camera([keys])) for location,keys in TRACKS]
        self.starts=sorted(set(window.starts+self.cuts+[end for end,_,_ in self.inserts]))

    def sample(self,t):
        index=bisect_right(self.cuts,t)-1
        if index>=0:
            end,location,camera=self.inserts[index]
            if t<end:
                pose=camera.sample(t)
                pose.segment=location
                return pose
        return self.window.sample(t)
