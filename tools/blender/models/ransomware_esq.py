"""RANSOMWARE, ESQ.: a briefcase in a barrister's gown with a padlock for a head. The key is right there. It is not for you."""
import math

import numpy as np

import kit as k
from models.the_fence import cloak

SHOT = dict(az=22, el=5, lens=60)
W, H, D, CZ = 1.92, 1.36, .62, 2.36
FY = -D / 2
P = k.Pose(x=3, y=-2, z=10, about=(0, 0, 1.6))
HEAD = k.Pose(x=5, y=4, z=8, about=(0, -.05, 3.2), scale=1.16)
#         radius  sx   sy   cy    z    opening
GOWN = ((.98, 1.24, .62, .22, .95, 74), (1.00, 1.22, .60, .20, 1.50, 76), (.98, 1.20, .56, .16, 2.20, 80), (.96, 1.20, .52, .12, 2.80, 84), (.96, 1.20, .50, .08, 3.06, 84), (.42, 1.2, .42, .04, 3.20, 70))


def build():
    m = k.Model("ransomware_esq", "boss")
    body = m.part("body", (0, 0, 1.70), pose=P)
    body.add(_case(), _hostages(), cloak(GOWN, "cloth_dark", "oxblood", .03, 48, 13, .040), _collar())
    _lid(m)
    _head(m)
    _arms(m)
    _legs(m)
    m.marker("fx_cast", P((0, -1.3, 2.9)))
    m.marker("fx_hit", P((0, -.5, 2.4)))
    return m


# ---------------------------------------------------------------- briefcase
def _corner(r=.17, t=.02):
    """Brass corner guard for the front-top-right corner of a unit case, wrapped on three sides."""
    o = [(-r, 0), (0, 0), (0, -r), (-r * .35, -r * .80), (-r * .80, -r * .35)]
    return k.slab(o, t, .006, mat="brass", back=False)


def _case():
    """Back half: a hard shell with an open front, lined in something expensive."""
    d = D * .56
    g = k.slab(k.rect2(W, H, .12, 4), d, .035, [k.rect2(W - .12, H - .12, .08, 3)], 2, "oxblood").at(0, D / 2, CZ)
    g += k.slab(k.rect2(W - .10, H - .10, .08, 3), .03, 0, mat="oxblood", back=True).at(0, D / 2 - .02, CZ)
    g += k.slab(k.rect2(W - .12, H - .12, .08, 3), .012, 0, mat="lavender", back=False).at(0, D / 2 - .05, CZ)
    g += k.slab(k.rect2(W + .012, H + .012, .125, 4), .035, .010, [k.rect2(W - .12, H - .12, .08, 3)], 1, "brass", True).at(0, D / 2 - d + .036, CZ)
    for s in (-1, 1):
        g += k.box(.24, .10, .10, .02, 2, "brass").at(s * .55, .03, CZ + H / 2 + .03)
    g += k.tube([(-.30, .12, CZ + H / 2), (-.30, .12, CZ + H / 2 + .12), (-.20, .12, CZ + H / 2 + .20), (.20, .12, CZ + H / 2 + .20), (.30, .12, CZ + H / 2 + .12), (.30, .12, CZ + H / 2)], .045, 9, "graphite", 3)
    g += k.box(1.10, .46, .16, .04, 2, "graphite").at(0, .06, CZ - H / 2 - .05)
    return g


def _hostages():
    """Your files, filed. The light is on so you can see them."""
    y, z0 = .10, CZ - H / 2 + .07
    g = k.box(W - .20, .02, .05, 0, 1, "led_amber").at(0, .20, CZ + H / 2 - .10) + k.slab(k.rect2(W - .30, H - .34, .04, 2), .006, 0, mat="led_amber", back=False).at(0, .245, CZ - .02)
    for i in range(9):
        x = -.76 + i * .19
        c = ("card_stock", "teal", "card_stock", "sepia", "card_stock", "bone", "card_stock", "oxblood", "card_stock")[i]
        h = .94 + .10 * ((i * 5) % 3)
        fold = k.slab([(-.27, 0), (.27, 0), (.27, h - .10), (.10, h - .10), (.06, h), (-.16, h), (-.20, h - .10), (-.27, h - .10)], .055, .008, mat=c, seg=1)
        g += fold.rot(z=62, y=0).rot(y=(i % 3 - 1) * 3).at(x, y - .02, z0)
        if i % 2 == 0:
            g += _padlock(.115).rot(z=30).at(x + .03, y - .29, z0 + .60 - .05 * (i % 3))
    # the ones who can still reach the edge
    for i, (x, dz, t, c) in enumerate(((-.76, .02, -7, "card_stock"), (-.47, .05, 4, "teal"), (-.18, .00, -3, "yellowed"), (.17, .01, 5, "card_stock"), (.46, .06, -4, "oxblood"), (.75, .02, 8, "card_stock"))):
        g += _witness(c).rot(x=9, y=t).at(x, -.36 + .03 * (i % 2), CZ + H / 2 + .055 + dz)
    return g


def _witness(mat):
    """One captive file, up on its toes. They are all looking at the key."""
    g = k.slab(k.round2([(-.135, -.52), (.135, -.52), (.135, .085), (.02, .085), (-.02, .145), (-.135, .145)], .012, 1), .030, .008, seg=1, mat=mat)
    for s in (-1, 1):
        g += k.dome(.050, .018, 14, 3, "bone", base=False).stand("front").at(s * .060, -.029, .010) + k.disc(.025, "black_glass", 10, .0475).at(s * .060 + .018, 0, .002)
        g += k.box(.066, .012, .015, 0, 1, "graphite").rot(y=s * 20).at(s * .062, -.036, .082)
    return g


def _padlock(s=.12, body="brass"):
    """Small padlock facing -Y, hung from its shackle at the top."""
    g = k.slab(k.rect2(s, s * .84, s * .14, 2, 0, -s * .42), s * .42, s * .06, seg=1, mat=body).at(0, s * .21, 0)
    g += k.tube([(-s * .30, 0, -s * .06), (-s * .30, 0, s * .28), (0, 0, s * .58), (s * .30, 0, s * .28), (s * .30, 0, -s * .06)], s * .075, 6, "steel", 3)
    return g + k.disc(s * .11, "black_glass", 9, .001).at(0, -s * .21, -s * .36) + k.quad(s * .09, s * .24, "black_glass", 0, -s * .50, .001).at(0, -s * .21, 0)


def _lid(m):
    """Front panel, hinged at the bottom. It falls open when it has you."""
    hinge = (0, FY + .22, CZ - H / 2 + .04)
    ajar = k.Pose(x=20, about=hinge)
    j = m.part("jaw_lid", hinge, "body", pose=P)
    y, d = FY + .24, .24
    g = k.slab(k.rect2(W, H, .12, 4), d, .045, mat="oxblood", seg=3).at(0, y, CZ)
    f = y - d
    g += k.slab(k.rect2(W + .010, H + .010, .125, 4), .035, .010, [k.rect2(W - .10, H - .10, .08, 3)], 1, "brass", True).at(0, y + .002, CZ)
    # saddle stitching and a sunk panel
    g += k.slab(k.rect2(W - .22, H - .22, .07, 3), .010, .004, [k.rect2(W - .26, H - .26, .055, 3)], 1, "sepia", False).at(0, f, CZ)
    for sx in (-1, 1):
        for sz in (-1, 1):
            c = _corner(.23, .022) if sx > 0 else _corner(.23, .022).mirror()
            c = c if sz > 0 else c.scale(1, 1, -1)
            g += c.at(sx * (W / 2 + .006), f - .0, CZ + sz * (H / 2 + .006))
            g += k.box(.026, d * .9, .22, .008, 1, "brass").at(sx * (W / 2 + .004), y - d * .5, CZ + sz * (H / 2 - .115)) + k.box(.22, d * .9, .026, .008, 1, "brass").at(sx * (W / 2 - .115), y - d * .5, CZ + sz * (H / 2 + .004))
    # the clock
    clock = k.slab(k.rect2(1.04, .44, .05, 3), .035, .012, mat="brass", back=False) + k.sevenseg("71 59", .24, "led_red").at(0, -.030, .02)
    g += clock.at(0, f, CZ - .20)
    # combination latches
    for s in (-1, 1):
        lat = k.box(.40, .06, .17, .02, 2, "brass").at(0, -.02, 0) + k.slab(k.rect2(.27, .10, .012, 2), .010, 0, mat="black_glass", back=False).at(-.035, -.048, 0)
        for i, ch in enumerate("739" if s > 0 else "140"):
            lat += k.cyl(.045, .060, .008, 12, "bone").stand("left").at(-.035 + (i - 1) * .078 - .030, -.045, 0) + k.print_text(ch, .066, "graphite").at(-.035 + (i - 1) * .078, -.0912, 0)
        lat += k.cyl(.030, .03, .006, 10, "steel").stand("front").at(.145, -.045, 0)
        g += lat.at(s * .58, f, CZ + H / 2 - .20)
    g += k.print_text("R. & ASSOCIATES", .085, "brass").at(0, f, CZ + .255) + k.print_text("TIME TO SETTLE", .066, "brass").at(0, f, CZ - .485)
    for x in (-.47, .17, .75):  # somebody else's fingers
        g += k.Geo.join(k.box(.040, .20, .042, .014, 1, "bone").at(x + q, y - .11, CZ + H / 2 + .022) + k.box(.040, .046, .085, .014, 1, "bone").at(x + q, f - .006, CZ + H / 2 - .012) for q in (-.112, -.066, .066, .112))
    j.add(ajar(g))


def _collar():
    """Bands, starched. The rest of the shirt was not disclosed."""
    z = CZ + H / 2
    g = k.lathe([(.36, 0), (.33, .10), (.25, .16), (.22, .24)], 22, "bone", sharp=70).scale(1, .72, 1).at(0, -.02, z + .02) + k.cyl(.17, .26, .02, 18, "dark_steel").at(0, -.02, z + .10)
    return g


# ---------------------------------------------------------------- head
def curl(r=.085, w=.20, seg=14):
    """One roll of horsehair, axis along X, turned at both ends."""
    g = k.cyl(r, w, r * .28, seg, "bone").stand("left").at(-w / 2, 0, 0)
    for s in (-1, 1):
        g += k.ringcyl(r * .62, r * .40, .012, .003, seg - 2, "putty_dark", True).stand("left" if s > 0 else "right").at(s * w / 2, 0, 0) + k.disc(r * .20, "putty_dark", 8, .002).face("left" if s > 0 else "right").at(s * w / 2, 0, 0)
    return g


def _head(m):
    z, f = 3.60, -.36
    lean = lambda g: P(HEAD(g))  # noqa: E731
    h = m.part("head", lean((0, 0, 3.22)), "body")
    g = k.slab(k.rect2(.98, .76, (.26, .26, .16, .16), 6), .46, .055, mat="brass", seg=3).at(0, f + .46, z)
    g += k.slab(k.rect2(.80, .58, (.19, .19, .10, .10), 5), .016, .006, mat="steel", back=False).at(0, f, z)
    # keyhole: nose, mouth and business model
    key = k.circle2(.066, 18, 0, -.075) + []
    g += k.slab(key, .012, .003, mat="black_glass", back=False).at(0, f - .016, z) + k.slab([(-.028, -.11), (-.062, -.255), (.062, -.255), (.028, -.11)], .012, .003, mat="black_glass", back=False).at(0, f - .016, z)
    g += k.slab(k.circle2(.098, 22, 0, -.075), .008, .002, [k.circle2(.070, 18, 0, -.075)], 1, "brass", False).at(0, f - .016, z)
    # shackle, up through the wig
    R = .31
    arc = [(-R, 0, .28), (-R, 0, .52)] + [(-R * math.cos(math.pi * i / 10), 0, .54 + R * math.sin(math.pi * i / 10)) for i in range(11)] + [(R, 0, .52), (R, 0, .28)]
    g += k.tube([(x, f + .24, z + q) for x, _, q in arc], .078, 12, "steel", 0) + k.Geo.join(k.lathe([(.12, 0), (.12, .04), (.09, .06)], 16, "brass", edge=(1,)).at(s * R, f + .24, z + .36) for s in (-1, 1))
    g += k.print_text("HARDENED", .060, "graphite").at(0, f - .0165, z + .240)
    h.add(lean(g + _wig(z, f)))
    # half-moon spectacles
    spec = k.Geo()
    for s in (-1, 1):
        rim = [(.135 * math.cos(a), .105 * math.sin(a)) for a in (math.pi + math.pi * i / 10 for i in range(11))]
        spec += k.tube([(s * .205 + x, f - .085, z + .075 + q) for x, q in rim], .012, 6, "gold_pin", 0) + k.tube([(s * .07, f - .085, z + .075), (s * .34, f - .085, z + .075)], .010, 5, "gold_pin", 0)
        spec += k.tube([(s * .34, f - .085, z + .075), (s * .47, f - .04, z + .10), (s * .50, f + .15, z + .12)], .010, 5, "gold_pin", 2)
    spec += k.tube([(-.07, f - .085, z + .075), (0, f - .095, z + .105), (.07, f - .085, z + .075)], .011, 5, "gold_pin", 3)
    h.add(lean(spec))
    for name, s in (("eye_L", 1), ("eye_R", -1)):
        eye = k.slab([(-.115, -.030), (.115, -.040), (.115, .035), (-.115, .000)], .018, .005, mat="led_red", back=False)
        lid = k.slab([(-.135, .010), (.135, .048), (.140, .112), (-.130, .070)], .050, .014, mat="brass", back=False)
        sock = k.slab(k.rect2(.27, .15, .03, 2, 0, .0), .006, 0, mat="black_glass", back=False)
        e = eye.at(0, -.004, 0) + lid + sock
        at = (s * .205, f - .016, z + .095)
        m.part(name, lean(at), "head").add(lean((e if s > 0 else e.mirror()).at(*at)))


def _wig(z, f):
    """Full-bottomed, court approved, slightly singed."""
    g = k.Geo()
    y0 = f + .24
    for i, (dy, r) in enumerate(((-.20, .10), (-.07, .115), (.08, .115), (.22, .10))):  # crown rolls run front to back over the shoulders of the lock
        for x, w in ((-.42, .20), (.42, .20), (0, .40)):
            g += curl(r, w).at(x, y0 + dy, z + .42 + (.035 if abs(dy) < .1 else 0))
    for s in (-1, 1):
        for i in range(6):
            zz = z + .30 - i * .172
            x = s * (.575 + .035 * math.sin(i * 1.1) + .03 * (i > 3))
            g += curl(.092, .19).rot(z=s * 8).at(x, y0 - .13, zz) + curl(.092, .17).rot(z=s * 4).at(x + s * .02, y0 + .06, zz - .05)
        for i in range(4):
            g += curl(.092, .22).rot(z=s * 60).at(s * .47, y0 + .27, z + .24 - i * .175)
    back = k.lathe([(.10, -.42), (.40, -.36), (.50, -.10), (.50, .24), (.42, .40), (.10, .46)], 18, "bone", sharp=70).scale(1.08, .36, 1).at(0, y0 + .20, z)
    g += back + k.Geo.join(curl(.085, .62).at(0, y0 + .38, z + .26 - i * .165) for i in range(4))
    tail = k.tube([(0, y0 + .34, z - .36), (.02, y0 + .46, z - .56), (-.02, y0 + .44, z - .86)], .085, 9, "bone", 4, size=lambda t: 1 - .55 * t)
    bow = k.slab([(0, 0), (.17, .10), (.17, -.10)], .03, .008, mat="cloth_dark").both().at(0, y0 + .47, z - .42)
    return g + tail + bow


# ---------------------------------------------------------------- arms
def gold_key(l=.62, mat="gold_pin"):
    """Hangs from the origin, bow at the top."""
    r = l * .20
    g = k.torus(r, l * .042, 20, 7, mat).stand("front").at(0, 0, -r) + k.cyl(l * .042, l * .66, .004, 10, mat).at(0, 0, -l) + k.cyl(l * .075, l * .05, .006, 12, mat).at(0, 0, -r * 2 - l * .04)
    for z, w in ((-l * .97, .17), (-l * .87, .12), (-l * .77, .17)):
        g += k.box(l * w, l * .05, l * .065, .004, 1, mat).at(l * w * .55, 0, z)
    return g


def pleats(n=8, amp=.05):
    """Radial folds for lathed cloth."""
    def fold(c):
        r = 1 + amp * np.sin(n * np.arctan2(c[:, 1], c[:, 0]) + c[:, 2] * 3)
        return np.stack([c[:, 0] * r, c[:, 1] * r, c[:, 2]], 1)
    return fold


def _gown_sleeve(sh, el, wr):
    """Wide sleeve that stops at the elbow and thinks about it."""
    d0 = tuple(el[j] - sh[j] for j in range(3))
    d1 = tuple(wr[j] - el[j] for j in range(3))
    l0, l1 = math.dist(sh, el), math.dist(el, wr)
    g = k.lathe([(.20, -.06), (.25, .04), (.25, l0 * .5), (.29, l0 * .9), (.27, l0)], 34, "cloth_dark", sharp=80).warp(pleats(7, .045)).aim(d0).at(*sh)
    g += k.lathe([(.25, -.10), (.28, .02), (.31, l1 * .30), (.38, l1 * .56), (.35, l1 * .57), (.17, l1 * .30)], 36, ["cloth_dark"] * 3 + ["oxblood"] * 2, sharp=80).warp(pleats(7, .065)).aim(d1).at(*el)
    g += k.cyl(.125, l1 * .56, .01, 16, "graphite", .105).aim(d1).at(*[el[j] + d1[j] * .30 for j in range(3)])
    g += k.lathe([(.125, 0), (.150, .02), (.158, .15), (.130, .16)], 18, "bone", edge=(2,), sharp=60).aim(d1).at(*[el[j] + d1[j] * .80 for j in range(3)])
    return g


def _arms(m):
    # near hand: the key, held just out of reach
    sh, el, wr = (1.10, .04, 2.94), (1.62, -.02, 2.44), (1.50, -.92, 2.66)
    a = m.part("arm_L", sh, "body", pose=P)
    a.add(_gown_sleeve(sh, el, wr), k.hand(.25, "point", "bone", "putty").rot(x=62, z=4).at(*wr))
    hook = (1.58, -1.24, 2.70)
    c = m.part("cable_key", P(hook), "arm_L", pose=None)
    c.add(P(k.torus(.10, .012, 20, 6, "steel").stand("left").at(hook[0], hook[1], hook[2] - .08) + gold_key(.72).rot(z=24).at(hook[0], hook[1], hook[2] - .16)))
    tag = k.slab([(-.08, -.16), (.08, -.16), (.08, .02), (.03, .07), (-.03, .07), (-.08, .02)], .010, .003, mat="card_stock") + k.print_text("YOURS", .052, "oxblood").at(0, -.0105, -.07)
    c.add(P(tag.rot(y=-10, z=20).at(hook[0] - .12, hook[1] - .02, hook[2] - .28)))
    # far hand: terms, all of them
    sh, el, wr = (-1.10, .04, 2.94), (-1.64, -.16, 2.42), (-1.34, -.98, 2.46)
    a = m.part("arm_R", sh, "body", pose=P)
    a.add(_gown_sleeve(sh, el, wr), k.hand(.25, "grip", "bone", "putty").mirror().rot(x=58, z=-10).at(*wr))
    top = (wr[0] - .02, wr[1] - .20, wr[2] + .20)
    scroll = m.part("cable_terms", P(top), "arm_R", pose=None)
    x, y, z = top
    run = [(x, y + .05, z + .06), (x, y - .03, z - .02), (x + .02, y - .05, z - .55), (x - .02, y + .02, z - 1.25), (x + .02, y - .06, z - 1.95), (x, y - .16, z - 2.42)]
    run = [P(q) for q in run]
    x1, y1, _ = run[-1]
    run += [(x1 + .02, y1 - .30, .085), (x1 + .10, y1 - .66, .045), (x1 + .16, y1 - .90, .13), (x1 + .14, y1 - .76, .22)]
    scroll.add(k.paper_strip(run, .62, rows=2, holes=False, up=(0, -1, .4), sub=5, seed=11))
    seal = k.lumpy(k.cyl(.11, .035, .012, 16, "oxblood"), .012, 14, 2).stand("front") + k.print_text("R", .11, "brass").at(0, -.042, 0)
    scroll.add(P(k.cyl(.045, .74, .01, 12, "sepia").stand("left").at(x - .37, y + .04, z + .06)), P(seal.at(x + .20, y - .075, z - .36)), P(k.label(.40, .13, "SIGN HERE", bar="orange", lines=0).at(x - .05, y - .058, z - .20)))


# ---------------------------------------------------------------- legs
def _legs(m):
    """Pinstripe, pressed. Spats, because standards."""
    for name, s, yk, ya, yaw in (("leg_L", 1, -.16, -.14, 18), ("leg_R", -1, .02, .10, -4)):
        hip, knee, ank = (s * .40, .06, 1.66), (s * .46, yk, .96), (s * .48, ya, .26)
        g = k.Geo()
        for a, b, w0, w1 in ((hip, knee, .33, .27), (knee, ank, .275, .235)):
            l = math.dist(a, b)
            leg = k.box(w0, w0 * .92, l, .045, 2, "cloth_dark", taper=(w1 / w0, w1 / w0)).at(0, 0, l / 2)
            tilt = math.degrees(math.atan2(w0 - w1, 2 * l))
            for i in (-1, 0, 1):
                leg += k.quad(.009, l * .92, "bone", i * .075, 0, .0).rot(x=-tilt).at(0, -(w0 + w1) * .23 - .004, l / 2) + k.quad(.009, l * .92, "bone", i * .07, 0, .0).rot(x=-tilt).face("left").at((w0 + w1) * .25 + .004, 0, l / 2)
            g += _hang(leg, a, b)
        g += k.sphere(.150, 14, 9, "cloth_dark").at(*knee)
        m.part(name, hip).add(g + shoe().rz(yaw).at(ank[0], ank[1] + .02, 0))


def shoe(s=1.0, mat="graphite", spat="bone"):
    """Dress shoe with a buttoned spat: toe to -Y, ankle above the origin, about .74 long at s=1."""
    g = k.loft([(k.rect2(.27, .70, .11, 4), (0, -.16, .04)), (k.rect2(.27, .70, .11, 4), (0, -.16, .09)), (k.rect2(.23, .50, .10, 4), (0, -.08, .16)), (k.rect2(.21, .26, .09, 4), (0, .04, .22))], mat, sharp=60)
    g += k.box(.29, .74, .045, .02, 2, "rubber").at(0, -.16, .024)
    if spat:
        g += k.box(.27, .36, .19, .05, 2, spat, taper=(.86, .74), shift=(0, .02)).at(0, .0, .215)
        g += k.Geo.join(k.cyl(.014, .012, .003, 8, "brass").stand("left").at(.128 - i * .010, -.02 + i * .012, .16 + i * .052) for i in range(3))
    return g.scale(s)


def _hang(g, a, b):
    """Hang a leg section built upwards from z=0 so it runs down from a to b, front kept forwards."""
    dx, dy, dz = b[0] - a[0], b[1] - a[1], a[2] - b[2]
    return g.scale(1, 1, -1).rot(x=math.degrees(math.atan2(dy, dz)), y=-math.degrees(math.atan2(dx, dz))).at(*a)
