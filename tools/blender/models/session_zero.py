"""SESSION 0: somebody has been logged in since New Year's Eve. The glass is not glass. You know the chair."""
import math
import random

import kit as k

from models import _common as c

SHOT = dict(az=30, el=5, lens=58)
P = k.Pose(z=30, about=(0, 0, 0))                        # the whole desk has turned round to look
FY, ZC = -.62, 2.26                                      # bezel front, centre of the opening
OW, OH = 2.64, 2.02


def build():
    m = k.Model("session_zero", "boss")
    m.part("body", (0, 0, .5), pose=P).add(_case(), _swivel(), _monitor(), _chin(), _leftovers(), _rear())
    _light(m)
    _figure(m)
    _arms(m)
    m.marker("fx_cast", P((0, -1.4, 2.3)))
    m.marker("fx_hit", P((0, -.7, 2.1)))
    return m


# ---------------------------------------------------------------- furniture
def _case():
    """Desktop machine, lying down, as they used to. Carries the keyboard and the monitor and says nothing."""
    g = k.box(3.00, 2.10, .46, .045, 3, "putty").at(0, -.27, .29) + k.box(3.03, .012, .010, 0, 1, "graphite").at(0, -1.322, .30)
    y = -1.32
    g += k.bay_blank(.62, .15, "putty", "floppy").at(.98, y, .375) + k.bay_blank(.62, .15, "putty", "optical").at(.98, y, .200)
    g += k.vents(.70, .26, 6, "putty").at(-.98, y, .285) + k.button(.16, .10, .03, "putty_dark", .02).at(.30, y, .29) + k.led(.022, "led_green").at(.47, y, .325) + k.led(.022, "led_amber").at(.47, y, .255)
    g += k.print_text("SESSION", .085, "graphite").at(-.28, y, .34) + k.print_text("STATUS: ACTIVE", .046, "graphite").at(-.28, y, .245)
    for x in (-1.25, 1.25):
        g += k.cyl(.09, .07, .02, 16, "rubber").at(x, -1.05, 0) + k.cyl(.09, .07, .02, 16, "rubber").at(x, .55, 0)
    for s, side in ((1, "left"), (-1, "right")):
        g += k.vents(.80, .24, 6, "putty").face(side).at(s * 1.50, .15, .29) + k.screws(1.7, .34, .022, "steel", "slot", skip=(2,) if s > 0 else ()).face(side).at(s * 1.50, -.25, .29)
    keys = k.keyboard_rows(("QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"), .125, .25, 3, ((2, 2),), "keycap")
    g += k.box(1.52, .50, .05, .02, 2, "putty_dark").rot(x=4).at(.52, -.985, .535) + keys.rot(x=4).at(.52, -.985, .555)
    # the one key it will not press
    g += k.box(.62, .42, .05, .02, 2, "graphite").at(-.78, -.985, .535) + k.hazard(.56, .05, depth=.004).face("top").at(-.78, -.83, .562)
    return g + k.keycap(None, .30, 1.55, "oxblood", h=.13).at(-.78, -1.02, .555) + k.print_text("LOG OUT", .080, "paper").face("top").at(-.78, -1.02, .690)


def _swivel():
    return k.lathe([(.86, .515), (.88, .54), (.80, .60), (.52, .66), (.50, .74), (.62, .80)], 36, "putty_dark", sharp=45, edge=(1, 2)).at(0, .05, 0)


def _monitor():
    w, h, zf = 3.20, 2.75, 2.135
    hole = k.rect2(OW, OH, .24, 6, 0, ZC - zf)
    g = k.slab(k.rect2(w, h, .17, 5), .92, .045, [hole], 2, "putty", False).at(0, FY + .92, zf)
    inside = lambda x, y, z: abs(x) < OW / 2 + .004 and abs(z - ZC) < OH / 2 + .004
    g = c.paint(g, "toner", inside)
    lip = k.slab(k.rect2(OW + .20, OH + .20, .32, 6), .045, .018, [k.rect2(OW - .02, OH - .02, .24, 6)], 2, "putty_dark", False)
    g += lip.at(0, FY + .012, ZC) + k.slab(k.rect2(w - .02, h - .02, .17, 5), .016, 0, [k.rect2(OW + .3, OH + .3, .3, 5)], 1, "graphite", False).at(0, FY + .44, zf)
    back = [(x * sx, y, zf + dz + z * sz) for y, sx, sz, dz in ((.28, 1.50, 1.28, 0), (.62, 1.44, 1.22, 0), (1.42, .86, .78, -.14), (1.56, .78, .70, -.15)) for x in (-1, 1) for z in (-1, 1)]
    g += k.hull(back, .07, 3, "putty")
    for i in range(9):                                   # louvres across the top
        g += k.box(.10, .50, .02, .008, 1, "graphite").at(-.80 + i * .20, .10, zf + h / 2 - .006)
    # what is left of the glass
    rng, shards = random.Random(7), ((-1.31, 3.26, 1, -1), (1.31, 3.26, -1, -1), (1.31, 1.26, -1, 1))
    for x, z, sx, sz in shards:
        for i in range(3):
            a, b = rng.uniform(.10, .34), rng.uniform(.10, .30)
            o = [(0, 0), (sx * a, 0), (sx * a * .35, sz * b)] if sx * sz > 0 else [(0, 0), (sx * a * .35, sz * b), (sx * a, 0)]
            g += k.slab(o, .012, .002, mat="clear_tint").at(x + sx * i * .20 * (i % 2), FY + .06 + i * .012, z + sz * .20 * (i // 2))
    return g


def _chin():
    y, z = FY, 1.02
    g = k.slab(k.rect2(.86, .24, .03, 3), .022, .007, mat="brass", back=False).at(-.70, y, z - .02) + k.print_text("SESSION 0", .125, "graphite").at(-.70, y - .022, z + .010) + k.print_text("31 DECEMBER 1999", .045, "graphite", "mono").at(-.70, y - .022, z - .085)
    g += k.screws(.78, .17, .014, "brass", "slot").at(-.70, y - .021, z - .02)
    for i in range(3):
        g += k.knob(.052, .050, "graphite", "paper").ry(-70 + i * 55).at(.30 + i * .17, y, z - .02)
    g += k.sevenseg("00", .17, "led_red").at(.98, y, z - .02) + k.led(.024, "led_green").at(1.32, y, z - .02) + k.grille(.075, 4, "putty").at(.0, y, z - .02)
    return g


def _leftovers():
    """The party was going to be small anyway."""
    zt = 3.51
    g = k.lumpy(k.slab(k.round2([(-1.1, -.30), (.7, -.34), (1.2, -.1), (1.15, .28), (.2, .33), (-1.2, .26)], .08, 2), .014, .004, mat="dust"), .010, 7, 4).face("top").at(0, .0, zt)
    note = lambda t, col, u: k.slab(k.rect2(.30, .28, .006, 1), .006, 0, mat=col) + k.print_text(t[0], .056, "graphite").at(0, -.0065, .055) + k.print_text(t[1], .056, "graphite").at(0, -.0065, -.025) + (k.quad(.20, .009, "oxblood", 0, -.085, .0072) if u else k.Geo())
    g += note(("BACK IN", "5 MIN"), "yellowed", True).rot(x=-4, y=6).at(1.455, FY - .004, 2.72) + note(("FEED", "THE CAT"), "yellowed", False).rot(x=-4, y=-8).at(1.450, FY - .004, 2.36) + note(("DO NOT", "LOG OUT"), "paper", True).rot(x=-3, y=5).at(-1.455, FY - .004, 1.62)
    # one paper streamer, thrown with moderate enthusiasm
    spiral = lambda r, l, mat: k.sweep(k.rect2(.050, .005), [(r * math.cos(t) , r * math.sin(t), -l * t / (math.tau * 5)) for t in (math.tau * i / 12 for i in range(61))], mat, up=(0, 0, 1), sharp=60)
    g += k.sweep(k.rect2(.060, .006), k.curve_pts([(.30, -.30, zt + .03), (.75, -.52, zt + .035), (1.18, -.60, zt + .02), (1.36, -.705, zt - .16), (1.38, -.71, zt - .30)], 5), "oxblood", up=(0, 0, 1), sharp=60) + spiral(.075, .74, "oxblood").at(1.38 - .075, -.73, zt - .30)
    g += k.sweep(k.rect2(.060, .006), k.curve_pts([(-.5, -.1, zt + .03), (-.95, -.42, zt + .04), (-1.20, -.66, zt + .0), (-1.24, -.715, zt - .18)], 5), "teal", up=(0, 0, 1), sharp=60) + spiral(.065, .48, "teal").at(-1.24 - .065, -.73, zt - .18)
    cup = k.lathe([(.075, 0), (.080, .012), (.108, .24), (.114, .245), (.104, .235), (.078, .03)], 18, "bone", sharp=45) + k.disc(.094, "yellowed", 18).face("top").at(0, 0, .13)
    g += cup.at(1.30, -1.10, .52) + k.Geo.join(k.disc(rng_r, mat, 6, .003).face("top").at(x, y, .52) for x, y, rng_r, mat in ((-1.30, -1.10, .022, "orange"), (-1.18, -.92, .018, "teal"), (-1.36, -.86, .020, "bone"), (-.30, -.84, .018, "orange"), (-.22, -1.18, .020, "yellowed"), (1.36, -.84, .018, "teal")))
    return g


def _rear():
    y = 1.56
    g = k.vents(.90, .50, 9, "putty").face("back").at(0, y + .06, 2.16) + k.label(.46, .30, "DO NOT OPEN", bar="oxblood", lines=3).face("back").at(.30, y + .072, 1.70)
    for i, x in enumerate((-.5, -.2, .35)):
        g += k.cable((x, y - .05, 1.52), (x * 1.6, .80, .36), .040, a_dir=(0, .35, -.2), b_dir=(0, .35, .1), mat=("graphite", "graphite", "oxblood")[i], seg=8, n=12)
    return g


def _light(m):
    """Forty lines a second, none of them addressed to anybody."""
    s = k.screen_glass(OW + .10, OH + .10, .0, "screen_white", 2, 0).at(0, .245, ZC)    # in front of the shell, or it lights nobody
    m.part("screen_back", (0, .245, ZC), "body", pose=P).add(s)
    m.face("screen_back", "text", "screen_white")
    d = k.screen_glass(.34, .24, .010, "screen_green", 4).face("back").at(-.42, 1.635, 1.72)
    m.parts["body"].add(k.slab(k.rect2(.42, .32, .03, 3), .02, .006, mat="graphite").face("back").at(-.42, 1.61, 1.72))
    m.part("screen_face", (-.42, 1.635, 1.72), "body", pose=P).add(d)


# ---------------------------------------------------------------- you
def _figure(m):
    """High-backed chair, headphones, a hat from a cracker. Your shape exactly."""
    t = m.part("float_chair", (0, .05, 1.2), "body", pose=P)
    back = k.round2([(-.56, 0), (.56, 0), (.64, .55), (.60, 1.12), (.40, 1.46), (-.40, 1.46), (-.60, 1.12), (-.64, .55)], .14, 4)
    chair = k.slab(back, .16, .05, mat="graphite").at(0, .16, 1.24) + k.slab(k.inset2(back, .10), .06, .025, mat="cloth_dark", back=False).at(0, .01, 1.24)
    chair += k.Geo.join(k.box(.012, .03, 1.05, .004, 1, "graphite").at(x, -.055, 1.92) for x in (-.24, 0, .24))
    torso = k.hull([(x * sx, y, z) for x in (-1, 1) for sx, y, z in ((.40, .02, 1.16), (.36, -.34, 1.16), (.54, -.02, 1.88), (.50, -.30, 1.84), (.30, -.05, 2.06), (.26, -.26, 2.04))], .10, 3, "toner")
    collar = k.lathe([(.17, 2.00), (.20, 2.06), (.17, 2.12), (.13, 2.20)], 18, "toner", sharp=60).at(0, -.17, 0)
    zipper = k.box(.016, .012, .56, .003, 1, "steel").rot(x=3).at(0, -.352, 1.60)
    t.add(chair, torso, collar, zipper, k.Geo.join(k.tube([(s * .10, -.33, 2.02), (s * .12, -.37, 1.88), (s * .11, -.365, 1.72)], .011, 6, "bone", 3) for s in (-1, 1)))
    at = (0, -.18, 2.14)
    h = m.part("head", at, "float_chair", pose=P)
    skull = k.hull([(x * sx, y, z) for x in (-1, 1) for sx, y, z in ((.13, -.34, 2.18), (.20, -.38, 2.40), (.21, -.34, 2.58), (.14, -.24, 2.72), (.23, -.12, 2.50), (.20, .02, 2.56), (.17, -.02, 2.30), (.12, -.10, 2.70))], .085, 3, "toner")
    band = k.torus(.295, .030, 28, 8, "graphite", 180).rx(90).at(0, -.16, 2.47)
    cups = (k.lathe([(.11, 0), (.125, .02), (.125, .06), (.09, .085)], 18, "graphite", sharp=45).stand("left").at(.235, -.16, 2.45) + k.disc(.05, "led_red", 14, .0005).face("left").at(.321, -.16, 2.45)).both()
    hat = k.lathe([(.165, 0), (.170, .012), (.012, .40), (0, .405)], 22, ["orange", "orange", "orange"], sharp=60) + k.lumpy(k.sphere(.045, 10, 7, "bone"), .02, 30, 2).at(0, 0, .41)
    dots = k.Geo.join(k.disc(.026, "paper", 8, .002).rot(x=-22).at(0, -.115 - (.2 - z) * .40, z).rz(a) for a, z in ((0, .10), (50, .20), (-52, .19), (100, .09), (-100, .10), (8, .27)))
    h.add(skull, band, cups, (hat + dots).rot(x=6, y=-13).at(-.045, -.17, 2.735))
    # novelty spectacles: 2 0 0 0. The middle noughts are lit from somewhere else.
    gy, gz = -.455, 2.470
    frame = k.text("2", .30, .035, "orange").at(-.375, gy, gz) + k.text("0", .30, .035, "orange").at(.375, gy, gz) + k.box(.055, .03, .025, .006, 1, "orange").at(0, gy - .015, gz + .02)
    h.add(frame, (k.box(.025, .30, .022, .005, 1, "orange").at(.30, gy + .16, gz + .02)).both())
    for name, s in (("eye_L", 1), ("eye_R", -1)):
        o = lambda a, b: [(x * a, z * b) for x, z in k.circle2(1, 22)]
        e = k.slab(o(.128, .172), .045, .010, [o(.080, .120)], 1, "orange", False) + k.slab(o(.086, .126), .016, .003, mat="led_white", back=False) + k.slab(o(.030, .044), .022, .003, mat="black_glass", back=False).at(.012, 0, -.02)
        m.part(name, (s * .138, gy, gz), "head", pose=P).add(e.at(s * .138, gy, gz))


def _hand_out(points, s, pose, aim, roll=0, size=.34):
    g = k.joint(.13, .20, "toner", "graphite").at(*points[0]) + k.segment(points[0], points[1], .125, .110, "toner") + k.sphere(.118, 16, 10, "toner").at(*points[1]) + k.segment(points[1], points[2], .110, .092, "toner")
    d = [b - a for a, b in zip(points[1], points[2])]
    cuff = k.lathe([(.098, 0), (.116, .012), (.116, .08), (.10, .092)], 16, "graphite", sharp=50).aim(tuple(d)).at(*[a + v * .84 for a, v in zip(points[1], d)])
    h = k.hand(size, pose, "graphite", "toner", 4)
    return g + cuff + (h.mirror() if s > 0 else h).rz(roll).aim(aim).at(*points[2])


def _arms(m):
    """One hand has found the edge. The other has been over that key for some time."""
    sh, el, wr = (.52, -.16, 1.80), (.98, -.46, 1.52), (1.10, -.84, 1.50)
    a = m.part("arm_L", sh, "float_chair", pose=P)
    a.add(_hand_out([sh, el, wr], 1, "grip", (.35, -.25, -1), 165))
    sh, el, wr = (-.52, -.16, 1.80), (-.88, -.72, 1.48), (-.78, -1.10, 1.04)
    b = m.part("arm_R", sh, "float_chair", pose=P)
    b.add(_hand_out([sh, el, wr], -1, "point", (.02, -.10, -1), 180))
