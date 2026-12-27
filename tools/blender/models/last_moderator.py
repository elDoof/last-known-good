"""THE LAST MODERATOR: eleven rules, one member. It has read the pinned post. You have not."""
import math
import random

import kit as k

from models import _common as c

SHOT = dict(az=26, el=6, lens=62)
P = k.Pose(x=5, z=10, about=(0, 0, .2))
HEAD = (0, -.20, 2.17)


def build():
    m = k.Model("last_moderator", "elite")
    m.part("body", (0, .05, .5), pose=P).add(_robe(), _dress(), _neck())
    _head(m)
    _gavel_arm(m)
    _scroll_arm(m)
    m.marker("fx_cast", P((0, -.9, 1.9)))
    m.marker("fx_hit", P((0, -.4, 1.5)))
    return m


# ---------------------------------------------------------------- robe
def _robe():
    """One size, issued to the first moderator, passed down eleven times."""
    rings = [(.055, .64, .60, .11, 0, .07), (.17, .59, .55, .11, 0, .07), (.50, .49, .44, .09, 0, .06), (.95, .40, .34, .065, 0, .05), (1.32, .355, .28, .040, 0, .04), (1.56, .39, .27, .022, 0, .04), (1.70, .43, .265, .012, 0, .035),
             (1.80, .40, .245, .006, 0, .03), (1.88, .27, .19, 0, 0, .01), (1.94, .15, .135, 0, 0, -.01)]
    g = c.cloth(rings, 11, 66, "cloth_dark", .03, .5, .30)
    band = lambda x, y, z: .17 < abs(math.atan2(x / .40, -(y - .05) / .33)) < .44 and z < 1.80
    return c.paint(c.paint(g, "lavender", band), "lavender", lambda x, y, z: z < .125)


def _dress():
    """Bands of office, a badge, and the membership figures."""
    tabs = k.Geo.join(k.slab([(-.030, -.27), (.050, -.27), (.030, 0), (-.030, 0)], .012, .004, mat="paper").ry(s * 9 - 2).at(s * .045, -.236, 1.80) for s in (-1, 1))
    shield = k.slab(k.round2([(0, -.115), (.085, -.045), (.095, .085), (0, .065), (-.095, .085), (-.085, -.045)], .014, 2), .028, .008, mat="brass") + k.print_text("MOD", .066, "graphite").at(0, -.028, .012)
    note = k.slab(k.rect2(.34, .30, .006, 1), .006, .001, mat="yellowed") + k.print_text("PINNED POST", .040, "graphite").at(0, -.006, .095) + k.Geo.join(k.quad(w, .010, "graphite", x, .045 - i * .036, .0072) for i, (w, x) in enumerate(((.26, 0), (.22, -.02), (.25, -.005), (.12, -.07))))
    pin = k.lathe([(.006, 0), (.030, .012), (.018, .022), (.018, .045), (.028, .055), (0, .062)], 12, "oxblood", sharp=50).stand("front").at(0, -.004, .135)
    g = tabs + shield.rot(x=-3, y=-5, z=26).at(.205, -.262, 1.55) + (note + pin).rot(x=-13, y=-5, z=-12).at(-.10, -.445, .72)
    return g + k.label(.24, .15, "MEMBERS: 1", bar="oxblood", lines=2, seed=8).rot(x=-12, y=5, z=30).at(.245, -.36, .98)


def _neck():
    col = k.lathe([(.17, 1.88), (.20, 1.93), (.195, 1.99), (.165, 1.98)], 26, "lavender", sharp=60).scale(1, .86, 1).at(0, -.01, 0)
    return col + k.gooseneck([(0, -.01, 1.90), (0, -.02, 2.0), (0, -.02, 2.10)], .085, "graphite", 5)


# ---------------------------------------------------------------- head
def _head(m):
    """A small stern terminal under a full-bottomed wig of telephone cord. The line has been dead for years."""
    x, y, z = HEAD
    h = m.part("head", (0, -.02, 2.02), "body", pose=P)
    crt = k.crt(.50, .44, .40, "graphite", "screen_amber", "dark_steel", .60, controls=False, vent=True, chin=.10, r=.035).rot(x=5).at(x, y, z)
    h.add(crt.without("screen"), k.led(.010, "led_red").at(.19, y - .006, z - .185))
    s = crt.only("screen")
    m.part("screen_face", tuple(sum(s.bounds()) / 2), "head", pose=P).add(s)
    m.face("screen_face", "angry")
    coil = lambda l, r=.058: k.spring(r, l, max(4, round(l / .044)), .0165, "bone", 8)
    for i in range(4):                                   # rows across the crown, like roof tiles
        h.add(coil(.56).stand("left").at(-.28, y + .035 + i * .105, z + .262 + (.022 if i in (1, 2) else 0)))
    for s, side in ((1, "L"), (-1, "R")):
        for j, (dy, l, sp) in enumerate(((.02, .66, 1.0), (.135, .56, 1.12), (.25, .46, 1.05))):
            lock = coil(l, .062 - j * .004).rot(x=180).rot(y=-s * (4 + j * 2), x=-3 + j * 3).at(s * (.318 * sp), y + dy, z + .24)
            h.add(lock, k.box(.045, .034, .060, .006, 1, "clear_tint" if j == 0 else "putty").at(s * (.318 * sp + .045), y + dy + (-.04 if j == 0 else .02), z + .22 - l))
    h.add(c.handset(.62, .066, "oxblood", "graphite", .055).at(0, y + .12, z + .315))


# ---------------------------------------------------------------- props
def _gavel():
    """Head at the origin lying along X, handle up +Z."""
    g = k.lathe([(.045, .10), (.036, .30), (.030, .75), (.036, 1.10), (.048, 1.22), (.040, 1.34), (0, 1.37)], 16, "sepia", sharp=60) + k.lathe([(.056, .16), (.060, .18), (.056, .22)], 16, "brass", sharp=60)
    prof = [(0, -.34), (.215, -.34), (.235, -.32), (.235, -.25), (.200, -.235), (.200, -.175), (.215, -.17), (.215, -.135), (.190, -.13), (.190, .13), (.215, .135), (.215, .17), (.200, .175), (.200, .235), (.235, .25), (.235, .32), (.215, .34), (0, .34)]
    mats = ["graphite", "sepia", "sepia", "sepia", "sepia", "brass", "brass", "brass", "sepia", "brass", "brass", "brass", "sepia", "sepia", "sepia", "sepia", "graphite"]
    head = k.lathe(prof, 28, mats, sharp=35).stand("left")
    ends = k.print_text("BAN", .155, "paper").face("left").at(.341, 0, 0) + k.print_text("BAN", .155, "paper").face("right").at(-.341, 0, 0)
    return g + head + ends + k.print_text("KICK", .075, "paper").at(0, -.191, 0)


def _gavel_arm(m):
    """Thirty-eight, if you insist on playing five."""
    sh, el, wr = (.40, .02, 1.66), (.74, .06, 1.24), (.72, -.44, 1.06)
    a = m.part("arm_L", sh, "body", pose=P)
    a.add(c.sleeve([sh, (.60, .06, 1.44), el, (.73, -.22, 1.14)], .150, .165, .34), k.tube([(.73, -.12, 1.17), wr], .040, 10, "graphite", 3))
    a.add(k.torus(.118, .018, 20, 6, "lavender").aim((-.02, -.9, -.32)).at(.73, -.215, 1.125))
    d = (-.05, .60, .80)                                 # from the head up the handle
    g = _gavel().rz(20).aim(d)
    n = math.sqrt(sum(v * v for v in d))
    grip = .855
    at = [w - v / n * grip for w, v in zip((.72, -.52, 1.07), d)]
    a.add(g.at(*at), k.hand(.17, "grip", "bone", "graphite").mirror().aim((0, -.55, .85)).at(.72, -.405, .97))


def _scroll_arm(m):
    """Rule eleven is the one everybody breaks."""
    sh, el, wr = (-.40, .02, 1.66), (-.74, -.10, 1.30), (-.56, -.62, 1.44)
    a = m.part("arm_R", sh, "body", pose=P)
    a.add(c.sleeve([sh, (-.62, .0, 1.46), el, (-.66, -.36, 1.36)], .150, .150, .34), k.tube([(-.68, -.28, 1.34), wr], .040, 10, "graphite", 3))
    a.add(k.torus(.110, .018, 20, 6, "lavender").aim((.25, -.9, .25)).at(-.665, -.35, 1.355), k.hand(.17, "grip", "bone", "graphite").aim((.12, -.55, .85)).at(-.565, -.56, 1.36))
    w, l = .46, 1.06
    roll = k.cyl(.034, w + .06, .006, 14, "paper").stand("left").at(-w / 2 - .03, 0, 0) + (k.sphere(.034, 12, 8, "oxblood").at(w / 2 + .055, 0, 0) + k.cyl(.012, .05, 0, 8, "sepia").stand("left").at(w / 2 + .01, 0, 0)).both()
    sheet = [(0, -.030, 0), (0, -.036, -.10), (0, -.030, -.45), (0, -.045, -.85), (0, -.10, -l), (0, -.19, -l - .07), (0, -.24, -l + .01), (0, -.19, -l + .06), (0, -.15, -l + .005)]
    s = k.sweep(k.rect2(w, .006), k.curve_pts(sheet, 4), "paper", up=(0, -1, 0), sharp=60)
    ink = k.print_text("RULES", .085, "oxblood").at(0, 0, -.115)
    rng = random.Random(4)
    for i in range(11):
        z = -.205 - i * .058
        ink += k.print_text(str(i + 1), .038, "graphite").at(-w * .40, 0, z) + k.quad(rng.uniform(.18, .29), .011, "oxblood" if i == 10 else "graphite", 0, z, .0012).at(-.01, 0, 0)
    ink += k.slab(k.circle2(.040, 14), .010, .003, mat="oxblood").at(w * .32, .002, -l + .16)
    g = roll + s + ink.at(0, -.0415, 0)
    a.add(g.rot(x=-4, y=3).rz(20).at(-.55, -.70, 1.47))
