"""Watcher: records everything and reports to nobody. The recordings have to go somewhere."""
import math

import kit as k

SHOT = dict(az=24, el=8)
C = (0, 0, 1.30)
P = k.Pose(x=9, y=6, z=16, about=C)


def build():
    m = k.Model("watcher_drone", "enemy")
    m.part("body", C, pose=P).add(_pod().at(*C))
    _eye(m)
    _rotors(m)
    _recorder(m)
    _tether(m)
    _tagger(m)
    m.marker("fx_cast", P((0, -.7, 1.3)))
    m.marker("fx_hit", P((0, -.3, 1.25)))
    return m


def _pod():
    """Dome-camera shell, split along a seam."""
    prof = [(.0, -.30), (.20, -.27), (.33, -.15), (.375, 0)]
    top = [(.385, .02), (.37, .12), (.29, .24), (.14, .30), (0, .31)]
    g = k.lathe(prof, 28, "graphite", sharp=70) + k.ringcyl(.392, .34, .035, .008, 28, "orange").at(0, 0, -.012) + k.lathe(top, 28, "bone", sharp=70)
    g = g.scale(1, 1.05, 1)
    g += k.box(.24, .16, .06, .02, 2, "putty_dark").at(0, .14, .29)
    g += k.antenna(.34, .009).rot(x=-14, y=12).at(.12, .20, .30) + k.antenna(.22, .009, tip="orange").rot(x=-14, y=-16).at(-.10, .20, .30)
    g += k.led(.022, "led_red").rot(x=-38).at(.10, -.235, .215)
    for s in (-1, 1):
        g += k.box(.20, .10, .055, .018, 2, "graphite", taper=(1, .7)).at(s * .43, .02, .06) + k.bolt(.022, .016, "steel").at(s * .40, -.032, .06)
    return g


def _eye(m):
    """One lens, much too large, with a tired shutter."""
    e = m.part("eye_main", (0, -.33, 1.31), "body", pose=P)
    e.add(k.lens(.255, .20, "graphite", ring_mat="steel", pupil="led_red").at(0, -.27, 1.31))
    hood = k.lathe([(.300, 0), (.300, .26), (.285, .27), (.285, 0)], 24, "bone", arc=168, sharp=40, edge=(1,)).rz(6).stand("front").at(0, -.27, 1.31)
    lid = k.slab([(-.215, .02), (.215, .02), (.20, .10), (.15, .165), (.08, .20), (0, .213), (-.08, .20), (-.15, .165), (-.20, .10)], .02, .006, mat="graphite").rot(y=-9).at(0, -.462, 1.345)
    m.part("eye_lid", (0, -.40, 1.45), "eye_main", pose=P).add(hood, lid)
    m.parts["body"].add(k.cyl(.27, .10, .015, 26, "graphite").stand("front").at(0, -.24, 1.31))


def _rotors(m):
    for key, s in (("L", 1), ("R", -1)):
        c = (s * .76, .02, 1.37)
        rotor = k.fan(.52, .10, 5, blade="teal", shroud=False, hub_label=None, pitch=26, thick=.007).only("rotor")
        lean = k.Pose(y=s * 8, about=c)
        duct = k.ringcyl(.275, .245, .12, .014, 30, "bone").at(0, 0, -.06) + k.ring(k.box(.25, .026, .022, .005, 1, "graphite").at(.13, 0, -.045), 3)
        duct += k.cyl(.06, .05, .008, 14, "graphite").at(0, 0, -.06) + k.hazard(.16, .05).at(0, -.274, 0).rz(s * 40)
        duct += k.led(.018, "led_amber" if s > 0 else "led_white").at(0, -.27, 0).rz(-s * 14)
        m.parts["body"].add(lean(duct.at(*c)))
        m.part(f"fan_{key}", P(lean(c)), "body", rot=(-90, 0, 0)).add(P(lean(rotor.rx(-90).at(*c).at(0, 0, -.045))))


def _recorder(m):
    """Open tape reel on its back. The take-up reel fell off in the first year."""
    c = (.14, .47, 1.40)
    m.parts["body"].add(k.box(.40, .16, .34, .025, 2, "putty_dark").at(.02, .40, 1.38), k.cyl(.03, .12, .004, 12, "steel").stand("back").at(c[0], .44, c[2]))
    m.part("reel_tape", (c[0], c[1] + .03, c[2]), "body", rot=(0, 0, 180), pose=P).add_local(k.tape_reel(.235, .06, .72, "bone", "oxblood"))
    a = P((.305, .50, 1.36))
    pts = [a, (.44, .56, 1.0), (.36, .62, .60), (.50, .58, .28), (.42, .40, .10)]
    m.part("cable_tape", a, "body").add(k.ribbon(pts, .06, 2, up=(0, 1, .15), mat="toner", stripe=None, sub=5))
    heap, rad = [], [.20, .30, .24, .34, .18, .28, .37, .22, .30, .15]
    for i in range(40):
        f = i / 39
        r, ang = rad[int(f * 9)] * (1 - .2 * f), i * .93 + .4
        heap.append((.40 + r * math.cos(ang) * 1.25, .34 + r * math.sin(ang), .055 + .13 * (1 - f) + .03 * math.sin(i * 2.1)))
    m.parts["body"].geo = m.parts["body"].geo + k.ribbon(heap, .05, 1, up=(.25, .1, 1), mat="toner", stripe=None, sub=4)


def _tether(m):
    """Curly cord to a floor socket. It is a very short patrol."""
    top, base, n, turns = P((0, .02, 1.02)), (-.10, .06, .10), 150, 13
    pts = []
    for i in range(n + 1):
        f = i / n
        c = [base[j] + (top[j] - base[j]) * f for j in range(3)]
        w = .062 * min(1, f * 14, (1 - f) * 14)
        a = f * turns * math.tau
        pts.append((c[0] + .13 * math.sin(f * math.pi) + w * math.cos(a), c[1] + w * math.sin(a), c[2]))
    g = k.tube(pts, .021, 6, "graphite", 0) + k.cyl(.05, .09, .01, 14, "graphite").at(base[0], base[1], .06)
    x, y = base[0], base[1] - .02
    g += k.box(.46, .40, .07, .022, 2, "putty").at(x, y, .035) + k.led(.016, "led_red").at(x - .14, y - .2, .036)
    g += k.hazard(.20, .04).at(x + .06, y - .2, .035) + k.screws(.38, .32, .014, skip=(1,)).face("top").at(x, y, .07)
    m.parts["body"].geo = m.parts["body"].geo + g


def _tagger(m):
    """The arm that does the tagging."""
    sh, el, wr = (-.24, -.18, 1.10), (-.44, -.36, .86), (-.36, -.68, 1.00)
    g = k.limb([sh, el, wr], .032, .85, "steel", "graphite", "orange", last=True) + k.gripper(.12, 3, .013, 24).aim((.1, -1, .15)).at(*wr)
    tag = k.slab([(-.075, -.13), (.075, -.13), (.075, .08), (.035, .125), (-.035, .125), (-.075, .08)], .010, .003, [k.circle2(.014, 10, 0, .092)], 1, "card_stock")
    tag += k.quad(.12, .035, "orange", 0, .04, .0108) + k.print_text("YOU", .062, "graphite").at(0, -.0095, -.02)
    tag += k.quad(.10, .010, "graphite", 0, -.075, .0108) + k.quad(.07, .010, "graphite", -.015, -.10, .0108)
    g += tag.rot(y=-8, x=-4).at(wr[0] + .01, wr[1] - .125, wr[2] - .16)
    g += k.tube([(wr[0], wr[1] - .115, wr[2] + .02), (wr[0] + .015, wr[1] - .14, wr[2] - .03), (wr[0] + .002, wr[1] - .125, wr[2] - .068)], .005, 5, "bone", 3)
    m.part("arm_R", sh, "body", pose=P).add(g)
