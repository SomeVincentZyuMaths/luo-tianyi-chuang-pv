"""Dolly tracks in metres. Hard cuts follow the sung phrases, with two continuous passes through the sash."""
from bisect import bisect_right
from dataclasses import dataclass
import math

import numpy as np


# Song time, eye, look-at, vertical lens angle, off-axis composition (NDC).
TRACKS = [
    [(0,(-2.47,.50,7.85),(-.22,.08,0),34,(.30,.02)),
     (6.8,(-1.01,.35,6.68),(-.05,.04,-.1),35,(.37,.05)),
     (12.28,(.38,.19,5.86),(0,.00,-.2),36,(.38,.04))],
    [(12.28,(1.00,.16,-1.96),(.14,.14,.4),62,(-.24,.04)),
     (17.1,(.20,.12,-1.89),(.06,.16,.5),61,(-.23,.03)),
     (22.70,(-.78,.09,-2.23),(.00,.16,.4),60,(-.26,.03))],
    [(22.70,(-2.75,.00,7.8),(-.10,.09,-.06),38,(-.35,.03)),
     (32.40,(-.73,.43,6.45),(-.04,.03,-.10),38,(-.37,.04))],
    [(32.40,(-1.43,-.30,-.64),(-.72,-.32,-2.64),59,(.05,-.01)),
     (37.57,(-.76,-.18,-.42),(-.38,-.37,-2.55),55,(.00,.03)),
     (42.56,(.28,-.15,-.33),(-.04,-.46,-2.45),55,(-.19,.07))],
    [(42.56,(2.54,.28,8.55),(.04,-.04,-.18),36,(.36,.03)),
     (47.62,(1.72,.18,6.65),(.08,-.03,-.26),39,(.32,.03)),
     (55.21,(.37,.04,4.76),(.17,-.07,-.39),43,(.22,.03))],
    [(55.21,(-.96,-.03,-2.74),(.03,.16,.25),61,(.02,.01)),
     (62.7,(-.35,.03,-2.46),(.00,.16,.36),59,(.04,.02)),
     (66.8,(.18,.06,-2.12),(.19,.16,.60),56,(.04,.025)),
     (70.30,(.48,.11,-1.27),(.22,.18,.55),56,(.03,.00)),
     (71.642,(.41,.11,-.51),(.14,.17,.64),59,(.00,.00)),
     (72.06,(.45,.10,-.72),(.18,.17,.58),58,(.00,.01)),
     (75.84,(.74,.05,-1.60),(.31,.15,.48),56,(.04,.02))],
    [(75.84,(.81,-.83,-1.00),(.15,-.80,-2.15),43,(-.14,-.02)),
     (80.50,(.23,-.69,-.88),(.09,-.64,-2.22),46,(-.23,.01)),
     (84.45,(-.65,-.39,-.62),(-.68,-.24,-2.59),51,(-.25,.02))],
    [(84.45,(1.13,-.21,-2.16),(.12,.15,.40),56,(.22,.04)),
     (89.75,(.18,-.12,-2.51),(.12,.14,.42),61,(.07,.04)),
     (93.43,(-.46,.02,-2.25),(.44,.13,.64),59,(.0,.03)),
     (94.80,(.27,.055,-1.04),(.55,.12,.88),57,(0,.02)),
     (96.02,(.49,.07,-.16),(.53,.14,1.55),58,(0,.01)),
     (97.66,(.47,.11,1.62),(.27,.32,4.92),59,(0,.00)),
     (100.5,(.18,.19,4.35),(-.38,.58,8.23),60,(0,.00)),
     (103.22,(-.27,.23,6.63),(-1.07,.67,10.38),59,(0,.00))],
    [(103.22,(3.58,.52,5.48),(.12,-.08,-.03),44,(-.24,.02)),
     (108.18,(2.22,.15,7.12),(.08,-.08,-.09),41,(-.30,.02)),
     (115.84,(.28,.18,8.80),(.04,.00,-.13),38,(-.34,.03))],
    [(115.84,(-.78,-.33,3.32),(-1.89,.45,7.35),59,(.00,.03)),
     (121.0,(.27,-.60,7.75),(.10,.38,12.84),62,(.00,.02)),
     (125.88,(.89,-.40,13.42),(1.91,.57,17.87),58,(.00,.02))],
    [(125.88,(2.38,.47,10.97),(.18,.13,-.25),40,(.18,.02)),
     (129.70,(1.38,.32,6.07),(.38,-.05,-.36),43,(.13,.03)),
     (132.15,(.51,.14,1.95),(.12,-.02,-1.41),54,(.015,.01)),
     (133.67,(.48,.07,-.20),(-.16,-.20,-2.51),61,(.00,.02)),
     (136.06,(.54,.00,-1.03),(-.32,-.40,-2.53),62,(-.04,.03))],
    [(136.06,(-1.06,.22,6.68),(.03,.04,-.23),37,(.26,.03)),
     (141.04,(-3.32,.83,9.28),(-.05,.16,-.21),38,(.30,.00)),
     (147.80,(-10.23,2.61,17.72),(-.25,.42,-.37),39,(.22,-.07)),
     (148.62,(-10.86,2.77,18.47),(-.26,.44,-.39),39,(.21,-.07))],
]


def pack(matrix):
    return np.ascontiguousarray(matrix.T,dtype='f4').tobytes()


@dataclass
class Pose:
    eye: np.ndarray
    vp: np.ndarray
    offset: np.ndarray
    segment: int

    def project(self, p):
        q=self.vp @ np.append(p,1.)
        return (q[:2]/max(.001,q[3])+self.offset)*[960.,-540.]+[960.,540.]

    def world_at(self, pixel, depth):
        ndc=(np.asarray(pixel)-[960.,540.])/[960.,-540.]-self.offset
        far=np.linalg.solve(self.vp,[*ndc,1.,1.])
        ray=far[:3]/far[3]-self.eye
        return self.eye+ray*(depth/np.dot(ray,self.vp[3,:3]))


class Camera:
    def __init__(self, tracks=TRACKS):
        self.tracks=[]
        self.starts=[]
        for keys in tracks:
            times=np.array([k[0] for k in keys])
            values=np.array([[*eye,*target,fov,*offset] for _,eye,target,fov,offset in keys])
            slopes=np.diff(values,axis=0)/np.diff(times)[:,None]
            tangents=np.empty_like(values)
            tangents[0],tangents[-1]=slopes[0],slopes[-1]
            for j,(a,b) in enumerate(zip(slopes,slopes[1:]),1):
                # Monotone Hermite interpolation avoids overshooting a jamb or a turn.
                tangents[j]=np.divide(2*a*b,a+b,out=np.zeros_like(a),where=a*b>0)
            self.tracks.append((times,values,tangents))
            self.starts.append(times[0])

    def sample(self,t):
        track=max(0,bisect_right(self.starts,t)-1)
        times,values,tangents=self.tracks[track]
        i=max(0,min(len(times)-2,bisect_right(times,t)-1))
        dt=times[i+1]-times[i]
        u=np.clip((t-times[i])/dt,0,1)
        a=values[i]; b=values[i+1]
        v=(1-u)**2*((1+2*u)*a+u*dt*tangents[i])+u*u*((3-2*u)*b+(u-1)*dt*tangents[i+1])
        eye=v[:3].copy(); focus=v[3:6].copy()
        hit=t-71.642
        roll=0.
        if 0<=hit<1.5:
            rebound=math.exp(-5.0*hit)*math.sin(28.*hit)
            eye[2]-=.085*rebound; focus[0]+=.028*rebound; roll=.012*rebound
        eye[1]+=.009*math.sin(t*.51)
        aim=focus-eye
        aim/=np.linalg.norm(aim)
        right=np.cross(aim,[0.,1.,0.])
        right/=np.linalg.norm(right)
        up=np.cross(right,aim)
        right,up=math.cos(roll)*right+math.sin(roll)*up,math.cos(roll)*up-math.sin(roll)*right
        view=np.eye(4)
        view[:3,:3]=np.stack((right,up,-aim))
        view[:3,3]=-view[:3,:3]@eye
        cot=1/math.tan(math.radians(v[6])*.5)
        near,far=.035,180.
        proj=np.array([[cot*9/16,0,0,0],[0,cot,0,0],[0,0,(far+near)/(near-far),2*far*near/(near-far)],[0,0,-1,0]])
        return Pose(eye,proj@view,v[7:9],track)
