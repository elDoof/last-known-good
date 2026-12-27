"""Heatpipe Eel: moves heat from where it is to where you are. Frost at the tail, fire at the teeth, fins all the way."""
import math

from mathutils import Matrix, Vector

import kit as k
from models.leviathan_loop import path_of

SHOT = dict(az=28, el=9)
#        x     y     z    radius
RUN = ((-.52, .46, .125, .060, ""), (-.16, .62, .130, .085, ""), (.30, .56, .150, .110, ""), (.56, .24, .165, .125, ""), (.36, -.08, .185, .135, ""), (-.06, -.02, .36, .135, ""),
       (-.22, .16, .68, .130, ""), (-.08, .28, 1.02, .125, ""), (.04, .14, 1.32, .120, ""), (.06, -.10, 1.44, .120, ""))
SUB = 7
HEAD = k.Pose(x=6, y=-5, z=18, move=(.075, -.22, 1.45))


def _frames():
    """Centre, radius, forward and up for every sub-step."""
    pts, rad = path_of(RUN, SUB)
    out = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        # outwards: away from the middle of the coil low down, backwards once it rears
        guide = Vector((0, 0, 1)) if p.z < .30 else Vector((0, .9, .25)).lerp(Vector((0, 0, 1)), max(0, (p.z - 1.25) / .3))
        up = (guide - d * guide.dot(d)).normalized()
        out.append((p, rad[i], d, up))
    return out


def build():
    m = k.Model("heatpipe_eel", "enemy")
    fr = _frames()
    cut = 5 * SUB
    m.part("body", (.10, .20, .18)).add(_pipes(fr[:cut + 2]), _fins(fr, 6, cut, 3), _clips(fr, (12, 22, 32)), _frost(fr), _plate(fr))
    n = m.part("head", tuple(fr[cut][0]), "body")
    n.add(_pipes(fr[cut:]), _fins(fr, cut + 1, len(fr) - 5, 3), _clips(fr, (43, 54)))
    _tail(m, fr)
    _face(m)
    m.marker("fx_cast", HEAD((0, -.6, 0)))
    m.marker("fx_hit", tuple(fr[cut + 8][0]))
    return m


def _pipes(fr):
    """Three heat pipes side by side, flattened where they were bent in a hurry."""
    g = k.Geo()
    for j, off in ((0, -1), (1, 0), (2, 1)):
        path = [p + d.cross(u) * (r * .62 * off) + u * (r * (.12 if off == 0 else -.10)) for p, r, d, u in fr]
        rad = [r * .46 for _, r, _, _ in fr]
        n = len(rad) - 1
        g += k.sweep(k.circle2(1, 10), path, "copper", size=lambda t, rad=rad, n=n: rad[min(int(round(t * n)), n)])
    return g


def _fins(fr, i0, i1, step):
    """Dorsal fin, and pectoral, and everything else: thin plates threaded on the pipes."""
    g = k.Geo()
    for i in range(i0, i1, step):
        p, r, d, u = fr[i]
        side = d.cross(u)
        t = i / len(fr)
        crest = .62 + .75 * math.sin(math.pi * min(1, t * 1.15)) + .10 * (i % 2)
        w = r * 1.42
        o = k.round2([(-w, -r * .82), (w, -r * .82), (w * 1.02, r * .55), (w * .42, r * (1.0 + crest)), (0, r * (1.35 + crest)), (-w * .42, r * (1.0 + crest)), (-w * 1.02, r * .55)], r * .16, 1)
        plate = k.slab(o, .011, 0, seg=1, mat="steel" if i % 4 else "bone").at(0, .0055, 0)
        g += _basis(plate, side, -d, u).at(*p)
    return g


def _basis(g, x, y, z):
    """Turn geometry so its own axes point along x, y and z."""
    return g.xf(Matrix((x, y, z)).transposed().to_4x4())


def _clips(fr, idx):
    """Spring clips with thumb screws."""
    g = k.Geo()
    for i in idx:
        p, r, d, u = fr[i]
        side = d.cross(u)
        c = k.box(r * 3.1, r * .55, r * .34, .008, 1, "graphite").at(0, 0, -r * .55)
        for s in (-1, 1):
            c += k.cyl(r * .26, r * .60, .004, 10, "orange").at(s * r * 1.72, 0, -r * .62) + k.spring(r * .20, r * .5, 4, r * .035, "steel", 6).at(s * r * 1.72, 0, -r * 1.05) if p.z > .3 else k.cyl(r * .26, r * .45, .004, 10, "orange").at(s * r * 1.72, 0, -r * .45)
        g += _basis(c, side, -d, u).at(*p)
    return g


def _plate(fr):
    """Dropped thermal paste. It leaves a trail when it is happy."""
    o = [(.17 * math.cos(a) * (1 + .25 * math.sin(3 * a)), .10 * math.sin(a) * (1 + .2 * math.sin(2 * a))) for a in (math.tau * i / 18 for i in range(18))]
    return k.slab(o, .010, .005, mat="putty", back=False, seg=1).face("top").rz(30).at(-.34, -.22, 0) + k.slab([(x * .5, z * .5) for x, z in o], .008, .004, mat="putty", back=False, seg=1).face("top").at(-.12, -.36, 0)


def _frost(fr):
    """The cold end."""
    g = k.Geo()
    for i, s, sd in ((2, 1.15, 1), (6, .95, 2), (10, .8, 3), (15, .62, 4)):
        p, r, d, u = fr[i]
        g += k.lumpy(k.sphere(r * 1.45 * s, 12, 7, "frost", .8), r * .25, 9, sd).at(*(p + u * r * .35))
    return g


def _tail(m, fr):
    """Case fan for a fluke."""
    p, r, d, u = fr[0]
    t = m.part("tail_fan", tuple(p), "body")
    out = -d
    c = p + out * .13 + Vector((0, 0, .055))
    fan = k.fan(.34, .06, 7, frame="graphite", blade="teal", hub_label="label", thick=.006)
    yaw = math.degrees(math.atan2(out.x, -out.y))
    t.add(fan.only("shroud").rot(x=-8, z=yaw + 62).at(*c), k.segment(tuple(p), tuple(p + out * .04), r * 1.3, r, "graphite", "box"), k.lumpy(k.sphere(.075, 10, 6, "frost", .5), .02, 12, 7).at(c.x, c.y, c.z + .165))
    m.part("fan_tail", tuple(c), "tail_fan", rot=(-8, 0, yaw + 62)).add_local(fan.only("rotor"))


# ---------------------------------------------------------------- face
def _face(m):
    """CPU block. The contact patch is the gums."""
    h = m.parts["head"]
    g = k.box(.40, .34, .13, .022, 2, "copper", taper=(.90, .86), shift=(0, .02)).at(0, -.04, .075) + k.box(.34, .28, .045, .012, 2, "steel").at(0, -.02, .150)
    g += k.Geo.join(k.box(.010, .24, .050, 0, 1, "steel").at(x, -.02, .185) for x in (-.13, -.095, -.06, -.025, .025, .06, .095, .13))
    # snout, flattened by a heatsink clamp
    g += k.hull([(-.17, -.20, .02), (.17, -.20, .02), (-.17, -.20, .13), (.17, -.20, .13), (-.12, -.40, .02), (.12, -.40, .02), (-.10, -.38, .085), (.10, -.38, .085)], .016, 2, "copper")
    g += k.Geo.join(k.disc(.013, "black_glass", 8, .002).rot(x=-24).at(s * .045, -.397, .068) for s in (-1, 1)) + k.quad(.24, .20, "led_amber").face("bottom").at(0, -.26, .006)
    g += k.disc(.105, "led_amber", 18, .002).at(0, -.085, -.02) + k.box(.32, .16, .13, .03, 2, "graphite").at(0, .02, -.02)
    for s in (-1, 1):  # mounting ears with screws: fins, of a kind
        ear = k.slab(k.round2([(.0, -.05), (.17, .02), (.20, .10), (.12, .09), (.0, .05)], .012, 2), .018, .005, [k.circle2(.018, 10, .155, .062)], 1, "steel")
        ear = ear if s > 0 else ear.mirror()
        g += ear.rot(x=-70, z=s * 6).at(s * .17, .02, .075) + k.cyl(.024, .055, .005, 10, "orange").at(s * .325, .075, .060)
    for i, (x, y, l) in enumerate(((.142, -.245, .055), (.128, -.315, .078), (.108, -.378, .060), (.045, -.402, .085))):
        g += k.cyl(.017, l, .002, 6, "bone", .003).rx(180).at(x, y, .022) + k.cyl(.017, l, .002, 6, "bone", .003).rx(180).at(-x, y, .022)
    h.add(HEAD(g))
    for name, s in (("eye_L", 1), ("eye_R", -1)):
        at = (s * .165, -.165, .175)
        eye = k.sphere(.062, 14, 9, "black_glass") + k.slab([(-.040, -.012), (.042, -.006), (.036, .020), (-.034, .006)], .008, .002, mat="led_amber", back=False).at(0, -.058, 0) + k.ringcyl(.068, .050, .03, .005, 14, "brass").stand("front").at(0, .010, 0)
        brow = k.box(.14, .075, .026, .008, 1, "graphite").rot(x=10, y=16).at(-.002, -.014, .050)
        q = (eye + brow).rz(40)
        m.part(name, HEAD(at), "head").add(HEAD((q if s > 0 else q.mirror()).at(*at)))
    hinge = (0, -.01, -.015)
    j = m.part("jaw", HEAD(hinge), "head")
    low = k.hull([(-.16, -.02, -.02), (.16, -.02, -.02), (-.14, -.02, -.085), (.14, -.02, -.085), (-.115, -.35, -.02), (.115, -.35, -.02), (-.085, -.33, -.065), (.085, -.33, -.065)], .014, 2, "copper")
    low += k.quad(.20, .27, "oxblood").face("top").at(0, -.20, -.0035)
    for x, y, l in ((.128, -.225, .055), (.112, -.290, .070), (.090, -.345, .050), (.030, -.352, .068)):
        low += k.cyl(.015, l, .002, 6, "bone", .003).at(x, y, -.012) + k.cyl(.015, l, .002, 6, "bone", .003).at(-x, y, -.012)
    j.add(HEAD(low.rot(x=24, about=hinge)))
