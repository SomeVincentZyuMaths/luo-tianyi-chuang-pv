"""Place the sound bars on the same optical surface as each live inscription."""
from bisect import bisect_right
from dataclasses import dataclass

import numpy as np

from directions import OBSERVATORY, PLATFORM, BEACON
from v6.subtitles import smooth


@dataclass
class MeterSite:
    anchor: object
    right: object
    up: object
    forward: object
    em: float
    x: float
    y: float
    span: float
    skin: bool


def lettering_type(previous):
    class Lettering(previous.Lettering):
        def attach_camera(self, camera):
            # The fixed galactic inscriptions belong to the original sky shot.
            super().attach_camera(getattr(camera, 'window', camera))
            self.camera = camera

        def cue_site(self, pose, cue):
            shot = pose.segment
            if shot not in (OBSERVATORY, PLATFORM, BEACON):
                return super().cue_site(pose, cue)
            if shot == OBSERVATORY:
                target = pose.project((-.34, .873, .04))
                x, y = 481. + .115 * (target[0] - 1140.), 605.
                depth, em = .62, .122
            elif shot == PLATFORM:
                low = self.time >= 108.23
                x, y = (640., 656.) if low else (548., 610.)
                x += (self.time - (108.23 if low else 103.21)) * (7. if low else -5.)
                depth, em = 1.25, .130
            else:
                target = pose.project((-.78, 3.87, 5.81))
                x, y = 570. + .12*(target[0] - 1020.), 584.
                depth, em = 2.1, .128
            return previous.focal_plane(pose, (x, y), depth, em)

        def draw(self, t, pose):
            self.time = t
            self.live_sites = []
            self.credit_site = None
            self.lead = None
            i = bisect_right(self.starts,t)-1
            overlap = [q for q in self.cues[max(0,i-1):i+1] if q.start<=t<q.stop]
            if len(overlap) == 2:
                # Choose a single legible set of strokes during the inherited optical crossfade.
                def opacity(q):
                    enter = smooth((t-q.start)/max(.075,min(.17,q.first-q.start+.025)))
                    leave = smooth((q.stop-t)/max(.10,min(.24,q.stop-q.last+.06)))
                    return enter*leave
                self.lead = max(overlap,key=lambda q:(q.first<=t<=q.last,opacity(q)))
                self.ink = min(1.,sum(opacity(q) for q in overlap))
            super().draw(t, pose)

        @staticmethod
        def meter_site(vao, site, scale, skin, shift, credit=False):
            anchor, right, up, forward, unit = site
            anchor = anchor + right*shift[0] + up*shift[1] + forward*shift[2]
            x0, x1, bottom = vao.extra
            width = np.clip(x1-x0+.80, 3.50, 5.45)
            if bottom < -.15:
                width = 2.65
            if credit:
                width = np.clip(x1-x0+.70, 4.6, 7.3)
            return MeterSite(anchor, right, up, forward, unit*scale,
                             (x0+x1)*.5, bottom-(.94 if credit else .89), width, skin)

        def layer(self, vao, site, scale, alpha, role, t, skin, shift=(0.,0.,0.)):
            if self.lead is not None and role in (0,1):
                if vao is not (self.lead.main if role==0 else self.lead.echo):
                    return
                if role==0:
                    alpha=self.ink
            if self.segment in (OBSERVATORY, PLATFORM, BEACON) and role == 1:
                alpha *= .27 if self.segment == OBSERVATORY else .37
                scale *= .84
            super().layer(vao, site, scale, alpha, role, t, skin, shift)
            if role == 0:
                self.live_sites.append((self.meter_site(vao, site, scale, skin, shift), alpha))
            elif role == 2:
                self.credit_site = self.meter_site(vao, site, scale, skin, shift, True), alpha

        def quiet_site(self, pose, event):
            if isinstance(event, int):
                _, byline, _, _ = self.labels[event]
                if pose.segment == 6:
                    site = previous.focal_plane(pose, (975.,508.), .92, .100)
                    scale, shift = .53, (0., -site[4]*.98, 0.)
                else:
                    site = self.window_site(pose, -1, 0)
                    scale = .48
                    shift = ((1. if event==1 else -1.)*(.58 if event==0 else .54), -1.13*site[4], 0.)
                return self.meter_site(byline, site, scale, site[3][2]<0, shift, True)
            site = self.cue_site(pose, event)
            return self.meter_site(event.main, site, 1., site[3][2]<0, (0.,-.020,0.))

        def meter_sites(self, pose):
            active = self.live_sites or ([self.credit_site] if self.credit_site else [])
            if active:
                total = sum(a for _, a in active)
                if total < .0001:
                    return [(active[-1][0], .64)]
                power = .64 + .36 * min(1., total)
                return [(site, power*a/total) for site, a in active]
            t = self.time
            i = bisect_right(self.camera.starts, t)
            left = self.camera.starts[max(0,i-1)]
            right = self.camera.starts[i] if i < len(self.camera.starts) else self.duration
            events = [(q.start,q.stop,q) for q in self.cues if q.stop>left and q.start<right]
            events += [(start,end,j) for j,(_,_,start,end) in enumerate(self.labels) if end>left and start<right]
            past = max((q for q in events if q[1]<=t), key=lambda q:q[1], default=None)
            future = min((q for q in events if q[0]>=t), key=lambda q:q[0], default=None)
            if past and future:
                weight = smooth((t-past[1])/max(.001, future[0]-past[1]))
                return [(self.quiet_site(pose,e[2]), .64*a) for e,a in ((past,1-weight),(future,weight)) if a>.001]
            event = past or future
            if event:
                return [(self.quiet_site(pose,event[2]), .64)]
            site = previous.focal_plane(pose, (960.,604.), 1., .115)
            return [(MeterSite(*site, 0., -.89, 3.7, False), .58)]
    return Lettering
