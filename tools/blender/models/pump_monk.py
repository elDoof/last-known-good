"""Pump Monk: took a vow of circulation. The staff is a tap, the heart is a pump, the robe is what they wrapped the pipes in."""
import math

import numpy as np
from mathutils import Vector

import kit as k

SHOT = dict(az=24, el=7)
P = k.Pose(x=5, y=2, z=14, about=(0, 0, .3))
SPIN = (0, 0, 360)  # a non-zero turn makes the spinner follow the pose
COWL = [(.72, 0), (.93, .14), (1.0, .36), (.94, .60), (.74, .80), (.42, .94), (.02, 1.02)]


def pleat(r, n=11, amp=.05, seg=66, sx=1.0, sy=1.0, phase=0.0):
    """Cloth section: a circle with soft folds."""
    out = []
    for i in range(seg):
        a = math.tau * i / seg
        q = r * (1 + amp * (math.sin(a * n + phase) + .35 * math.sin(a * 2 * n + 1)))
        out.append((q * math.cos(a) * sx, q * math.sin(a) * sy))
    return out


def build():
    m = k.Model("pump_monk", "enemy")
    body = m.part("body", (0, 0, .5), pose=P)
    body.add(_robe(), _belt())
    _heart(m)
    _head(m)
    _arms(m)
    body.geo = body.geo + k.Geo.join(_sandal().rz(s * 10 + 10).at(s * .17 + .05, -.42 + (.10 if s < 0 else 0), 0) for s in (1, -1))
    m.marker("fx_cast", P((0, -.6, 1.2)))
    m.marker("fx_hit", P((0, -.35, 1.0)))
    return m


def _robe():
    s = [(.50, .06, .075), (.475, .22, .070), (.41, .48, .060), (.34, .72, .045), (.285, .84, .03), (.33, .98, .035), (.37, 1.12, .025), (.33, 1.25, .02), (.20, 1.33, .01)]
    g = k.loft([(pleat(r, 11, a, sy=.92, phase=z * 1.6), (0, .02, z)) for r, z, a in s], "sepia", sharp=80)
    g += k.loft([(pleat(r, 11, .075, sy=.92, phase=.1), (0, .02, z)) for r, z in ((.50, .055), (.512, .10))], "frost", sharp=80)
    # short shoulder cape
    g += k.loft([(pleat(r, 9, a, 54, sy=.88, phase=1 + z), (0, .02, z)) for r, z, a in ((.455, 1.02, .05), (.43, 1.14, .035), (.35, 1.27, .02), (.19, 1.36, .0))], "sepia", sharp=80)
    g += k.loft([(pleat(r, 9, .05, 54, sy=.88, phase=2.02), (0, .02, z)) for r, z in ((.457, 1.015), (.466, 1.045))], "card_stock", sharp=80)
    return g


def _sandal():
    g = k.box(.17, .30, .045, .015, 2, "rubber").at(0, 0, .023) + k.box(.13, .16, .09, .03, 2, "dark_steel").at(0, .02, .085)
    return g + k.box(.18, .05, .035, .010, 1, "card_stock").at(0, -.035, .115) + k.row(k.cyl(.022, .06, .008, 8, "dark_steel").stand("front"), 3, (.045, 0, 0)).at(0, -.05, .065)


def _belt():
    """Knotted hose with three fittings: temperature, pressure, flow."""
    loop = [(.315 * math.cos(a), .02 + .30 * math.sin(a), .845 + .012 * math.sin(3 * a)) for a in (math.tau * i / 26 for i in range(26))]
    g = k.tube(loop, .026, 7, "bone", 0, closed=True) + k.sphere(.048, 12, 8, "bone").at(.12, -.27, .84)
    for x, l, bend in ((.10, .40, .02), (.16, .28, .05)):
        pts = [(x, -.29, .83), (x + bend, -.355, .83 - l * .4), (x + bend * .7, -.415, .83 - l * .8), (x + bend, -.43, .83 - l)]
        g += k.tube(pts, .021, 7, "bone", 4) + k.Geo.join(k.torus(.024, .011, 10, 5, "bone").at(pts[2][0], pts[2][1], pts[2][2] + d) for d in (0, .035, -.035))
        g += k.lathe([(.020, 0), (.030, .02), (.030, .06), (.022, .07)], 10, "brass", edge=(1,)).at(pts[3][0], pts[3][1], pts[3][2] - .06)
    return g


def _heart(m):
    """Circulation pump worn over the robe, plumbed straight in."""
    c = (0, -.345, 1.09)
    b = m.parts["body"]
    volute = k.lathe([(.155, -.06), (.165, .0), (.165, .05), (.150, .065), (.118, .065), (.118, .02)], 26, "oxblood", edge=(2, 3)).stand("front")
    f = m.part("float_heart", c, "body", pose=P)
    f.add(volute.at(*c), k.disc(.12, "bone", 24, .022).at(*c), k.ring(k.bolt(.013, .012, "steel").at(.142, -.064, 0), 6, "y", 30).at(*c))
    for s in (-1, 1):
        run = [(c[0] + s * .15, c[1] + .02, c[2] + .02), (c[0] + s * .23, c[1], c[2] + .06), (c[0] + s * .27, c[1] + .03, c[2] + .16), (c[0] + s * .24, c[1] + .14, c[2] + .24)]
        b.add(k.pipe(run, .030, "copper", seg=10, sub=3))
    imp = k.Geo.join(k.box(.020, .028, .085, .004, 1, "oxblood").rot(y=24).at(0, 0, .058).rot(y=i * 60) for i in range(6)) + k.cyl(.032, .04, .006, 14, "brass").stand("front").at(0, .012, 0)
    m.part("fan_impeller", (c[0], c[1] - .038, c[2]), "float_heart", rot=SPIN, pose=P).add_local(imp)


def _peak(c):
    """Pull the back of the cowl up and out into a point."""
    t = (c[:, 2] / .52).clip(0, 1)
    out = c.copy()
    out[:, 2] += .05 * t * (c[:, 1] > 0)
    out[:, 1] += .16 * t ** 2 + .03
    return out


def _shell(r, h, arc, mat, inside=False, z0=0.0):
    """Hood skin: a pointed dome with a wedge left open at the front."""
    prof = [(a * r, z0 + b * h) for a, b in COWL]
    return k.lathe(prof[::-1] if inside else prof, 22, mat, arc=arc, sharp=80).rz(-90 + (360 - arc) / 2)


def _head(m):
    z, arc = 1.28, 262
    h = m.part("head", (0, .02, z), "body", pose=P)
    h.add((_shell(.285, .50, arc, "sepia") + _shell(.262, .475, arc, "cloth_dark", True, .008)).warp(_peak).at(0, 0, z))
    rim = []
    for s in (1, -1):
        a = math.radians(-90 + s * (360 - arc) / 2)
        co = _peak(np.array([(r * .275 * math.cos(a), r * .275 * math.sin(a), q * .49) for r, q in COWL]))
        rim += [tuple(c) for c in (co if s > 0 else co[::-1][1:])]
    h.add(k.tube(rim, .024, 7, "card_stock", 2).at(0, 0, z))
    # the face: a sealed motor can with two patient lamps
    can = k.lathe([(.15, 0), (.175, .04), (.175, .13), (.15, .165), (0, .19)], 22, ["steel", "steel", "black_glass", "black_glass"], sharp=60).stand("front")
    h.add(can.scale(1, 1, 1.16).at(0, .03, z + .235), k.vents(.13, .045, 3, "dark_steel", frame=False).at(0, -.155, z + .125))
    lamp = k.slab([(-.046, -.028), (.046, -.028), (.052, -.002), (.040, .014), (-.036, .024)], .014, .004, mat="led_amber", back=False)
    lids = lamp.at(.070, -.142, z + .255) + k.box(.115, .03, .018, .004, 1, "steel").rot(y=11).at(.072, -.142, z + .288)
    m.part("eye_pair", (0, -.15, z + .255), "head", pose=P).add(lids.both())
    # halo
    c = (0, .20, z + .28)
    h.add(k.torus(.40, .020, 40, 8, "copper").stand("front").at(*c), k.ring(k.ringcyl(.034, .018, .05, .005, 10, "brass").stand("left").at(-.025, 0, .40), 4, "y", 45).at(*c))
    h.add(k.tube([(0, .20, z - .12), (0, .32, z - .10), (0, .30, z + .02), (0, .20, z + .10)], .018, 6, "copper", 4), k.tube([(0, .20, z - .12), (0, .20, z - .118)], .02, 6, "copper", 0))


def _hang(c, d, sag):
    """Drop the lower half of a sleeve towards the cuff."""
    t = (c @ np.array(d.normalized())) / d.length
    out = c.copy()
    out[:, 2] -= sag * t.clip(0, 1) ** 2 * (c[:, 2] < d.z * t)
    return out


def _sleeve(a, b, r0, r1, sag=.06):
    """Wide sleeve from shoulder a to cuff b, hanging at the cuff."""
    a, d = Vector(a), Vector(b) - Vector(a)
    secs = [(pleat(r0 + (r1 - r0) * (i / 5) ** 1.5, 6, .05 * i / 5, 30), (0, 0, d.length * i / 5)) for i in range(6)]
    g = k.loft(secs, "sepia", sharp=80) + k.ringcyl(r1 * .98, r1 * .80, .03, .006, 20, "card_stock").at(0, 0, d.length - .012)
    return g.aim(d).warp(lambda c: _hang(c, d, sag)).at(*a)


def _arms(m):
    # near hand: raised, a blessing or a request for quiet
    sh, wr = (.34, -.02, 1.16), (.56, -.42, 1.22)
    a = m.part("arm_L", sh, "body", pose=P)
    a.add(_sleeve(sh, wr, .11, .155, .14), k.segment((.50, -.32, 1.20), (.575, -.46, 1.30), .042, .036, "dark_steel", "tube"))
    a.add(k.hand(.15, "point", "dark_steel", "rubber").rot(z=14).at(.58, -.47, 1.29))
    # far hand: the crook
    sh, wr = (-.34, -.02, 1.16), (-.55, -.36, 1.02)
    a = m.part("arm_R", sh, "body", pose=P)
    a.add(_sleeve(sh, wr, .11, .150, .14), k.hand(.15, "grip", "dark_steel", "rubber").mirror().rot(x=70, z=30).at(-.56, -.38, 1.02))
    st = P(_crook(-.60, -.50, 1.88))
    a.geo = a.geo + st.at(0, 0, -st.bounds()[0][2])


def _crook(x, y, top):
    """Shepherd's crook, plumbed. It drips, on principle."""
    run = [(x, y, .04), (x, y, .6), (x, y, 1.2), (x, y, 1.60), (x + .02, y - .02, top - .10), (x + .10, y - .08, top - .015), (x + .20, y - .15, top - .06), (x + .235, y - .18, top - .17)]
    g = k.tube(run, .030, 10, "copper", 4)
    for z in (.10, .72, 1.42):
        g += k.lathe([(.034, 0), (.050, .01), (.050, .035), (.040, .045), (.050, .055), (.050, .08), (.034, .09)], 12, "brass", edge=(1, 4)).at(x, y, z)
    g += k.lathe([(.034, 0), (.050, .01), (.050, .06), (.034, .075)], 12, "brass", edge=(1,)).rx(180).at(x + .236, y - .18, top - .14)
    g += k.lathe([(0, 0), (.022, .025), (.016, .05), (0, .085)], 9, "teal", sharp=80).at(x + .237, y - .18, top - .295)
    handle = k.ring(k.capsule(.018, .10, 8, 3, "orange").stand("left"), 4)
    return g + k.cyl(.020, .10, .004, 10, "brass").at(x + .10, y - .08, top) + handle.at(x + .10, y - .08, top + .10)
