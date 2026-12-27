"""Spambot: a pillar box that found a megaphone. It has wonderful news and no idea who you are."""
import math

import kit as k

from models import _common as c

SHOT = dict(az=25, el=7)
W, D, FY = .60, .50, -.25
P = k.Pose(x=4, y=-3, z=10, about=(0, 0, .55))
AIM = k.Pose(x=-6, z=8, about=(0, .02, 1.35))      # the horn tips up and turns to its public


def build():
    m = k.Model("spambot", "enemy")
    m.part("body", (0, 0, .5), pose=P).add(_box(), _front(), _back())
    _horn(m)
    _flag(m)
    _arms(m)
    _legs(m)
    m.marker("fx_cast", (0.05, -.85, 1.55))
    m.marker("fx_hit", (0, -.3, .9))
    return m


def _arch(w, h, n=9):
    r = w / 2
    return [(-r, 0), (r, 0)] + [(r * math.cos(math.pi * i / n), h - r * .55 + r * .55 * math.sin(math.pi * i / n)) for i in range(n + 1)]


def _box():
    g = k.slab(_arch(W, .78), D, .022, mat="lavender").at(0, D / 2, .46)
    g += k.slab(_arch(W + .05, .81), .05, .014, mat="putty").at(0, FY + .045, .452) + k.slab(_arch(W + .05, .81), .05, .014, mat="putty").at(0, D / 2 + .012, .452)
    g += k.box(W + .06, D + .06, .06, .016, 2, "putty_dark").at(0, 0, .45) + k.box(W * .7, D * .7, .10, .02, 2, "graphite").at(0, 0, .39)
    for x in (-1, 1):  # collection times nobody keeps
        g += k.vents(.22, .16, 5, "lavender").face("left" if x > 0 else "right").at(x * W / 2, .06, .64)
    g += k.label(.22, .16, "NO REPLY", bar="orange", lines=2, seed=2).face("left").rot(x=5).at(W / 2 + .001, -.02, .92)
    return g + k.cyl(.10, .16, .02, 18, "graphite").at(0, .02, 1.20) + k.cyl(.125, .04, .01, 18, "putty_dark").at(0, .02, 1.215)


def _front():
    """Overstuffed slot, and the promise underneath it."""
    y, z = FY - .005, .97
    g = k.slab(k.rect2(.46, .15, .035, 3), .05, .014, [k.rect2(.38, .062, .02, 3)], mat="putty", back=False).at(0, y, z) + k.quad(.40, .08, "black_glass").at(0, y - .004, z)
    for i, (x, r, l, col) in enumerate(((-.11, 9, .16, "paper"), (.06, -7, .20, "card_stock"), (.13, 14, .13, "paper"), (-.03, 3, .10, "lavender"))):
        g += _mail(.20, .13, col).face("top").rot(x=12 + i * 5, y=r, z=r).at(x, y - l * .5, z - .01 + i * .012)
    g += k.slab(k.rect2(.46, .24, .02, 3), .012, .004, mat="putty", back=False).at(0, y + .005, .70)
    g += k.print_text("GOOD NEWS", .062, "oxblood").at(0, y - .007, .765) + k.print_text("FOR YOU", .044, "graphite").at(0, y - .007, .705)
    g += k.Geo.join(k.quad(w, .010, "putty_dark", 0, zz, .0135) for w, zz in ((.36, .665), (.30, .64), (.34, .615))).at(0, y + .005, 0)
    return g + k.led(.012, "led_red").at(.24, y, .53) + k.led(.012, "led_amber").at(.19, y, .53)


def _mail(w, h, mat="paper"):
    """Envelope facing -Y."""
    g = k.slab(k.rect2(w, h, .004, 1), .012, .002, mat=mat)
    fold = k.quad(w * .56, .004, "putty_dark", lift=.0132)
    return g + fold.ry(28).at(-w * .24, 0, h * .20) + fold.ry(-28).at(w * .24, 0, h * .20) + k.disc(.016, "oxblood", 9, .014).at(0, 0, -.004)


def _back():
    """Two sacks' worth, one sack."""
    y = D / 2 + .02
    bag = k.lumpy(k.hull([(x * s, y0, z) for z, s, y0 in ((.44, .24, .02), (.52, .30, .24), (.86, .26, .22), (1.0, .20, .02), (.44, .22, .20)) for x in (-1, 1)], .06, 3, "card_stock"), .035, 7, 2).at(0, y, 0)
    g = bag + k.torus(.20, .022, 20, 7, "sepia").scale(1, .62, 1).at(0, y + .10, .99)
    for i, (x, dy, r) in enumerate(((-.10, .06, 14), (.02, .10, -5), (.11, .12, -18), (-.03, .16, 8))):
        g += _mail(.19, .13, ("paper", "lavender", "paper", "paper")[i]).face("back").rot(y=r, x=6).at(x, y + dy, 1.05)
    return g + k.print_text("OUTBOX", .07, "graphite").face("back").at(0, y + .262, .70)


def _horn(m):
    """The head. Everything it hears goes in the back and comes out larger."""
    z = 1.40
    h = m.part("head", (0, .02, 1.28), "body", pose=AIM)
    prof = [(.085, -.30), (.105, -.27), (.105, -.10), (.075, -.06), (.080, .02), (.115, .16), (.185, .30), (.300, .42), (.345, .455), (.350, .475), (.330, .485), (.285, .43), (.17, .31), (.10, .17), (.05, .05), (0, .04)]
    mats = ["graphite", "graphite", "graphite", "graphite", "yellowed", "yellowed", "yellowed", "yellowed", "orange", "orange", "orange", "graphite", "graphite", "graphite", "black_glass"]
    horn = k.lathe(prof, 32, mats, sharp=60, edge=(8, 9)).stand("front").at(0, 0, z)
    cone = k.lathe([(.060, .10), (.105, .20), (.098, .235), (.062, .262), (0, .275)], 20, ["graphite", "steel", "steel", "dark_steel"], sharp=50).stand("front").at(0, 0, z)
    cone += k.Geo.join(k.torus(r, .006, 28, 5, "putty_dark").stand("front").at(0, -d, z) for r, d in ((.198, .335), (.262, .405)))
    grip = k.box(.07, .11, .24, .02, 2, "graphite", shift=(0, .02)).at(0, .06, 1.35) + k.box(.022, .03, .08, .006, 1, "orange").at(0, -.005, 1.40)
    strap = k.tube([(0, .30, z), (.10, .40, 1.40), (.16, .33, 1.24), (.06, .22, 1.25)], .010, 6, "oxblood", 5)
    cap = k.disc(.05, "black_glass", 16).face("back").at(0, .30, z) + k.ring(k.disc(.012, "putty_dark", 6, .001).at(.03, 0, 0), 5, "y").face("back").at(0, .301, z)
    side = k.label(.15, .07, "LOUD", lines=0, ink="oxblood", seed=2).face("left").at(.106, .17, z)
    knob = k.knob(.026, .024, "steel", "oxblood").face("left").at(.103, .06 + .02, z + .045)
    h.add(horn, cone, grip, strap, cap, side, knob, k.led(.011, "led_red").face("left").at(.104, .10, z - .05))
    # eyes: two bicycle lamps clamped on the bell, one of them knocked
    for name, x, r, tilt, mat in (("eye_L", .130, .084, 14, "led_amber"), ("eye_R", -.130, .070, -20, "led_amber")):
        at = (x, -.40, z + .345 + r)
        e = k.lathe([(r * .55, -.12), (r * 1.05, -.05), (r * 1.18, 0), (r * 1.18, .02), (r, .022), (r * .92, .008)], 18, ["graphite", "graphite", "steel", "steel", "steel"], sharp=50).stand("front")
        e += k.dome(r * .94, r * .30, 16, 3, mat, base=False).stand("front").at(0, -.006, 0)
        lid = k.slab(k.circle2(r * 1.16, 16)[:9], .035, .008, mat="yellowed").at(0, -.012, r * .24).ry(tilt)
        stem = k.box(.034, .05, .07, .006, 1, "graphite").at(0, .01, -r * 1.25) + k.box(.055, .085, .024, .006, 1, "graphite").at(0, -.01, -r * 1.25 - .035)
        m.part(name, at, "head", pose=AIM).add((e + lid + stem).at(*at))


def _flag(m):
    """Mail flag: permanently up."""
    at = (W / 2 + .02, .12, .98)
    g = k.cyl(.026, .03, .004, 12, "steel").stand("left") + k.box(.016, .03, .34, .004, 1, "oxblood").at(.022, 0, .16)
    g += k.slab([(-.02, 0), (.15, 0), (.12, .055), (.15, .11), (-.02, .11)], .016, .004, mat="oxblood").rz(-90).at(.03, .0, .22)
    m.part("antenna_flag", at, "body", pose=P).add(g.at(*at))


def _arms(m):
    sh, el, wr = (.34, -.04, 1.04), (.60, -.18, .80), (.60, -.52, .92)
    a = m.part("arm_L", sh, "body", pose=P)
    a.add(c.arm([sh, el, wr], 1, .044, "grip", .13, aim=(0, -.6, 1), cap="brass"), _mail(.30, .20).rot(x=-14, y=-8).at(.60, -.60, 1.08), k.print_text("YOU", .058, "oxblood").rot(x=-14, y=-8).at(.605, -.592, 1.145))
    sh, el, wr = (-.34, -.04, 1.04), (-.58, .02, .78), (-.66, -.30, .72)
    b = m.part("arm_R", sh, "body", pose=P)
    b.add(c.arm([sh, el, wr], -1, .044, "open", .13, aim=(0, -1, .10), roll=180, cap="brass"))
    stack = k.Geo.join(_mail(.24, .16, ("paper", "card_stock", "lavender", "paper", "paper")[i % 5]).face("top").rz((i * 37) % 23 - 11).at(((i * 13) % 5 - 2) * .006, 0, i * .0145) for i in range(9))
    b.add(stack.rot(x=-4).at(-.66, -.42, .755))


def _legs(m):
    for name, s in (("leg_L", 1), ("leg_R", -1)):
        hip, knee, ank = (s * .15, 0, .40), (s * .20, -.07, .24), (s * .20, -.02, .09)
        g = k.limb([hip, knee, ank], .046, .9, "putty_dark", "graphite", "brass", "box")
        g += k.foot(.17, .29, .10, "graphite", "rubber").rz(s * 9).at(ank[0], ank[1] - .01, 0) + k.box(.10, .10, .03, .008, 1, "putty_dark").at(ank[0], ank[1], .095)
        m.part(name, hip).add(g)
    loose = _mail(.19, .13).face("top").rot(z=28).at(-.42, -.42, .0125) + _mail(.19, .13, "lavender").face("top").rot(z=-40).at(.46, -.30, .0125)
    m.parts["leg_R"].add(loose)
