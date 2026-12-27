"""LEVIATHAN LOOP: eleven kilometres of cooling pipe with a pump house for a head. Its tail ends in the fitting its mouth takes."""
import math

from mathutils import Vector

import kit as k
from models.fan_wraith import icicle

SHOT = dict(az=22, el=6, lens=60)
#          x      y     z    radius  cell style after this point
RUN = ((-1.02, -.62, 2.66, .105, "bone"), (-1.52, -.46, 2.16, .150, "teal"), (-1.74, -.38, 1.42, .205, "bone"), (-1.42, -.56, .80, .265, "bellows"),
       (-.52, -.86, .46, .330, "bone"), (.62, -.84, .515, .385, "bone"), (1.52, -.20, .55, .415, "bellows"), (1.42, .92, .56, .420, "bone"),
       (.32, 1.42, .62, .420, "rust"), (-.72, 1.02, 1.06, .410, "bone"), (-.74, .46, 1.86, .390, "bellows"), (.00, .30, 2.50, .370, "bone"),
       (.66, .42, 3.14, .355, "glass"), (.52, .14, 3.80, .340, "bone"), (.22, -.44, 3.92, .330, None))
SUB = 7
HEAD = k.Pose(x=9, y=-5, z=16, move=(.20, -.60, 3.93))


# ---------------------------------------------------------------- pipe kit (the tentacle pump borrows it)
def flange(r, bolts=10, mat="dark_steel"):
    """Two bolted plates square to +Z, centred on the origin."""
    g = k.cyl(r * 1.30, .055, .010, 24, mat).at(0, 0, .006) + k.cyl(r * 1.30, .055, .010, 24, mat).at(0, 0, -.061)
    return g + k.ring(k.cyl(r * .085, .17, 0, 6, "brass").at(r * 1.14, 0, -.085), bolts)


def path_of(run, sub=SUB):
    """Dense centre line and radius for every sub-step."""
    pts = k.curve_pts([p[:3] for p in run], sub)
    rad = []
    for i in range(len(pts)):
        f = i / sub
        a = min(int(f), len(run) - 2)
        u = f - a
        rad.append(run[a][3] * (1 - u) + run[a + 1][3] * u)
    return pts, rad


def cells(run, i0, i1, sub=SUB, seg=20):
    """Pipe between control points i0 and i1, one style per cell."""
    pts, rad = path_of(run, sub)
    g = k.Geo()
    for i in range(i0, i1):
        p, r, style = pts[i * sub:(i + 1) * sub + 1], rad[i * sub:(i + 1) * sub + 1], run[i][4]

        def at(t, r=r):
            f = t * (len(r) - 1)
            j = min(int(f), len(r) - 2)
            return r[j] + (r[j + 1] - r[j]) * (f - j)
        if style == "bellows":
            dense = k.curve_pts(p, 3)
            n = len(dense) - 1
            g += k.sweep(k.circle2(1, 18), dense, "rubber", size=lambda t, n=n, at=at: at(t) * (1.06 if round(t * n) % 2 else .86), sharp=30)
        elif style == "glass":
            g += k.sweep(k.circle2(1, seg), p, "clear_tint", size=at) + k.sweep(k.circle2(.93, 16), p, "led_amber", size=at)
            for j in range(1, sub):  # protective cage
                d = p[j + 1] - p[j - 1]
                g += k.ringcyl(r[j] * 1.05, r[j] * .99, .030, .004, 22, "steel").at(0, 0, -.015).aim(d).at(*p[j])
        else:
            g += k.sweep(k.circle2(1, seg), p, style, size=at)
            if style == "bone":
                for j in (2, 3):
                    d = p[j + 1] - p[j - 1]
                    g += k.ringcyl(r[j] * 1.012, r[j] * .97, .06 if j == 2 else .025, .003, 24, "teal").aim(d).at(*p[j])
    return g


def flanges(run, idx, sub=SUB):
    pts, rad = path_of(run, sub)
    g = k.Geo()
    for i in idx:
        q = i * sub
        d = pts[min(q + 1, len(pts) - 1)] - pts[max(q - 1, 0)]
        g += flange(rad[q]).aim(d).at(*pts[q])
    return g


def wheel(r=.17, mat="orange"):
    """Valve handwheel facing -Y with its stem behind it."""
    g = k.torus(r, r * .15, 20, 6, mat) + k.ring(k.box(r, r * .20, r * .12, 0, 1, mat).at(r / 2, 0, 0), 5) + k.cyl(r * .24, r * .30, .006, 10, "brass").at(0, 0, -r * .15)
    return g.stand("front")


def sight_glass(r=.13, mat="led_amber"):
    """Bolted inspection window standing on z=0. Looks back."""
    g = k.lathe([(r * 1.42, 0), (r * 1.42, r * .34), (r * 1.30, r * .46), (r * 1.02, r * .46), (r * .98, r * .30)], 22, "brass", edge=(1, 2)) + k.dome(r, r * .42, 20, 4, mat, base=False).at(0, 0, r * .28)
    g += k.ring(k.cyl(r * .11, r * .14, 0, 6, "steel").at(r * 1.20, 0, r * .42), 8)
    slit = k.slab([(-r * .10, -r * .72), (r * .10, -r * .72), (r * .16, 0), (r * .10, r * .72), (-r * .10, r * .72), (-r * .16, 0)], r * .10, r * .03, mat="black_glass", back=False)
    return g + slit.face("top").at(0, 0, r * .66)


def half2(w, h, n=14, p=.72):
    """Flat-bottomed arch outline for skull and jaw lofts."""
    return [(w / 2 * math.copysign(abs(math.cos(a)) ** p, math.cos(a)), h * math.sin(a) ** p) for a in (math.pi * i / n for i in range(n + 1))]


# ---------------------------------------------------------------- the serpent
def build():
    m = k.Model("leviathan_loop", "boss")
    m.part("body", (0, .6, .5)).add(cells(RUN, 3, 10), flanges(RUN, (4, 5, 6, 7, 8, 9)), _fittings(), _frost(), _puddle())
    _tail(m)
    _head(m)
    _valves(m)
    m.marker("fx_cast", HEAD((0, -1.5, -.1)))
    m.marker("fx_hit", (0, -.6, 2.3))
    return m


def _surface(i, frac, side, out=1.0):
    """Point and normal on the pipe: i + frac along RUN, side = (x, y, z) guide for the normal."""
    pts, rad = path_of(RUN)
    q = min(int(round((i + frac) * SUB)), len(pts) - 1)
    d = (pts[min(q + 1, len(pts) - 1)] - pts[max(q - 1, 0)]).normalized()
    n = Vector(side)
    n = (n - d * n.dot(d)).normalized()
    return pts[q] + n * rad[q] * out, n


def _fittings():
    """Gauges, patches, a leak somebody has been meaning to get to."""
    g = k.Geo()
    for i, f, side, r, v in ((5, .42, (.35, -1, .35), .19, .88), (6, .55, (1, -.35, .35), .16, .62)):
        p, n = _surface(i, f, side)
        yaw = math.degrees(math.atan2(n.x, -n.y))
        g += k.cyl(.07, .12, .01, 12, "brass").aim(n).at(*(p - n * .03)) + k.gauge(r, title="BAR", rim="brass", needle=v).rot(x=-math.degrees(math.asin(n.z)), z=yaw).at(*(p + n * .08))
    p, n = _surface(4, .55, (0, -1, .25))
    yaw = math.degrees(math.atan2(n.x, -n.y))
    g += k.label(.44, .24, "FLOW", bar="teal", lines=1, seed=3).rot(x=-14, z=yaw).at(*(p + n * .012))
    p, n = _surface(8, .5, (0, 1, .2))
    g += k.box(.30, .26, .10, .03, 2, "dark_steel").aim(n).at(*p)
    # repair clamp and the drip under it
    pts, rad = path_of(RUN)
    q = 6 * SUB + 1
    d = pts[q + 1] - pts[q - 1]
    g += (k.ringcyl(rad[q] * 1.10, rad[q] * .95, .20, .012, 24, "steel").at(0, 0, -.10) + k.box(.16, .12, .22, .02, 2, "orange").at(0, -rad[q] * 1.10, 0)).aim(d).at(*pts[q])
    for i, f, l in ((5, .2, .55), (6, .9, .5), (8, .7, .6)):  # unions off the main
        p, n = _surface(i, f, (.2, .3, 1))
        g += k.cyl(.085, .16, .012, 14, "copper").aim(n).at(*(p - n * .03)) + k.cyl(.115, .04, .01, 6, "brass").aim(n).at(*(p + n * .10))
    return g


def _frost():
    g = k.Geo()
    for i, f, r, s, sd in ((5, .7, .30, .42, 1), (7, .3, .34, .40, 2), (7, .75, .24, .5, 3), (4, .25, .22, .5, 4), (9, .55, .26, .5, 5)):
        p, n = _surface(i, f, (0, 0, 1), .93)
        g += k.lumpy(k.sphere(r, 16, 8, "frost", s), .06, 6, sd).at(*p)
    for i, f, l, r in ((9, .5, .46, .055), (9, .3, .30, .042), (9, .72, .34, .046), (9, .9, .24, .038)):
        p, n = _surface(i, f, (.2, -.2, -1), .95)
        g += icicle(r, l).at(*p)
    return g


def _puddle():
    o = [(.62 * math.cos(a) * (1 + .22 * math.sin(3 * a + 1)), .40 * math.sin(a) * (1 + .18 * math.sin(2 * a))) for a in (math.tau * i / 22 for i in range(22))]
    return k.slab(o, .010, .006, mat="ice", back=False, seg=1).face("top").rz(18).at(1.55, -1.02, 0)


def _tail(m):
    at = RUN[3][:3]
    t = m.part("tail_1", at, "body")
    t.add(cells(RUN, 0, 3), flanges(RUN, (1, 2, 3)))
    d = Vector(RUN[0][:3]) - Vector(RUN[1][:3])
    d = (d + Vector((.12, -.05, -.10))).normalized()
    # male half of a quick coupling
    c = k.lathe([(.13, -.02), (.175, 0), (.175, .07), (.14, .09), (.14, .15), (.165, .165), (.165, .21), (.125, .225), (.115, .36), (.128, .38), (.128, .42), (.095, .44), (.095, .50), (.06, .50)], 20, "brass", edge=(1, 5, 9), sharp=40)
    c += k.torus(.120, .014, 20, 6, "orange").at(0, 0, .30) + k.disc(.062, "black_glass", 14, .001).face("top").at(0, 0, .50)
    t.add(c.aim(d).at(*RUN[0][:3]))
    p, n = _surface(1, .5, (-1, -.4, 0))
    t.add(k.label(.30, .16, "RETURN", bar="orange", lines=1, seed=6).rot(y=20, z=-12).at(-1.66, -.66, 1.78))


def _valves(m):
    """Handwheel spines. Three of them are still connected to something."""
    for key, i, f, side, r, c in (("1", 9, 1.0, (-.5, 1, .2), .22, "orange"), ("2", 11, .55, (-.2, .9, .6), .21, "oxblood"), ("3", 13, .35, (.1, .5, 1), .19, "orange")):
        p, n = _surface(i, f, side)
        parent = "body" if i < 10 else "head"
        m.parts[parent].add(k.cyl(.075, .11, .012, 12, "brass").aim(n).at(*(p - n * .02)), k.cyl(.030, .22, .003, 8, "steel").aim(n).at(*p))
        yaw, pitch = math.degrees(math.atan2(n.x, -n.y)), -math.degrees(math.asin(max(-1, min(1, n.z))))
        m.part(f"reel_valve_{key}", tuple(p + n * .23), parent, rot=(pitch, 0, yaw)).add_local(wheel(r, c))
    for i, f, side, r, c in ((5, .02, (0, .3, 1), .20, "oxblood"), (7, .0, (.2, .3, 1), .22, "orange"), (8, .02, (0, .4, 1), .22, "oxblood")):
        p, n = _surface(i, f + .22, side)
        yaw, pitch = math.degrees(math.atan2(n.x, -n.y)), -math.degrees(math.asin(max(-1, min(1, n.z))))
        m.parts["body"].add(k.cyl(.075, .11, .012, 12, "brass").aim(n).at(*(p - n * .02)), k.cyl(.030, .22, .003, 8, "steel").aim(n).at(*p), wheel(r, c).rot(x=pitch, z=yaw).at(*(p + n * .23)))


# ---------------------------------------------------------------- head
def _skull(sections, mat):
    """Loft of arches along -Y. sections: (distance forward, width, height)."""
    return k.loft([(half2(w, h), (0, 0, s)) for s, w, h in sections], mat, sharp=48).rx(90)


def _head(m):
    """Pump house: split casing, bolted seam, two sight glasses that follow you."""
    h = m.part("head", RUN[10][:3], "body")
    h.add(cells(RUN, 10, 14), flanges(RUN, (10, 11, 12, 13)))
    h.add(HEAD(flange(.40, 12).stand("front").at(0, .02, 0)))
    up = ((0, .72, .36), (.24, .98, .47), (.58, 1.04, .47), (.90, .92, .40), (1.20, .72, .30), (1.40, .52, .17))
    g = _skull(up, "bone")
    for s, w, hh in ((.30, .995, .478), (.96, .905, .392)):  # casing seams
        g += _skull(((s, w * 1.05, hh * 1.06), (s + .055, w * 1.05, hh * 1.06)), "dark_steel")
    g += _skull(((.335, 1.012, .482), (.40, 1.022, .485)), "teal")
    lip = [(-.37, 0, 0), (-.50, -.24, 0), (-.525, -.58, 0), (-.47, -.90, 0), (-.37, -1.20, 0), (-.24, -1.415, 0), (0, -1.45, 0)]
    lip += [(-x, y, z) for x, y, z in reversed(lip[:-1])]
    g += k.tube(lip, .040, 7, "dark_steel", 2) + k.slab([(x * .94, -y * .97) for x, y, _ in lip], .02, 0, mat="oxblood").face("bottom").at(0, 0, .012)
    for x, y, l in ((.47, -.42, .15), (.50, -.60, .22), (.475, -.78, .17), (.43, -.96, .24), (.36, -1.14, .17), (.27, -1.30, .26), (.11, -1.40, .18)):
        t = k.cyl(.052, l, .004, 7, "bone", .008).rx(180)
        g += t.rot(y=-6).at(x * .96, y, .0) + t.rot(y=6).at(-x * .96, y, .0)
    for s in (-1, 1):  # nostril pipes
        g += (k.ringcyl(.075, .052, .15, .010, 14, "copper") + k.disc(.054, "black_glass", 12, .001).face("top").at(0, 0, .06)).aim((s * .25, -1, .75)).at(s * .13, -1.22, .22)
    g += k.gauge(.15, title="PSI", rim="brass", needle=.95).rot(x=-52).at(0, -.86, .41)
    g += k.lumpy(k.sphere(.30, 16, 8, "frost", .34), .05, 7, 9).at(-.12, -.10, .44) + k.lumpy(k.sphere(.18, 14, 7, "frost", .4), .04, 8, 10).at(.30, -.66, .42)
    # throat
    g += k.disc(.33, "led_amber", 22, .0).at(0, -.10, -.05) + k.slab(k.circle2(.36, 22), .06, .01, [k.circle2(.27, 20)], 1, "graphite", False).at(0, -.09, -.05)
    h.add(HEAD(g))
    for name, s in (("eye_L", 1), ("eye_R", -1)):
        at, d = (s * .455, -.66, .255), Vector((s * .74, -.70, .20)).normalized()
        brow = k.slab([(-.23, -.02), (.23, .10), (.21, .19), (-.20, .09)], .09, .018, mat="dark_steel")
        yaw = math.degrees(math.atan2(d.x, -d.y))
        eye = sight_glass(.135).aim(d).at(*at)
        m.part(name, HEAD(at), "head").add(HEAD(eye))
        h.add(HEAD((brow if s > 0 else brow.mirror()).rot(x=-10, z=yaw).at(at[0] + d.x * .04, at[1] + d.y * .04, at[2] + .10)))
    m.parts["head"].add(HEAD(k.cyl(.10, .12, .015, 14, "brass").at(0, -.46, .45) + k.cyl(.034, .20, .004, 8, "steel").at(0, -.46, .50)))
    top = HEAD((0, -.46, .72))
    m.part("reel_valve_top", top, "head", rot=(-81, -5, 16)).add_local(wheel(.24, "orange"))
    _jaw(m)
    _whiskers(m)


def _jaw(m):
    hinge = (0, -.10, -.08)
    open_ = k.Pose(x=25, about=hinge)
    j = m.part("jaw", HEAD(hinge), "head")
    low = ((.06, .66, .17), (.30, .90, .23), (.62, .92, .22), (.94, .78, .19), (1.18, .60, .14), (1.32, .44, .08))
    g = _skull(low, "bone").scale(1, 1, -1).at(0, 0, -.10)
    g += _skull(((.34, .925, .240), (.395, .930, .240)), "dark_steel").scale(1, 1, -1).at(0, 0, -.095)
    lip = [(-.33, -.06, 0), (-.45, -.30, 0), (-.46, -.62, 0), (-.39, -.94, 0), (-.30, -1.18, 0), (-.20, -1.33, 0), (0, -1.36, 0)]
    lip += [(-x, y, z) for x, y, z in reversed(lip[:-1])]
    g += k.tube(lip, .036, 7, "dark_steel", 2).at(0, 0, -.10) + k.slab([(x * .93, y * .96) for x, y, _ in reversed(lip)], .02, 0, mat="oxblood").face("top").at(0, 0, -.115)
    for x, y, l in ((.43, -.50, .13), (.42, -.70, .20), (.38, -.88, .15), (.32, -1.06, .22), (.235, -1.22, .16), (.09, -1.30, .20)):
        t = k.cyl(.046, l, .004, 7, "bone", .008)
        g += t.rot(y=5).at(x * .95, y, -.09) + t.rot(y=-5).at(-x * .95, y, -.09)
    # tongue: a wash-down hose with a forked nozzle
    g += k.tube([(0, -.20, -.07), (.02, -.55, -.02), (-.02, -.95, .02), (.03, -1.30, .10), (.05, -1.52, .06)], .055, 9, "teal", 4)
    for s in (-1, 1):
        g += k.tube([(.05, -1.50, .06), (.05 + s * .06, -1.60, .05), (.05 + s * .10, -1.74, .09)], .030, 7, "brass", 3) + k.cyl(.040, .07, .008, 8, "brass", .022).aim((s * .25, -1, .3)).at(.05 + s * .10, -1.73, .088)
    for s in (-1, 1):
        g += k.joint(.10, .10, "dark_steel", "brass").at(s * .43, -.12, -.09)
    j.add(HEAD(open_(g)))


def _whiskers(m):
    for key, s in (("L", 1), ("R", -1)):
        root = (s * .36, -1.08, .16)
        pts = [root, (s * .66, -1.22, .22), (s * .92, -1.18, -.10), (s * 1.02, -1.02, -.50), (s * 1.16, -1.06, -.78)]
        g = k.tube(pts, .036, 8, "graphite", 5, size=lambda t: 1.15 - .45 * t) + k.lathe([(.022, 0), (.044, .02), (.044, .07), (.026, .09), (.030, .15)], 10, "brass", edge=(1,)).aim((s * .4, -.1, -1)).at(*pts[-1])
        m.part(f"cable_whisker_{key}", HEAD(root), "head").add(HEAD(g + k.cyl(.055, .06, .01, 10, "brass").aim((s, -.4, .2)).at(s * .33, -1.06, .15)))
