"""Coolant Leech: a length of cooling hose that learned to drink. The hot end is the full end."""
from mathutils import Vector

import kit as k

SHOT = dict(az=24, el=9)
#        x     y     z     radius
TAIL = ((.98, .34, .13, .055), (.74, .52, .13, .12), (.38, .50, .19, .185), (.02, .32, .245, .235), (-.20, .08, .30, .255), (-.16, -.08, .52, .235))
NECK = ((-.16, -.08, .52, .235), (-.05, -.06, .78, .205), (.03, .05, 1.04, .185), (.06, -.04, 1.28, .172), (.08, -.24, 1.40, .165))


def skin(pts, mat, grow=1.0, seg=16, sub=6):
    """Hose through (x, y, z, radius) points."""
    rad = [p[3] for p in pts]

    def size(t):
        f = t * (len(rad) - 1)
        i = min(int(f), len(rad) - 2)
        u = f - i
        u = u * u * (3 - 2 * u)
        return (rad[i] * (1 - u) + rad[i + 1] * u) * grow
    return k.tube([p[:3] for p in pts], 1.0, seg, mat, sub, size=size)


def band(at, d, r, turn=0):
    """Jubilee clip round the hose, square to direction d."""
    g = k.ringcyl(r * 1.05, r * .96, .045, .006, 22, "steel").at(0, 0, -.022)
    g += (k.box(.075, .055, .055, .008, 1, "dark_steel") + k.cyl(.020, .11, .004, 8, "steel").stand("left").at(-.02, 0, 0)).at(0, -r * 1.10, 0).rz(turn)
    return g.aim(d).at(*at)


def _between(pts, n):
    """Extra points along a hose, for the swallowed heat inside it."""
    out = [tuple(a[j] + (b[j] - a[j]) * i / n for j in range(4)) for a, b in zip(pts, pts[1:]) for i in range(n)]
    return out + [pts[-1]]


def bands(pts, idx):
    """Clips at the given points, each turned until its screw clears the floor."""
    g = k.Geo()
    for i in idx:
        d = Vector(pts[min(i + 1, len(pts) - 1)][:3]) - Vector(pts[i - 1][:3])
        tries = (band(pts[i][:3], d, pts[i][3], (180, 40, -50, 20)[i % 4] + t) for t in range(0, 360, 40))
        g += next(b for b in tries if b.bounds()[0][2] > -.012)
    return g


def build():
    m = k.Model("coolant_leech", "enemy")
    body = m.part("body", (-.10, .05, .30))
    body.add(skin(TAIL + NECK[1:2], "teal"), bands(TAIL, (2, 3, 4)), _belly_gauge(), _bubbles())
    body.add(k.label(.17, .10, "1.8 M", bar="teal", lines=1, seed=4).rot(x=-4, z=8).at(-.10, -.318, .60))
    _tail(m)
    _neck(m)
    _mouth(m)
    m.marker("fx_cast", (.14, -.8, 1.42))
    m.marker("fx_hit", (0, -.3, .9))
    return m


def _bubbles():
    spec = ((-.16, -.155, .47, .030), (-.09, -.18, .38, .022), (.10, .12, .36, .026), (.02, .08, .30, .018), (-.27, -.13, .40, .020))
    return k.Geo.join(k.sphere(r, 10, 6, "frost").at(x, y, z) for x, y, z, r in spec)


def _belly_gauge():
    """It keeps count."""
    g = k.gauge(.15, title="HEAT", rim="brass", needle=.84).rot(x=-10, z=24).at(.12, -.18, .30)
    return g + k.cyl(.05, .14, .008, 14, "brass").aim((.35, -1, .1)).at(.07, -.06, .29)


def _tail(m):
    """Drain cock. Somebody painted it orange as a warning."""
    t = m.part("tail_tap", (.74, .52, .13), "body")
    d = Vector((.30, -.24, .02))
    g = k.lathe([(.075, 0), (.075, .05), (.055, .07), (.075, .10), (.052, .12), (.072, .15), (.048, .17), (.048, .27), (.062, .28), (.062, .36), (.034, .37)],
                16, "brass", edge=(1, 3, 5)).aim(d).at(.92, .38, .13)
    g += k.cyl(.022, .11, .004, 10, "brass").at(1.10, .235, .15) + k.box(.24, .052, .026, .012, 2, "orange").rot(z=28).at(1.10, .235, .262)
    g += k.lathe([(.016, 0), (.024, .03), (.006, .075), (0, .085)], 8, "teal").rx(180).at(1.21, .15, .115)
    t.add(g)


def _neck(m):
    """Fluid runs from cold teal to something it should not have swallowed."""
    h = m.part("head", NECK[1][:3], "body")
    gulp = [(x, y, z, r * (1.13 if i % 2 else .95)) for i, (x, y, z, r) in enumerate(_between(NECK[1:], 2))]
    h.add(skin(gulp, "clear_tint", 1, 16, 4), skin(gulp, "led_amber", .93, 14, 4), bands(NECK, (1, 2, 3)))


def _mouth(m):
    """Barbed fitting opened out into a lamprey's idea of a smile."""
    at = Vector((.085, -.27, 1.41))
    pose = k.Pose(x=-6, z=20, move=at)
    neck = k.lathe([(.150, -.10), (.205, -.06), (.160, .0), (.205, .04), (.165, .10), (.215, .14), (.19, .20)], 24, "brass", edge=(0, 2, 4)).stand("front")
    lip = k.lathe([(.19, .18), (.30, .24), (.335, .30), (.335, .345), (.30, .37), (.255, .35), (.20, .26), (.13, .16)], 28,
                  ["dark_steel", "dark_steel", "rubber", "rubber", "rubber", "oxblood", "oxblood"], edge=(1, 2)).stand("front")
    g = neck + lip + k.disc(.185, "led_amber", 20, .203) + k.disc(.10, "black_glass", 16, .207)
    outer = k.cyl(.036, .14, .002, 7, "bone", .003).rot(y=-64).at(.275, -.325, 0)
    inner = k.cyl(.026, .10, .002, 6, "bone", .003).rot(y=-70).at(.190, -.255, 0)
    teeth = k.Geo.join(outer.rot(y=i * 36 + (6 if i % 3 == 0 else 0)) for i in range(10)) + k.ring(inner, 8, "y", 15)
    h = m.part("head_mouth", tuple(at), "head")
    h.add(pose(g + teeth))
    barb = k.claw(.24, .036, 55, "copper", 7)
    m.part("jaw", pose((0, -.30, -.30)), "head_mouth").add(
        pose(k.Geo.join(barb.rot(x=100, z=s * 26).at(s * .15, -.26, -.295) for s in (-1, 1)) + k.box(.36, .07, .06, .015, 1, "brass").at(0, -.25, -.30)))
    for name, s, r in (("eye_L", 1, .062), ("eye_R", -1, .050)):
        c = (s * .20, -.12, .29 + (.03 if s > 0 else 0))
        stalk = k.limb([(s * .12, .02, .14), (s * .19, -.02, .25)], .026, 1, "graphite", "graphite", "brass")
        eye = k.lens(r, .06, "graphite", pupil="led_red").rot(x=4, z=s * 6).at(*c)
        m.part(name, pose(c), "head_mouth").add(pose(stalk + eye + k.cyl(r * .8, .07, .008, 14, "graphite").stand("back").at(*c)))
