"""LASERJET REX: the office's top predator, mounted the way museums used to: upright, tail on the floor, tray 2 empty."""
import math

from mathutils import Vector

import kit as k

SHOT = dict(az=26, el=5, lens=60)
HEAD = k.Pose(x=5, y=-4, z=13, about=(0, -.30, 3.20))
TRAYS = ((1.02, .92, 14), (1.26, 1.08, 20), (1.38, 1.14, 27), (1.30, 1.04, 31), (1.06, .88, 34))  # width, depth, lean, bottom to top
TH = .262
EMPTY = 1                                        # index of tray 2


def _spine():
    """Centre and lean of every tray."""
    y, z, out = .44, 1.86, []
    for w, d, lean in TRAYS:
        r = math.radians(lean)
        out.append(((0, y, z), lean, w, d))
        y, z = y - math.sin(r) * TH, z + math.cos(r) * TH
    return out, (y, z)


def build():
    m = k.Model("laserjet_rex", "boss")
    m.part("body", (0, .40, 1.75)).add(_pelvis(), _ribs(), _dorsal())
    _head(m)
    _jaw(m)
    _arms(m)
    _legs(m)
    _tail(m)
    m.marker("fx_cast", HEAD((0, -1.75, 3.10)))
    m.marker("fx_hit", (0, -.7, 2.6))
    return m


# ---------------------------------------------------------------- trunk
def _pelvis():
    g = k.box(1.10, 1.00, .52, .09, 3, "putty", taper=(.92, .88)).at(0, .46, 1.56) + k.box(.80, .80, .14, .03, 2, "graphite").at(0, .44, 1.28)
    g += k.vents(.52, .22, 5, "putty").at(0, -.035, 1.55) + k.label(.30, .18, "FRAGILE", bar="orange", lines=1, seed=6).ry(-4).at(.30, -.040, 1.40)
    return g


def _cassette(w, d, n):
    """Paper drawer, shut. Front at y=-d/2."""
    y = -d / 2
    g = k.box(w, d, TH - .022, .03, 2, "putty") + k.quad(w * .96, .012, "graphite", 0, -TH / 2 + .012, .001).at(0, y, 0)
    g += k.slab(k.rect2(w * .44, TH * .40, .03, 2), .012, .004, mat="graphite", back=False).at(0, y, .015) + k.slab(k.rect2(w * .40, TH * .13, .012, 1), .030, .008, mat="putty_dark", back=False).at(0, y, .048)
    g += k.print_text(str(n), .14, "graphite").at(-w * .36, y, 0) + k.quad(.030, .13, "black_glass", w * .36).at(0, y, 0) + k.quad(.030, .13 * (.25 + .17 * (n % 4)), "orange", w * .36, -.065 + .065 * (.25 + .17 * (n % 4)), .002).at(0, y, 0)
    for s in ("left", "right"):
        x = w / 2 if s == "left" else -w / 2
        g += k.Geo.join(k.quad(d * .72, .014, "graphite", 0, dz).face(s).at(x, 0, 0) for dz in (-.045, .045))
    return g


def _drawer(w, d):
    """Tray 2, open, for everybody to see."""
    t, h, y = .035, TH - .03, -d / 2
    g = k.box(w * .92, d, t, .008, 1, "graphite").at(0, 0, -h / 2 + t / 2) + k.box(w, .05, h, .018, 2, "putty").at(0, y, 0)
    g += k.box(t, d, h * .80, .008, 1, "putty_dark").at(w * .46 - t / 2, 0, -h * .08).both() + k.box(w * .92, t, h * .7, .008, 1, "putty_dark").at(0, d / 2, -h * .1)
    g += k.box(w * .60, d * .62, .016, .004, 1, "steel").rx(-5).at(0, .03, -h / 2 + .075) + k.spring(.028, .07, 4, .006).at(.18, 0, -h / 2 + t) + k.spring(.028, .07, 4, .006).at(-.18, 0, -h / 2 + t)
    front = k.print_text("2", .17, "graphite").at(-w * .38, 0, 0) + k.slab(k.rect2(w * .50, .125, .02, 2), .014, .004, mat="black_glass", back=False) + k.print_text("EMPTY", .100, "led_red", "mono", lift=.0155) + k.led(.026, "led_red").at(w * .39, 0, 0)
    return g + front.at(0, y - .025, 0) + k.tube([(.28, -.1, -h / 2 + t + .008), (.36, -.1, -h / 2 + t + .008), (.36, -.06, -h / 2 + t + .008), (.27, -.06, -h / 2 + t + .008), (.27, -.12, -h / 2 + t + .008), (.38, -.12, -h / 2 + t + .008)], .006, 4, "steel", 0)


def _ribs():
    trays, (ny, nz) = _spine()
    g = k.Geo()
    for i, (c, lean, w, d) in enumerate(trays):
        if i == EMPTY:
            hollow = k.box(w, d, .022, .006, 1, "graphite").at(0, 0, -TH / 2 + .010) + k.box(.05, d, TH, .01, 1, "graphite").at(w / 2 - .025, 0, 0).both() + k.box(w * .9, .04, TH, .006, 1, "black_glass").at(0, d * .30, 0)
            g += (hollow + _drawer(w - .13, d * .80).at(0, -d * .50, .004)).rx(lean).at(*c)
        else:
            g += _cassette(w, d, i + 1).rx(lean).at(*c)
    spine = [(0, .92, 1.66), (0, .86, 2.02), (0, .72, 2.40), (0, .50, 2.76), (0, .24, 3.06)]
    g += k.sweep(k.rect2(.56, .26, .06, 2), spine, "putty_dark", up=(0, 1, 0), sharp=40)
    neck = [(0, .06, 2.92), (0, -.10, 3.08), (0, -.30, 3.22)]
    return g + k.gooseneck(neck, .27, "graphite", sub=4) + k.bundle((.34, .55, 2.66), (.30, -.05, 3.20), ("oxblood", "teal", "yellowed", "graphite"), .020, .10, .16, seed=2) + k.bundle((-.34, .55, 2.66), (-.30, -.05, 3.20), ("graphite", "yellowed", "oxblood"), .020, .09, .16, seed=5)


def _dorsal():
    """Jammed sheets, standing up the length of the back. Do not pull."""
    g = k.Geo()
    for i, (y, z, a, l, w) in enumerate(((.98, 1.62, 6, .46, .40), (.94, 1.98, 18, .66, .52), (.82, 2.32, 30, .82, .60), (.62, 2.66, 42, .84, .60), (.36, 2.98, 55, .66, .50))):
        r = math.radians(a)
        out, up = (math.cos(r), math.sin(r)), (-math.sin(r), math.cos(r))
        pts = [(0, y - out[0] * .10, z - out[1] * .10), (.02, y + out[0] * l * .4, z + out[1] * l * .4), (-.02, y + out[0] * l * .8 + up[0] * .07, z + out[1] * l * .8 + up[1] * .07), (.03, y + out[0] * l + up[0] * .22, z + out[1] * l + up[1] * .22)]
        g += k.paper_strip(pts, w, rows=3, holes=False, up=(0, up[0], up[1]), sub=3, seed=60 + i, t=.008).ry((-9, 8, -6, 10, -8)[i])
    return g


# ---------------------------------------------------------------- head
def _head(m):
    h = m.part("head", (0, -.30, 3.20), "body", pose=HEAD)
    h.add(_skull(), _panel(), _outfeed(), _upper_teeth(), _stains())
    glow = k.cyl(.105, 1.02, .02, 16, "led_red").stand("left").at(-.51, -.62, 3.17) + k.cyl(.085, 1.02, .02, 16, "led_amber").stand("left").at(-.51, -.44, 3.09)
    h.add(glow)
    for name, s in (("eye_L", 1), ("eye_R", -1)):
        at = (s * .545, -1.335, 3.70)
        e = m.part(name, at, "head", pose=HEAD)
        ball = k.sphere(.150, 20, 12, "led_amber") + k.slab(k.round2([(0, -.105), (.032, 0), (0, .105), (-.032, 0)], .008, 1), .012, .003, mat="black_glass", back=False).at(0, -.146, 0)
        slit = k.slab(k.round2([(0, -.105), (.032, 0), (0, .105), (-.032, 0)], .008, 1), .012, .003, mat="black_glass", back=False).at(0, -.146, 0)
        e.add((ball + slit.rz(s * 52)).rz(s * 6).at(*at))


def _skull():
    """An honest office printer, 24 pages a minute, seen from the wrong end."""
    g = k.hull([(-.68, -1.52, 3.30), (.68, -1.52, 3.30), (-.68, -.04, 3.30), (.68, -.04, 3.30), (-.68, -1.56, 3.52), (.68, -1.56, 3.52), (-.66, -1.20, 3.90), (.66, -1.20, 3.90), (-.66, .02, 3.96), (.66, .02, 3.96), (-.68, .04, 3.50), (.68, .04, 3.50)], .05, 3, "putty")
    g += k.box(1.28, 1.44, .07, .015, 1, "graphite").at(0, -.76, 3.275) + k.box(1.12, .90, .20, .02, 1, "black_glass").at(0, -.55, 3.20)
    g += k.box(1.40, .05, .025, .006, 1, "graphite").at(0, -1.545, 3.52)
    side = k.vents(.44, .24, 6, "putty").at(.36, 0, .02) + k.slab(k.rect2(.50, .30, .03, 3), .014, .005, mat="putty_dark", back=False).at(-.30, 0, .02) + k.slab(k.rect2(.16, .04, .015, 2), .026, .006, mat="graphite", back=False).at(-.30, 0, .10)
    side += k.label(.22, .15, "HOT", bar="orange", lines=1, seed=8).ry(6).at(-.30, -.014, -.04)
    for s in (-1, 1):
        g += side.face("left" if s > 0 else "right").at(s * .682, -.62, 3.60)
        # brow plate and jaw hinge
        brow = k.hull([(-.23, -.24, .02), (.25, -.24, .13), (-.23, .14, .06), (.25, .20, .20), (-.23, -.20, .10), (.25, -.20, .23), (-.21, .14, .13), (.23, .20, .27)], .018, 2, "graphite")
        g += (brow if s > 0 else brow.mirror()).at(s * .52, -1.33, 3.74)
        g += k.cyl(.17, .06, .015, 20, "dark_steel").stand("left" if s > 0 else "right").at(s * .67, -.16, 3.30) + k.bolt(.06, .035, "brass").face("left" if s > 0 else "right").at(s * .73, -.16, 3.30)
    # nostrils: the manual feed slot, one sheet at a time
    nostril = k.slab(k.round2([(.05, -.028), (.21, -.010), (.20, .036), (.05, .030)], .012, 2), .016, .004, mat="black_glass", back=False)
    return g + nostril.both().at(0, -1.545, 3.435)


def _panel():
    """The forehead says what it is thinking."""
    lcd = k.slab(k.rect2(.66, .25, .03, 3), .022, .007, mat="graphite", back=False) + k.quad(.60, .19, "black_glass", 0, 0, .0225)
    lcd += k.print_text("REPLACE", .082, "led_amber", "mono", lift=.0245).at(0, 0, .044) + k.print_text("TONER", .082, "led_amber", "mono", lift=.0245).at(0, 0, -.048)
    keys = k.row(k.button(.085, .050, .016, "putty_dark", .012), 3, (.115, 0, 0)).at(-.06, 0, 0) + k.button(.085, .050, .016, "orange", .012).at(.19, 0, 0)
    return (lcd.at(0, 0, .02) + keys.at(0, 0, -.165).scale(.9)).rx(-43).at(0, -1.375, 3.735)


def _outfeed():
    """Output tray on top of the skull, still trying to deliver the last job."""
    g = k.box(.92, .72, .05, .012, 1, "graphite").rx(-9).at(0, -.50, 3.985) + k.box(.96, .10, .12, .03, 2, "putty_dark").at(0, -.06, 4.02)
    pts = [(0, -.08, 4.05), (.01, -.42, 4.02), (.02, -.78, 4.10), (.03, -.98, 4.27), (.03, -.98, 4.44)]
    return g + k.paper_strip(pts, .66, rows=3, holes=False, up=(0, 0, 1), sub=4, seed=71, t=.006) + k.label(.34, .11, "REX 4M", lines=0, bar=None, ink="oxblood").face("left").at(.684, -1.22, 3.42)


def _upper_teeth():
    row = k.teeth(1.20, 8, .24, .090, "bone", .28, 3).rx(180).at(0, -1.43, 3.27)
    side = k.teeth(1.00, 7, .17, .075, "bone", .30, 5).rx(180)
    return row + side.rz(90).at(.585, -.86, 3.27) + side.rz(-90).at(-.585, -.86, 3.27)


def _stains():
    """It is a messy eater of its own ink."""
    blot = k.lumpy(k.cyl(.12, .012, .004, 18, "toner"), .035, 9, 4)
    g = blot.scale(1.5, .55, 1).stand("front").at(.40, -1.545, 3.325) + blot.scale(.62, .5, 1).rz(20).stand("front").at(-.52, -1.548, 3.35) + blot.scale(1.3, .55, 1).stand("left").at(.676, -1.10, 3.35)
    return g


def _jaw(m):
    """The manual feed tray, with teeth."""
    piv = (0, -.16, 3.24)
    j = m.part("jaw", HEAD(piv), "head")
    w, d = 1.16, 1.26
    g = k.box(w, d, .09, .025, 2, "putty_dark").at(0, -d / 2 - .02, -.16) + k.box(.07, d, .17, .02, 2, "putty").at(w / 2 - .02, -d / 2 - .02, -.12).both() + k.box(w + .02, .09, .19, .03, 2, "putty").at(0, -d - .02, -.13)
    g += k.hull([(-.40, -d - .05, -.20), (.40, -d - .05, -.20), (-.46, -.45, -.20), (.46, -.45, -.20), (-.26, -d + .04, -.33), (.26, -d + .04, -.33), (-.36, -.50, -.29), (.36, -.50, -.29)], .03, 2, "graphite")
    g += k.teeth(1.10, 7, .20, .085, "bone", .30, 8).at(0, -d - .02, -.04) + k.teeth(.90, 6, .14, .070, "bone", .30, 9).rz(90).at(w / 2 - .02, -d / 2 - .06, -.04) + k.teeth(.90, 6, .14, .070, "bone", .30, 2).rz(-90).at(-w / 2 + .02, -d / 2 - .06, -.04)
    # a sheet for a tongue, and what is left of the ream
    g += k.box(.84, .86, .05, .006, 1, "paper").at(0, -.62, -.09)
    g += k.paper_strip([(0, -.36, -.055), (0, -.72, -.035), (.02, -1.12, .000), (.03, -1.33, .015), (.05, -1.45, -.08), (.06, -1.48, -.24), (.07, -1.55, -.36)], .52, rows=2, holes=False, up=(0, 0, 1), sub=3, seed=12, t=.006)
    drop = k.lathe([(0, -.22), (.030, -.205), (.042, -.15), (.018, -.06), (.040, 0)], 10, "toner", sharp=80)
    g += drop.at(-.36, -d - .070, -.18) + drop.scale(.7).at(-.26, -d - .068, -.18) + drop.scale(.8).at(.44, -d - .060, -.19)
    g += k.lumpy(k.cyl(.13, .014, .004, 18, "toner"), .035, 9, 7).scale(1.7, .8, 1).stand("front").at(-.32, -d - .064, -.14)
    j.add(g.rx(25).at(*piv).rot(5, -4, 13, about=(0, -.30, 3.20)))


# ---------------------------------------------------------------- limbs
def _arms(m):
    """Pick-up rollers. They reach the paper and nothing else."""
    for name, s in (("arm_L", 1), ("arm_R", -1)):
        sh, el, wr = (s * .60, -.20, 2.74), (s * .80, -.44, 2.52), (s * .70, -.80, 2.66)
        g = k.joint(.105, .16, "graphite", "brass").at(*sh) + k.segment(sh, el, .070, .060, "putty", "box") + k.joint(.070, .15, "graphite", "brass").at(*el) + k.segment(el, wr, .055, .045, "putty", "box")
        roller = k.cyl(.075, .075, .012, 16, "rubber").stand("left") + k.cyl(.078, .012, .003, 16, "orange").stand("left").at(.074, 0, 0)
        g += k.cyl(.024, .34, .004, 10, "steel").stand("left").at(wr[0] - .17, wr[1] - .03, wr[2]) + roller.at(wr[0] + .055, wr[1] - .03, wr[2]) + roller.at(wr[0] - .145, wr[1] - .03, wr[2])
        m.part(name, sh, "body").add(g)


def _legs(m):
    for name, s, dy in (("leg_L", 1, -.18), ("leg_R", -1, .16)):
        hip = (s * .62, .42, 1.62)
        x = s * .76
        knee, ank, ball = (x, -.18 + dy, 1.08), (x + s * .01, .34 + dy, .52), (x, .06 + dy, .13)
        thigh = k.hull([(x + a * .19 + s * .00, .42 + b * .34, 1.74 + c * .20) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)] + [(x + a * .15, knee[1] + b * .17, knee[2] + c * .13) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], .06, 3, "putty")
        g = thigh + k.joint(.155, .36, "graphite", "brass").at(*knee) + k.segment(knee, ank, .125, .095, "graphite", "box") + k.joint(.110, .27, "graphite", "brass").at(*ank) + k.segment(ank, ball, .095, .080, "putty", "box")
        g += k.segment((x, knee[1] + .20, knee[2] - .02), (x, ank[1] + .02, ank[2] + .20), .045, .040, "steel", "piston") + k.label(.26, .17, "THIS SIDE UP", bar="teal", lines=1, seed=9 + s).ry(8).face("left" if s > 0 else "right").at(x + s * .206, .28, 1.62)
        g += k.box(.34, .34, .13, .04, 2, "graphite").at(x, .02 + dy, .115)
        for t, a in ((-.13, 16 * 1), (0, 0), (.13, -16)):
            toe = k.box(.125, .40, .125, .035, 2, "putty").at(0, -.26, .085) + k.cyl(.062, .13, .012, 12, "rubber").stand("left").at(-.065, -.36, .062) + k.claw(.21, .052, 62, "dark_steel", 7).rx(82).at(0, -.43, .105)
            g += toe.rz(-a).at(x + t, dy - .02, 0)
        g += k.claw(.20, .045, 50, "dark_steel", 7).rx(-78).at(x, .16 + dy, .10)
        m.part(name, hip).add(g)
        at = (x + s * .205, .46, 1.80)
        gear = k.gear(.27, 20, .055, "brass", 5) + k.cyl(.075, .085, .015, 16, "dark_steel").stand("front")
        m.part("reel_gear" + name[-2:], at, "body", rot=(0, 0, 90 * s)).add_local(gear)
        small = k.gear(.125, 10, .050, "bone", 3) + k.cyl(.040, .070, .010, 12, "dark_steel").stand("front")
        m.parts["body"].add(small.rz(90 * s).at(at[0], at[1] + .06, at[2] + .385))


def _tail(m):
    """Power cord. It bites too, but only once."""
    pts = k.curve_pts([(0, .82, 1.62), (.02, 1.16, 1.30), (.05, 1.44, .78), (.16, 1.76, .30), (.46, 2.02, .125), (.92, 2.02, .15), (1.28, 1.76, .40), (1.40, 1.52, .86), (1.40, 1.40, 1.22)], 5)
    cut = 15
    n = len(pts)

    def radius(a, b):
        return lambda f: (lambda t: (.150 - .075 * t, .150 - .075 * t))(a + (b - a) * f)
    t1 = m.part("tail_1", tuple(pts[0]), "body")
    boot = k.Geo.join(k.torus(.205 - i * .012, .045, 18, 6, "rubber").aim(tuple(pts[i + 1] - pts[i]), 0).at(*pts[i]) for i in range(8))
    t1.add(k.tube([tuple(p) for p in pts[:cut + 1]], 1.0, 14, "graphite", 0, size=radius(0, cut / n)), boot, k.cyl(.27, .12, .03, 20, "dark_steel").aim((0, .75, -.6), 0).at(0, .84, 1.68))
    t2 = m.part("tail_2", tuple(pts[cut]), "tail_1")
    t2.add(k.tube([tuple(p) for p in pts[cut:]], 1.0, 14, "graphite", 0, size=radius(cut / n, 1)))
    end, d = pts[-1], pts[-1] - pts[-2]
    plug = k.cyl(.080, .20, .02, 14, "rubber", r2=.115) + k.box(.40, .25, .32, .06, 3, "graphite", taper=(1.10, 1.06)).at(0, 0, .33) + k.box(.36, .21, .03, .01, 1, "putty_dark").at(0, 0, .50)
    plug += k.box(.045, .10, .26, .010, 1, "brass").at(.105, 0, .62).both() + k.cyl(.034, .28, .014, 12, "brass").at(0, .045, .49)
    tag = k.label(.34, .24, "DO NOT UNPLUG", bar="oxblood", lines=1, seed=3)
    t2.add(plug.aim(tuple(d.normalized() + Vector((0, -.35, .15))), 30).at(*end), tag.rot(y=-8, z=52).at(1.52, 1.32, .92), k.tube([(1.41, 1.44, 1.06), (1.48, 1.38, 1.08), (1.52, 1.33, 1.03)], .008, 4, "paper", 3))
