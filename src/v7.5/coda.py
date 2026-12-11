"""Carry the exterior master shot through the open right light and turn past the lamp."""
from v5.camera import Camera
from v6.shots import TRACKS
from v7.film import Cut

RETURN_SHOT = len(TRACKS)-1


class ReturnCut(Cut):
    def __init__(self, window):
        super().__init__(window)
        approach = TRACKS[-1][:2]
        self.begin = approach[0][0]
        # Camera keys are eye, look-at, vertical field of view and lens shift.
        # The fixed glass is at x < 0. The open right sash projects toward positive Z.
        self.coda = Camera([approach + [
            (146.12, (-.31,.09,3.30), (.19,.11,-.53), 39., (.000,.018)),
            (147.10, (.08,.12,1.99), (.39,.09,-1.20), 46., (.000,.016)),
            (147.85, (.41,.12,.80), (.46,.02,-1.87), 53., (.000,.014)),
            (148.47, (.52,.08,-.19), (.64,-.10,-2.37), 56., (.000,.012)),
            (149.00, (.53,.01,-.88), (.98,-.22,-2.43), 57., (.002,.010)),
            (149.54, (.39,-.10,-1.42), (1.63,-.31,-2.23), 58., (.012,.014)),
            (150.08, (.13,-.22,-1.78), (2.08,-.17,-1.35), 58., (.036,.018)),
            (150.68, (-.17,-.37,-2.05), (1.57,.09,-.12), 54., (.080,.022)),
            (151.34, (-.36,-.50,-2.22), (1.07,.12,.05), 50., (.130,.023)),
            (152.14, (-.45,-.55,-2.30), (.99,.10,.08), 48.6, (.155,.022)),
            (153.62, (-.48,-.58,-2.35), (1.00,.08,.12), 48., (.160,.022)),
        ]])

    def sample(self, t):
        if t < self.begin:
            return super().sample(t)
        pose = self.coda.sample(t)
        pose.segment = RETURN_SHOT
        return pose
