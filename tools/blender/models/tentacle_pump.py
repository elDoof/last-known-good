"""Tentacle Pump: one of the Loop's many hearts. It would prefer to be asked. Up through the floor, flange and all."""
import math

from mathutils import Vector

import kit as k
from models.leviathan_loop import flange, path_of, sight_glass, wheel

SHOT = dict(az=26, el=9)
#        x     y    z    radius
RUN = ((.10, .10, .04, .170, ""), (.12, .12, .24, .165, ""), (.02, .20, .48, .150, ""), (-.16, .12, .72, .135, ""), (-.12, -.06, .93, .125, ""), (.02, -.18, .96, .125, ""))
HEAD = k.Pose(x=8, y=-6, z=18, move=(.03, -.20, .96))
LASH = ((.17, .10, .34, .060, ""), (.40, .06, .36, .056, ""), (.55, -.06, .54, .048, ""), (.48, -.16, .74, .038, ""), (.60, -.24, .86, .026, ""))


def hose(run, mat, seg=14, sub=6, grow=1.0):
    pts, rad = path_of(run, sub)
    n = len(rad) - 1
    return k.sweep(k.circle2(1, seg), pts, mat, size=lambda t: rad[min(int(round(t * n)), n)] * grow)


def suckers(run, idx, side, s=1.0, sub=6):
    """Cups along one side of a hose, each on its own little stem."""
    pts, rad = path_of(run, sub)
    g = k.Geo()
    for i in idx:
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        n = Vector(side)
        n = (n - d * n.dot(d)).normalized()
        r = rad[i] * .42 * s
        cup = k.lathe([(r * .45, -r * .2), (r * .55, r * .25), (r * 1.0, r * .62), (r * .92, r * .70), (r * .30, r * .34), (0, r * .32)], 12, ["rubber", "rubber", "oxblood", "oxblood", "graphite"], sharp=60)
        g += cup.aim(n).at(*(pts[i] + n * rad[i] * .97))
    return g


def build():
    m = k.Model("tentacle_pump", "minion")
    m.part("body", (.10, .10, .12)).add(_floor())
    t = m.part("tail_riser", (.10, .10, .12), "body")
    t.add(hose(RUN, "teal", 16), _bands(), suckers(RUN, (9, 13, 17, 21), (-.4, -1, -.1)))
    _head(m)
    _lash(m)
    m.marker("fx_cast", HEAD((0, -.45, 0)))
    m.marker("fx_hit", (0, -.1, .7))
    return m


def _bands():
    pts, rad = path_of(RUN, 6)
    g = k.Geo()
    for i, c in ((4, "bone"), (11, "bone"), (15, "steel"), (19, "bone"), (24, "steel")):
        d = pts[i + 1] - pts[i - 1]
        g += k.ringcyl(rad[i] * 1.06, rad[i] * .94, .035, .008, 20, c).at(0, 0, -.017).aim(d).at(*pts[i])
    return g


def _floor():
    """Raised tile, blown open. The bolts were tightened by somebody thorough."""
    tile = k.round2([(-.40, -.36), (.40, -.36), (.40, .16), (.30, .22), (.38, .34), (.12, .36), (.04, .30), (-.10, .37), (-.40, .36)], .012, 1)
    g = k.slab(tile, .045, .010, [k.circle2(.21, 18, .10, -.10)], 1, "putty").face("top").scale(1, 1, 1).at(0, 0, 0)
    g = g.at(0, 0, -g.bounds()[0][2])
    g += k.quad(.70, .010, "putty_dark").face("top").at(0, -.27, .0455) + k.hazard(.30, .06).face("top").rz(4).at(-.18, -.30, .046)
    g += flange(.185, 8).at(.10, .10, .115) + k.cyl(.20, .10, .010, 20, "graphite").at(.10, .10, .01)
    for x, y, r, a in ((-.32, .22, .075, 20), (.36, .24, .060, 70), (-.12, .30, .05, 45)):  # rubble
        g += k.hull([(r * math.cos(b + i), r * .8 * math.sin(b + i), z) for i, z in ((0, 0), (.5, r * .7)) for b in (0, 1.3, 2.7, 4.2)], .008, 1, "putty_dark").rz(a).at(x, y, .043)
    g += k.cyl(.009, .24, .002, 6, "steel").at(-.27, -.20, .04) + (k.slab(k.rect2(.23, .12, .012, 2), .012, .003, mat="card_stock") + k.print_text("ASK FIRST", .034, "oxblood").at(0, -.012, 0)).rot(x=-8, y=-7, z=10).at(-.27, -.205, .29)
    puddle = [(.20 * math.cos(q) * (1 + .2 * math.sin(3 * q)), .13 * math.sin(q) * (1 + .2 * math.cos(2 * q))) for q in (math.tau * i / 16 for i in range(16))]
    return g + k.slab(puddle, .006, .003, mat="ice", back=False, seg=1).face("top").at(-.24, -.10, .045)


def _head(m):
    """Volute casing on its side: inlet for a mouth, sight glass for an eye."""
    h = m.part("head", HEAD((0, .12, 0)), "body")
    g = k.lathe([(0, -.175), (.10, -.17), (.16, -.16), (.225, -.13), (.245, -.05), (.245, .03), (.215, .09), (.150, .115)], 26, ["bone"] * 4 + ["teal", "bone", "bone"], edge=(4, 5, 6), sharp=40).stand("front")
    g += k.cyl(.115, .10, .012, 20, "steel").stand("back").at(0, .13, 0) + k.ring(k.cyl(.012, .022, 0, 6, "brass").stand("front").at(.205, -.094, 0), 10, "y")
    # outlet, like a spout or a very short trunk
    out = k.cyl(.070, .15, .010, 16, "bone") + k.cyl(.098, .030, .008, 18, "dark_steel").at(0, 0, .13) + k.ring(k.cyl(.010, .045, 0, 6, "brass").at(.082, 0, .122), 6) + k.disc(.055, "black_glass", 14, .001).face("top").at(0, 0, .16)
    g += out.rot(y=52).at(.12, .0, .14)
    # mouth ring
    g += k.lathe([(.155, 0), (.165, .02), (.165, .045), (.135, .060), (.118, .045), (.110, -.02)], 24, ["dark_steel", "dark_steel", "dark_steel", "oxblood", "oxblood"], edge=(1, 2), sharp=50).stand("front").at(0, -.10, -.02)
    g += k.disc(.118, "black_glass", 20, .002).at(0, -.098, -.02)
    tooth = k.cyl(.017, .058, .002, 6, "bone", .002).rot(y=-90).at(.120, -.142, 0)
    g += k.ring(tooth, 9, "y", 8).at(0, 0, -.02)
    g += k.lumpy(k.sphere(.085, 10, 6, "frost", .4), .02, 12, 6).at(-.05, .0, .235)
    h.add(HEAD(g))
    f = m.part("fan_impeller", HEAD((0, -.112, -.02)), "head", rot=(8, -6, 18))
    f.add_local(k.ring(k.box(.085, .010, .034, .003, 1, "led_amber").rot(x=30).at(.052, 0, 0), 6, "y") + k.cyl(.024, .03, .005, 10, "brass").stand("front"))
    for name, s, r in (("eye_L", 1, .066), ("eye_R", -1, .050)):
        at, d = (s * .150, -.095, .175), Vector((s * .30, -1, .22))
        stem = k.cyl(r * .8, .10, .008, 12, "dark_steel").aim(-d).at(*at)
        lid = k.slab([(-r * 1.5, r * .15), (r * 1.5, r * .75), (r * 1.4, r * 1.5), (-r * 1.4, r * 1.1)], .030, .008, mat="dark_steel").rz(s * 16)
        lid = (lid if s > 0 else k.slab([(-r * 1.5, r * .75), (r * 1.5, r * .15), (r * 1.4, r * 1.1), (-r * 1.4, r * 1.5)], .030, .008, mat="dark_steel").rz(-16)).at(at[0] + s * .012, at[1] - .035, at[2] + .008)
        m.part(name, HEAD(at), "head").add(HEAD(sight_glass(r).aim(d).at(*at) + stem + lid))


def _lash(m):
    """The slapping one."""
    a = m.part("arm_L", LASH[0][:3], "body")
    g = hose(LASH, "teal", 10, 5) + suckers(LASH, (4, 7, 10, 13), (-.5, -.6, .7), 1.25, 5)
    pts, rad = path_of(LASH, 5)
    d = pts[-1] - pts[-2]
    g += (k.lathe([(.024, 0), (.050, .01), (.050, .05), (.030, .06), (.044, .10), (.040, .14), (.018, .15)], 12, "brass", edge=(1, 2)) + k.disc(.016, "black_glass", 8, .151).face("top")).aim(d).at(*pts[-1])
    g += k.ringcyl(.075, .05, .05, .010, 14, "brass").aim(pts[1] - pts[0]).at(*pts[0]) + wheel(.075, "orange").rot(x=-30, z=30).at(.33, -.045, .425) + k.cyl(.012, .06, 0, 6, "steel").aim((.3, -.6, .5)).at(.32, .01, .39)
    a.add(g)
