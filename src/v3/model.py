"""The casement, painted wooden sill, brass fittings and traveller's goggles."""
import math

import numpy as np


def rgb(value):
    return tuple(int(value[i:i + 2], 16) / 255 for i in (0, 2, 4))


class Mesh:
    def __init__(self):
        self.vertices = []

    def polygon(self, points, color, part=0, material=0, facing=None):
        pts = np.array(points, dtype=float)
        normal = np.cross(pts[1] - pts[0], pts[2] - pts[0])
        length = np.linalg.norm(normal)
        if length < 1e-8:
            return
        normal /= length
        if facing is not None and np.dot(normal, facing) < 0:
            normal *= -1
        tint = rgb(color)
        for i in range(1, len(pts) - 1):
            for point in (pts[0], pts[i], pts[i + 1]):
                self.vertices.append((*point, *normal, *tint, part, material))

    def data(self):
        return np.asarray(self.vertices, 'f4')


def rounded_rect(w, h, radius):
    """Counterclockwise contour, starting at the lower right."""
    result = []
    radius = min(w / 2, h / 2, radius)
    for cx, cy, start in [(1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)]:
        for angle in np.linspace(start, start + 90, 5):
            a = math.radians(angle)
            result.append((cx * (w / 2 - radius) + radius * math.cos(a),
                           cy * (h / 2 - radius) + radius * math.sin(a)))
    return np.array(result)


def oval(w, h, n=36):
    a = np.arange(n) * 2 * math.pi / n
    return np.column_stack((w / 2 * np.cos(a), h / 2 * np.sin(a)))


def level(contour, z, origin):
    return np.column_stack((contour, np.full(len(contour), z))) + origin


def join(mesh, a, b, color, part=0, material=0, inward=False):
    for i in range(len(a)):
        j = (i + 1) % len(a)
        points = [a[i], a[j], b[j], b[i]]
        mesh.polygon(points[::-1] if inward else points, color, part, material)


def frame(mesh, center, outer, inner, radius, bevel, depth, paints, part=0, ellipse=False):
    """Build continuous outer and inner reveals with a narrow chamfer on the face."""
    w, h = outer
    iw, ih = inner

    def contour(width, height, r):
        return oval(width, height) if ellipse else rounded_rect(width, height, max(.008, r))

    back = level(contour(w, h, radius), -depth, center)
    outer_edge = level(contour(w, h, radius), -bevel, center)
    front = level(contour(w - 2 * bevel, h - 2 * bevel, radius - bevel), 0, center)
    lip = level(contour(iw + 2 * bevel, ih + 2 * bevel, radius - bevel), 0, center)
    inner_edge = level(contour(iw, ih, radius), -bevel, center)
    inner_back = level(contour(iw, ih, radius), -depth, center)
    body, edge, face, trim, reveal = paints
    join(mesh, back, outer_edge, body, part)
    join(mesh, outer_edge, front, edge, part)
    join(mesh, front, lip, face, part)
    join(mesh, lip, inner_edge, trim, part)
    join(mesh, inner_edge, inner_back, reveal, part)
    join(mesh, inner_back, back, body, part)


def solid(mesh, center, whd, colors, bevel=.02, radius=.03, part=0, shape=None, material=0):
    w, h, d = whd
    factory = shape or (lambda a, b: rounded_rect(a, b, min(radius, a / 2, b / 2)))
    bevel = min(bevel, d * .48, w * .23, h * .23)
    contour = factory(w, h)
    a = level(contour, -d / 2, center)
    b = level(contour, d / 2 - bevel, center)
    c = level(factory(w - 2 * bevel, h - 2 * bevel), d / 2, center)
    join(mesh, a, b, colors[0], part, material)
    join(mesh, b, c, colors[1], part, material)
    mesh.polygon(c, colors[2], part, material, facing=(0, 0, 1))
    mesh.polygon(a[::-1], colors[0], part, material, facing=(0, 0, -1))


def patch(mesh, pts, color, part=0, material=0):
    mesh.polygon(pts, color, part, material, facing=(0, 0, 1))


def ribbon(mesh, path, width, color, part=0):
    """A narrow flat strip in the plane of the glass."""
    p = np.array(path, dtype=float)
    tangent = np.gradient(p[:, :2], axis=0)
    side = np.column_stack((-tangent[:, 1], tangent[:, 0], np.zeros(len(p))))
    side *= width / (2 * np.linalg.norm(side, axis=1, keepdims=True) + 1e-9)
    for i in range(len(p) - 1):
        patch(mesh, [p[i] - side[i], p[i + 1] - side[i + 1],
                     p[i + 1] + side[i + 1], p[i] + side[i]], color, part)


def through(points):
    """A soft, folded strap through the specified control points."""
    p = np.array([points[0], *points, points[-1]])
    curve = []
    for a,b,c,d in zip(p,p[1:],p[2:],p[3:]):
        for t in np.arange(8)/8:
            curve.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
    return [*curve, points[-1]]


def goggles(mesh):
    # Folded strap, two enamel rims, faceted blue glass and a brass nose bridge.
    strap = through([(-1.44, -1.26, .42), (-1.51, -1.17, .39), (-1.50, -1.035, .32),
                     (-1.40, -.982, .28), (-1.19, -1.02, .30), (-.75, -1.17, .39),
                     (-.21, -1.23, .44)])
    ribbon(mesh, strap, .099, '30294B')
    ribbon(mesh, [(x, y + .030, z + .006) for x, y, z in strap], .012, '90839E')
    bridge = [(-.94, -1.18, .61), (-.84, -1.11, .62), (-.77, -1.11, .62), (-.66, -1.18, .61)]
    ribbon(mesh, bridge, .075, '302941')
    ribbon(mesh, [(x, y + .021, z + .012) for x, y, z in bridge], .029, 'E8C899')
    for k, cx in enumerate((-1.115, -.488)):
        cy = -1.18 + k * .012
        frame(mesh, (cx, cy, .645), (.54, .37), (.435, .265), .06, .012, .14,
              ('39314E', 'D5CAE0', '9281AC', 'C6C1C4', '464160'), ellipse=True)
        solid(mesh, (cx, cy, .615), (.455, .285, .037), ('414573', '8286BA', '626DAF'),
              bevel=.009, shape=oval, material=2)
        patch(mesh, [(cx - .164, cy + .052, .643), (cx - .097, cy + .106, .643),
                     (cx + .060, cy + .111, .643), (cx - .096, cy + .024, .643)], 'B4ECE1')
        patch(mesh, [(cx + .013, cy + .098, .645), (cx + .090, cy + .087, .645),
                     (cx - .012, cy + .033, .645)], 'E2E6D7')
    for x in (-1.413, -.189):
        solid(mesh, (x, -1.17, .54), (.073, .145, .09),
              ('504664', 'DDC397', 'A08784'), bevel=.012)


def curtain(mesh, sign):
    # A few ink-violet folds at the reveal, like the two edges of the cover.
    outer = 1.49
    widths = (.0, .045, .092, .140, .195)
    colors = ('39304D', '665470', '55435E', '776379')
    for i, color in enumerate(colors):
        strip = []
        for j, y in enumerate((-1.30, -.72, .05, .74, 1.31)):
            fullness = (.68, .45, .47, .76, 1.0)[j]
            strip.append([(sign * (outer - widths[k] * fullness), y,
                           -.156 + .027 * math.cos(k * 2.2)) for k in (i, i + 1)])
        for a, b in zip(strip, strip[1:]):
            patch(mesh, [a[0], a[1], b[1], b[0]], color)


HINGE_X = 1.485


def window_model():
    wood, glass = Mesh(), Mesh()
    frame(wood, (0, 0, .075), (3.38, 2.98), (3.015, 2.655), .063, .038, .40,
          ('55435E', 'C8AB98', 'DCBD99', 'FADEAA', '8C7380'))
    # A fine plum seam around the golden surround.
    frame(wood, (0, 0, .08), (3.303, 2.906), (3.28, 2.883), .038, .002, .008,
          ('936F76', 'AA8684', 'A48482', 'B89A8C', '936F76'))
    patch(wood, [(-1.53, -1.35, -.267), (1.53, -1.35, -.267),
                 (1.53, 1.35, -.267), (-1.53, 1.35, -.267)], 'EFD9AC', material=1)
    for s in (-1, 1):
        curtain(wood, s)

    for part, cx in enumerate((-.751, .751)):
        frame(wood, (cx, 0, .138), (1.497, 2.644), (1.313, 2.446), .028, .014, .124,
              ('56445B', 'C8AD9C', '9E848B', 'F0D4A7', '766078'), part)
        stile = -.052 if part == 0 else .052
        solid(wood, (stile,0,.14),(.045,2.57,.014),
              ('655269','826E79','806A78'),bevel=.003,radius=.008,part=part)
        # The glazing putty catches a thin line of cream-coloured light.
        frame(wood, (cx, 0, .066), (1.320, 2.454), (1.291, 2.425), .021, .003, .015,
              ('A28887', 'E8D3AC', 'DECAAA', 'F3E2BA', 'AC9592'), part)
        patch(glass, [(cx - .650, -1.215, .041), (cx + .650, -1.215, .041),
                      (cx + .650, 1.215, .041), (cx - .650, 1.215, .041)], 'FAE8BF', part)

    # A sill with a soft ivory top, a narrow gilded lip and a dark shadow underneath.
    solid(wood, (0, -1.505, .077), (3.64, .170, .80),
          ('86697A', 'E7CBA6', 'E2BE9D'), .041, .075)
    solid(wood, (0, -1.615, .035), (3.43, .089, .65),
          ('5D4961', 'AB8A89', 'B7968D'), .020, .045)
    for y in (-.79, .79):
        solid(wood, (1.49, y, .150), (.065, .190, .092),
              ('796078', 'EBCCA0', 'B18D77'), bevel=.017)
    # Lever at the free edge of the moving right sash.
    solid(wood, (.060, -.210, .168), (.081, .256, .067),
          ('716070', 'EDD6AC', '987D79'), bevel=.012, part=1)
    solid(wood, (.122, -.174, .229), (.198, .054, .104),
          ('5E5465', 'EAD1A1', 'B29A8C'), bevel=.012, part=1)
    goggles(wood)
    return wood.data(), glass.data()
