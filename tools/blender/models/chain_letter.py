"""Chain Letter: an envelope with teeth. It walks on four fountain pens and drags its copies behind it."""
import math

import kit as k

from models import _common as c

SHOT = dict(az=24, el=8)
W, H, T, Z0 = 1.14, .74, .26, .60
P = k.Pose(x=8, y=-5, z=12, about=(0, 0, .75))


def build():
    m = k.Model("chain_letter", "enemy")
    m.part("body", (0, 0, .75), pose=P).add(_envelope(), _flap(), _back())
    _jaw(m)
    _tongue(m)
    _eyes(m)
    _pens(m)
    _copies(m)
    m.marker("fx_cast", P((0, -.6, 1.2)))
    m.marker("fx_hit", P((0, -.2, 1.05)))
    return m


def _envelope():
    """Stuffed paper body, open towards the viewer. The pocket front is the jaw."""
    g = k.slab(k.rect2(W, H, .035, 3), .03, .008, mat="card_stock").at(0, T / 2, Z0 + H / 2)
    side = k.box(.022, T - .03, H * .98, .006, 1, "card_stock").at(W / 2 - .012, 0, Z0 + H / 2)
    g += side.both() + k.box(W * .98, T - .03, .022, .006, 1, "card_stock").at(0, 0, Z0 + .012)
    g += k.quad(W * .94, H * .95, "black_glass").at(0, T / 2 - .032, Z0 + H / 2)
    # airmail edging on the outside of the shell, faded
    for i in range(7):
        g += k.box(.0245, T * .11, H * .10, .002, 1, ("oxblood", "teal")[i % 2]).at(W / 2 - .0115, -T * .30, Z0 + .10 + i * .095).both()
    return g


def _flap():
    """The flap stands up like a hood, seen from the gummed side. Its fold carries the upper teeth."""
    h = .52
    tri = k.round2([(-W / 2, 0), (W / 2, 0), (.05, h), (-.05, h)], .03, 3)
    inner = k.round2([(-W / 2 + .10, .035), (W / 2 - .10, .035), (0, h - .07)], .02, 2)
    g = k.slab(tri, .035, .010, mat="card_stock") + k.slab(inner, .004, 0, mat="sepia", back=False).at(0, -.035, 0)
    g = g.rot(x=-9).at(0, T / 2 - .01, Z0 + H - .015)
    fold = k.cyl(.022, W * .96, .008, 10, "card_stock").stand("left").at(-W * .48, T / 2 - .05, Z0 + H - .01)
    upper = k.teeth(.80, 9, .13, .04, "bone", .45, 5).rx(180).at(0, T / 2 - .09, Z0 + H + .015)
    fang = k.box(.065, .05, .20, .012, 1, "bone", taper=(.12, .3)).rx(180).at(.30, T / 2 - .10, Z0 + H - .085).both()
    return g + fold + upper + fang


def _back():
    """The address side: seven friends, three stamps, one postmark."""
    g = k.Geo()
    for i, w in enumerate((.42, .34, .38, .22)):
        g += k.quad(w, .018, "graphite", -.02 + w / 2 - .2, .06 - i * .07)
    for i, (x, col) in enumerate(((-.42, "oxblood"), (-.27, "teal"), (-.42, "lavender"))):
        z = .24 - (i // 2) * .19
        g += k.slab(k.rect2(.125, .16, .004, 1), .002, 0, mat="paper", back=False).at(x, 0, z) + k.quad(.10, .13, col, x, z, .0028) + k.disc(.032, "paper", 10, .0036).at(x, 0, z)
    ring = k.slab(k.circle2(.10, 22), .0008, 0, [k.circle2(.088, 22)], 1, "graphite", False)
    g += (ring + k.print_text("RETURN", .034, "graphite") + k.Geo.join(k.quad(.22, .008, "graphite", .21, z) for z in (-.045, -.015, .015, .045))).ry(12).at(-.30, -.004, .16)
    g += k.barcode(.34, .06, 4).at(.22, 0, -.28) + k.print_text("7 OF 7", .06, "oxblood").ry(-8).at(.30, 0, .24)
    return g.face("back").at(0, T / 2, Z0 + H / 2)


def _jaw(m):
    """The pocket: three gummed flaps, a V for a lower lip, and the teeth that go with it."""
    y = -T / 2 + .02
    j = m.part("jaw", (0, y, Z0 + .02), "body", pose=P)
    dip = .33
    front = k.slab([(-W / 2, 0), (W / 2, 0), (W / 2, H), (.10, H - dip), (-.10, H - dip), (-W / 2, H)], .03, .009, mat="card_stock").at(0, y, Z0)
    side = k.slab(k.round2([(.03, .02), (W / 2 - .005, .02), (W / 2 - .005, H - .02), (.03, .33)], .02, 2), .012, .005, mat="card_stock", back=False).at(0, y - .029, Z0)
    low = k.slab(k.round2([(-W / 2 + .01, .005), (W / 2 - .01, .005), (.03, .36), (-.03, .36)], .02, 2), .018, .006, mat="card_stock", back=False).at(0, y - .038, Z0)
    j.add(front, side.both(), low)
    ang = math.degrees(math.atan2(dip, W / 2 - .10))
    for s in (-1, 1):
        row = k.teeth(.50, 6, .125, .035, "bone", .45, 6 + s).ry(-s * ang)
        j.add(row.at(s * (W / 4 + .055), y - .012, Z0 + H - dip / 2 - .012))
    seal = k.lumpy(k.cyl(.105, .035, .012, 20, "oxblood"), .016, 11, 3).stand("front")
    seal += k.slab(k.circle2(.066, 18), .010, .004, mat="oxblood", back=False).at(0, -.033, 0) + k.text("7", .085, .006, "bone").at(0, -.043, 0)
    j.add(seal.at(0, y - .05, Z0 + .28))
    j.add(k.print_text("FWD: FWD: FWD:", .055, "oxblood", "mono").rot(y=9).at(-.27, y - .058, Z0 + .075), k.label(.20, .12, "URGENT", bar="orange", lines=1, seed=6).rot(y=-10).at(.445, y - .046, Z0 + .10))


def _tongue(m):
    """Page one of the letter. The rest of it is longer."""
    root = (.0, -.02, Z0 + .52)
    t = m.part("tail_tongue", root, "body", pose=P)
    pts = [(.02, .06, Z0 + .50), (.03, -.10, Z0 + .53), (.05, -.25, Z0 + .46), (.07, -.31, Z0 + .28), (.06, -.27, Z0 + .10), (.09, -.36, Z0 - .02), (.10, -.44, Z0 + .02)]
    t.add(k.paper_strip(pts, .27, rows=2, up=(0, 0, 1), sub=4, seed=5))


def _eyes(m):
    """Two inspection lamps behind cellophane windows, the kind bills arrive in."""
    y = T / 2 - .075
    for name, x, z, w, tilt, mat in (("eye_L", .165, 1.485, .17, 22, "led_red"), ("eye_R", -.165, 1.475, .15, 26, "led_red")):
        at = (x, y, z)
        e = c.eye_slot(w, .052, mat, "graphite", .035).ry(-tilt if x > 0 else tilt)
        m.part(name, at, "body", pose=P).add(e.at(*at))


def _pen(top, tip, mat):
    """Fountain pen used as a shin, nib down."""
    import numpy as np
    d = np.array(tip, float) - np.array(top, float)
    l = float(np.linalg.norm(d))
    prof = [(.018, 0), (.036, .015), (.042, l * .18), (.042, l * .55), (.040, l * .555), (.034, l * .60), (.024, l * .76), (.024, l * .765)]
    g = k.lathe(prof, 16, [mat, mat, mat, "gold_pin", "graphite", "graphite", "graphite"], sharp=40)
    nib = k.slab([(-.020, 0), (-.028, l * .08), (0, l * .235), (.028, l * .08), (.020, 0)], .010, .003, mat="gold_pin").at(0, .005, l * .765)
    nib += k.quad(.004, l * .13, "black_glass", 0, l * .90, .0062) + k.disc(.006, "black_glass", 8, .0066).at(0, 0, l * .845)
    clip = k.box(.010, .010, l * .30, .003, 1, "gold_pin").at(0, -.048, l * .20)
    return (g + nib + clip).aim(tuple(d)).at(*top)


def _pens(m):
    specs = (("leg_FL", (.40, -.04, Z0 + .02), (.60, -.18, .50), (.62, -.34, .0), "oxblood"), ("leg_FR", (-.40, -.04, Z0 + .02), (-.64, -.14, .46), (-.70, -.36, .0), "graphite"),
             ("leg_BL", (.38, .08, Z0 + .02), (.56, .24, .50), (.60, .44, .0), "teal"), ("leg_BR", (-.38, .08, Z0 + .02), (-.56, .24, .50), (-.52, .46, .0), "oxblood"))
    for name, hip, knee, tip, mat in specs:
        g = k.limb([hip, knee], .034, .9, "dark_steel", "graphite", "brass", last=True) + _pen(knee, tip, mat)
        ink = k.lumpy(k.cyl(.06, .006, .002, 14, "toner"), .025, 14, len(name) + int(tip[0] * 10)).at(tip[0], tip[1], 0) if name in ("leg_FL", "leg_BR") else k.Geo()
        m.part(name, hip).add(g, ink)


def _copy(s, seed):
    """A complete, smaller copy of itself."""
    w, h = 1.0 * s, .66 * s
    g = k.slab(k.rect2(w, h, .03 * s, 2), .12 * s, .02 * s, mat="card_stock")
    g += k.slab([(-w / 2, h * .5), (0, -h * .06), (w / 2, h * .5)][::-1], .02 * s, .006 * s, mat="sepia", back=False).at(0, -.12 * s, 0)
    g += k.teeth(w * .56, 5, .13 * s, .04 * s, "bone", .4, seed).rx(180).at(0, -.13 * s, -h * .10)
    e = k.quad(.15 * s, .05 * s, "led_red", 0, 0, .143 * s)
    return g + e.ry(-24).at(.16 * s, 0, h * .24) + e.ry(24).at(-.16 * s, 0, h * .24)


def _copies(m):
    """Chained to the next one, who is chained to the next one."""
    root = (.54, .14, .84)
    t = m.part("tail_copies", root, "body")
    a, b = (.96, .56, .86), (1.02, .92, .40)
    t.add(c.chain([root, (.74, .30, .64), a], .11, .072, .014, ("steel",), 20, 4, 6), _copy(.44, 3).rot(x=6, y=-9, z=26).at(1.02, .60, .86))
    t.add(c.chain([(1.10, .66, .74), (1.14, .82, .50), b], .10, .066, .013, ("steel",), 20, 4, 6), _copy(.32, 5).rot(x=-4, y=8, z=34).at(1.12, .96, .26))
