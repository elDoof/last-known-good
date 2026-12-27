"""Fax Revenant: the office closed, the fax did not. A skull that receives, dressed in everything it ever got."""
import math

import kit as k
from models._mj import curly, grip, handset

SHOT = dict(az=24, el=6)
P = k.Pose(x=9, y=4, z=12, about=(0, .05, 1.80))
FY, HZ = -.40, 2.02


def build():
    m = k.Model("fax_revenant", "elite")
    m.part("body", (0, .05, 1.05)).add(_core(), _robe((200, 232, 262, 292, 322, 350), 3))
    m.part("tail_robe_L", (.25, .10, 1.72), "body").add(_robe((14, 40, 66), 21))
    m.part("tail_robe_R", (-.25, .10, 1.72), "body").add(_robe((96, 124, 150, 176), 33))
    h = m.part("head", (0, .05, 1.80), "body", pose=P)
    h.add(_machine(), _sockets(), _keypad(), _cowl())
    _eyes(m)
    _jaw(m)
    _roll(m)
    _arms(m)
    m.marker("fx_cast", P((0, -.7, 1.85)))
    m.marker("fx_hit", (0, -.5, 1.7))
    return m


def _core():
    """There is nobody in the robe. There is a filing cabinet's worth of dark."""
    g = k.lathe([(.56, .03), (.44, .5), (.33, 1.1), (.27, 1.55), (.22, 1.84)], 20, "cloth_dark", sharp=80).scale(1, .85, 1)
    return g + k.Geo.join(k.torus(.20, .035, 16, 6, "rubber").at(0, .05, 1.70 + i * .055) for i in range(3))


def _robe(angles, seed):
    """Continuous stationery from the collar to the floor, one strip per year."""
    g = k.Geo()
    for i, deg in enumerate(angles):
        a, w = math.radians(deg), .035 * math.sin(i * 2.4 + seed)
        c, s = math.cos(a), math.sin(a) * .86
        long = (i * 7 + seed) % 3
        ring = ((.225, 1.80), (.335, 1.58), (.385 + w, 1.12), (.50 - w, .62), (.645 + w, .16))
        pts = [(c * r, s * r + .03, z) for r, z in ring]
        tail = (.80, .92, 1.10)[long]
        pts += [(c * tail * .92, s * tail * .92 + .03, .022), (c * (tail + .08), s * (tail + .08) + .03, (.016, .05, .016)[long])]
        g += k.paper_strip(pts, .35 - .03 * (i % 2), rows=1 + (i + seed) % 2, holes=True, up=(c, s, 0), sub=3, seed=seed + i, t=.004)
    return g


def _machine():
    """Desktop fax, worn low over the face."""
    g = k.hull([(-.62, -.40, 1.86), (.62, -.40, 1.86), (-.62, .44, 1.86), (.62, .44, 1.86), (-.61, -.41, 2.12), (.61, -.41, 2.12), (-.61, .44, 2.30), (.61, .44, 2.30),
                (-.56, -.28, 2.27), (.56, -.28, 2.27), (-.56, .40, 2.38), (.56, .40, 2.38)], .035, 3, "bone")
    g += k.box(1.18, .80, .09, .025, 2, "graphite").at(0, .02, 1.835)
    brow = k.slab(k.rect2(.66, .115, .02, 2), .020, .006, mat="graphite", back=False) + k.quad(.60, .078, "black_glass", 0, 0, .021) + k.print_text("1 NEW MESSAGE", .058, "led_amber", "mono", lift=.0225)
    g += brow.rx(-47).at(-.10, -.355, 2.205)
    g += (k.button(.07, .045, .016, "orange", .01) + k.led(.013, "led_red").at(-.075, 0, 0)).rx(-47).at(.42, -.355, 2.205)
    side = k.vents(.24, .13, 5, "bone").at(.20, 0, .02) + k.label(.20, .13, "RECEIVING", bar="oxblood", lines=2, seed=4).ry(5).at(-.14, 0, .02)
    # cradle, empty: he is holding it
    cradle = k.box(.20, .62, .05, .015, 2, "graphite") + k.Geo.join(k.box(.19, .14, .06, .02, 2, "graphite").at(0, y, .03) for y in (-.24, .24))
    g += side.face("right").at(-.622, .03, 2.05) + cradle.rot(y=-12).at(-.50, .05, 2.385)
    crack = k.tube([(.30, -.415, 2.10), (.36, -.418, 2.03), (.33, -.414, 1.97), (.40, -.412, 1.90)], .005, 4, "black_glass", 0)
    return g + crack + k.tape_strip(.20, .06, "yellowed", 6).ry(28).at(.455, -.413, 1.985)


def _sockets():
    """Speaker holes, deep enough to look back out of."""
    g = k.Geo()
    for s, r in ((1, .155), (-1, .145)):
        rim = k.lathe([(r * 1.12, 0), (r * 1.10, .022), (r, .026), (r * .93, .004)], 24, "bone", edge=(1,), sharp=50).stand("front")
        g += (rim + k.disc(r * .97, "black_glass", 24, .005)).at(s * .245, FY - .010, HZ + .015)
    nose = k.poly([(-.040, -.035), (-.008, -.030), (-.006, .035), (-.022, .030)], "black_glass", .003)
    return g + nose.both().at(0, FY - .010, HZ - .080)


def _eyes(m):
    for name, s, r in (("eye_L", 1, .056), ("eye_R", -1, .040)):
        at = (s * .245, FY - .015, HZ + .010)
        m.part(name, at, "head", pose=P).add((k.dome(r, .022, 16, 3, "led_red", False).stand("front") + k.ringcyl(r * 1.35, r * .98, .014, .004, 16, "graphite", True).stand("front")).at(*at))


def _keypad():
    """Twelve keys on the temple. The nine has been pressed the most."""
    g = k.slab(k.rect2(.30, .30, .025, 3), .014, .005, mat="putty_dark", back=False)
    for i, ch in enumerate("123456789*0#"):
        x, z = (i % 3 - 1) * .086, .100 - (i // 3) * .067
        worn = ch == "9"
        g += k.slab(k.rect2(.066, .046, .010, 1), .030, .006, seg=1, mat="yellowed" if worn else "graphite", back=False).at(x, 0, z) + k.print_text(ch, .034, "graphite" if worn else "label", lift=.0312).at(x, 0, z)
    return g.face("left").at(.618, -.12, 2.065)


def _cowl():
    """Pages leaving the feeder faster than anybody can read them."""
    g = k.box(.94, .10, .07, .02, 2, "graphite").at(0, .06, 2.375)
    for i, (x, lean, w, top) in enumerate(((-.36, -.16, .30, 2.62), (-.10, -.04, .34, 2.70), (.17, .06, .32, 2.65), (.39, .18, .28, 2.56))):
        pts = [(x, .06, 2.36), (x + lean * .3, .03, 2.36 + (top - 2.36) * .65), (x + lean, .14, top), (x + lean * 1.8, .40, top - .03), (x + lean * 2.3, .66, top - .22), (x + lean * 2.6, .78, top - .50 - .1 * (i % 2))]
        g += k.paper_strip(pts, w, rows=2, holes=i % 2 == 0, up=(0, -1, 0), sub=3, seed=50 + i, t=.004)
    return g


def _jaw(m):
    """Paper exit. Upper teeth are fixed, lower teeth are on the tray."""
    y = FY - .012
    m.parts["head"].add(k.quad(.62, .10, "black_glass", 0, 1.862, .003).at(0, y, 0), k.row(k.box(.066, .035, .075, .010, 1, "bone", taper=(1.1, 1)).at(0, 0, 0), 8, (.075, 0, 0)).at(0, y - .012, 1.885))
    j = m.part("jaw", (0, -.12, 1.80), "head", pose=P)
    tray = k.slab(k.round2([(-.36, 0), (.36, 0), (.33, .34), (-.33, .34)], .04, 3), .05, .015, mat="graphite").face("bottom").at(0, -.14, 1.735)
    j.add(tray, k.row(k.box(.066, .035, .070, .010, 1, "bone", taper=(.92, 1)), 7, (.080, 0, 0)).rx(-6).at(0, y - .040, 1.788))
    root = P((0, y + .02, 1.80))
    t = m.part("tail_tongue", root, "jaw")
    x, yy, z = root
    pts = [(x - .02, yy + .14, z + .015), (x + .01, yy - .06, z + .020), (x + .05, yy - .20, z - .10), (x + .07, yy - .20, z - .42), (x + .05, yy - .24, z - .80), (x + .09, yy - .34, z - 1.25),
           (x + .10, yy - .46, z - 1.62), (x + .13, yy - .70, .030), (x + .20, yy - .98, .016), (x + .22, yy - 1.12, .06)]
    t.add(k.paper_strip(pts, .40, rows=2, up=(0, 0, 1), sub=3, seed=77, t=.004))


def _roll(m):
    """The paper roll has no end. Somebody checked."""
    at = (0, .50, 2.24)
    r = m.part("reel_roll", at, "head", rot=(0, 0, 90), pose=P)
    roll = k.lathe([(.055, -.40), (.215, -.40), (.225, -.39), (.225, .39), (.215, .40), (.055, .40)], 28, "paper", edge=(1, 3), sharp=40)
    ends = k.Geo.join(k.ringcyl(q, q - .006, .003, .001, 24, "sepia", True).at(0, 0, .40) for q in (.10, .15, .19)) + k.cyl(.055, .90, .008, 12, "graphite").at(0, 0, -.45)
    flag = k.quad(.03, .10, "oxblood", 0, .15).face("top").at(0, 0, .402)
    r.add_local((roll + ends + ends.rx(180) + flag).stand("front"))
    m.parts["head"].add(k.Geo.join(k.slab(k.round2([(-.10, -.08), (.12, -.08), (.05, .10), (-.05, .10)], .02, 2), .03, .008, mat="graphite").face("left").at(s * .46 - (.0 if s > 0 else .03), .48, 2.24) for s in (-1, 1)))


def _bone_arm(sh, el, wr):
    g = k.limb([sh, el, wr], .042, .84, "bone", "graphite", "brass", axis="y", last=True)
    return g + k.joint(.060, .10, "graphite", "brass", axis="y").at(*sh)


def _drape(p, w, l1, l2, seed):
    """A page left hanging over a forearm that points forwards."""
    x, y, z = p
    pts = [(x - .10, y + .02, z - l1), (x - .075, y, z - .10), (x, y, z + .062), (x + .075, y, z - .10), (x + .12, y - .02, z - l2)]
    return k.paper_strip(pts, w, rows=2, up=(-1, 0, .2), sub=3, seed=seed, t=.004)


def _arms(m):
    sh, el, wr = (-.36, .02, 1.66), (-.80, .02, 1.72), (-.98, -.24, 2.06)
    a = m.part("arm_R", sh, "body")
    a.add(_bone_arm(sh, el, wr), _drape((-.62, .02, 1.70), .26, .42, .30, 5))
    axis = (.20, -.10, 1)
    a.add((grip(.036, .20, "graphite", "graphite", -1)).aim(axis, 180).at(wr[0] + .01, wr[1] - .06, wr[2] + .07))
    phone = handset(.62, "graphite").ry(90).rz(180)  # cups towards the viewer's right, bar along Z
    a.add(phone.aim(axis, 20).at(wr[0] + .02, wr[1] - .06, wr[2] + .10))
    a.add(curly([(wr[0] + .01, wr[1] - .06, wr[2] - .18), (wr[0] + .03, -.34, 1.70), (-.86, -.42, 1.56), (-.70, -.36, 1.82), P((-.62, -.30, 2.00))], .030, 30, .0085, "graphite", 6, 3))
    sh, el, wr = (.36, .02, 1.66), (.74, -.10, 1.38), (.70, -.50, 1.34)
    a = m.part("arm_L", sh, "body")
    a.add(_bone_arm(sh, el, wr), _drape((.73, -.26, 1.375), .28, .50, .36, 8))
    page = k.slab(k.rect2(.46, .60, .008, 1), .006, 0, mat="paper") + k.quad(.40, .10, "graphite", 0, .21, .0068) + k.print_text("TO: YOU", .070, "paper", lift=.008).at(0, 0, .21)
    page += k.print_text("PAGE 1 OF", .058, "graphite", lift=.0075).at(-.045, 0, .095) + k.tube([(.125, 0, .10), (.145, 0, .115), (.160, 0, .095), (.175, 0, .078), (.190, 0, .095), (.175, 0, .112), (.160, 0, .095), (.145, 0, .078), (.125, 0, .095)], .004, 4, "graphite", 2).at(0, -.008, 0)
    page += k.Geo.join(k.quad(.36 - .07 * (i % 3), .014, "graphite", -.035 * (i % 3), .02 - i * .045, .0068) for i in range(7))
    a.add(page.rot(x=-8, y=7, z=14).at(wr[0] - .02, wr[1] - .12, wr[2] + .10))
    a.add(k.box(.10, .06, .13, .022, 2, "graphite").at(wr[0], wr[1] - .02, wr[2] + .01), k.Geo.join(k.box(.026, .030, .13, .008, 1, "bone").rot(y=-14 + i * 14).at(wr[0] - .05 + i * .045, wr[1] - .145, wr[2] + .03) for i in range(3)))
