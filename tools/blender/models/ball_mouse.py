"""Ball Mouse: a mouse in both senses, and a rat in the third. Has been behind the desk a long time."""
import math
from dataclasses import replace

import numpy as np

import kit as k
from models._mj import floor

SHOT = dict(az=30, el=8)
HEAD = k.Pose(x=3, y=-4, z=10, about=(0, -.40, .74))


def build():
    m = k.Model("ball_mouse", "enemy")
    m.part("body", (0, .20, .50)).add(_hull(), _belly(), _wear())
    _head(m)
    _arms(m)
    _legs(m)
    _tail(m)
    m.marker("fx_cast", (0, -.9, .85))
    m.marker("fx_hit", (0, -.5, .75))
    return m


def _shell():
    """Top case of the mouse, hunched. Sections run from the shoulders to the rump."""
    secs = []
    spec = ((-.40, .27, .56, .90), (-.26, .37, .44, 1.04), (.00, .46, .34, 1.22), (.28, .50, .28, 1.26), (.54, .47, .27, 1.10), (.74, .37, .30, .84), (.86, .22, .38, .64))
    smooth = zip(k.curve_pts([s[:3] for s in spec], 3), k.curve_pts([(s[0], s[3], 0) for s in spec], 3))
    for y, w, lo, hi in ((p.x, p.y, p.z, q.y) for p, q in smooth):
        out = []
        for i in range(26):
            a = math.tau * i / 26
            c, s = math.cos(a), math.sin(a)
            x = w * math.copysign(abs(c) ** .72, c)
            out.append((x, (lo + hi) / 2 + (hi - lo) / 2 * math.copysign(abs(s) ** .80, s)))
        secs.append((out, y))
    return secs


def _hull():
    secs = _shell()
    lofted = k.loft([([(x, zz) for x, zz in o], (0, 0, y)) for o, y in secs], "putty", sharp=42)

    def stand(c):
        return np.stack([c[:, 0], c[:, 2], c[:, 1]], 1)
    turned = lofted.warp(stand)
    turned = k.Geo(replace(p, faces=tuple(tuple(reversed(f)) for f in p.faces)) for p in turned.pieces)
    # seam between case halves, and the split between the buttons running up the spine
    seam = [(x * 1.004, y, .60 + .02 * math.sin(y * 3)) for x, y in ((.27, -.42), (.385, -.26), (.47, 0), (.508, .28), (.478, .54), (.375, .74), (.20, .875))]
    g = turned + k.tube(seam, .009, 5, "graphite", 3).both()
    return g + k.tube([(0, -.40, .905), (0, -.26, 1.045), (0, -.10, 1.150), (0, .02, 1.215)], .011, 5, "graphite", 4) + k.tube([(x, .02 + .02 * abs(x), 1.222 - 1.05 * x * x * 1.15) for x in (-.40, -.28, -.14, 0, .14, .28, .40)], .011, 5, "graphite", 2)


def _belly():
    """The ball, still in its socket, and the ring that says which way is OPEN."""
    g = k.ringcyl(.265, .185, .06, .015, 26, "putty_dark", True).rx(180).at(0, -.02, .345) + k.sphere(.205, 22, 14, "rubber").at(0, -.02, .255)
    return g + k.Geo.join(k.pad(.04, .02, "graphite").rx(180).at(x, y, .32) for x in (-.24, .24) for y in (.30,))


def _wear():
    """Fluff in the works, and the tape somebody used on the crack."""
    g = k.label(.30, .19, "PROPERTY OF", bar="teal", lines=2, seed=6).scale(.86).face("left").rot(y=-7).at(.504, .33, .86)
    g += k.tape_strip(.26, .085, "yellowed", 3).face("left").rot(y=-20, x=24).at(.470, .02, .92)
    lint = k.lumpy(k.blob([((0, 0, 0), .075), ((.07, .02, -.02), .055), ((-.06, .01, .02), .060), ((.02, -.03, .05), .045)], .024, "dust", 1), .025, 16, 4)
    g += lint.at(.27, -.12, .34) + lint.scale(.8).rz(130).at(-.29, .16, .31)
    return g + k.vents(.22, .10, 3, "putty").face("back").rot(x=-24).at(0, .815, .76)


def _head(m):
    """Snout first. The two buttons are the forehead and it is always frowning with one of them."""
    h = m.part("head", (0, -.36, .74), "body", pose=HEAD)
    skull = k.hull([(-.25, -.30, .56), (.25, -.30, .56), (-.26, -.32, .86), (.26, -.32, .86), (-.21, -.42, .94), (.21, -.42, .94), (-.19, -.74, .60), (.19, -.74, .60), (-.17, -.76, .76), (.17, -.76, .76), (-.095, -1.00, .60), (.095, -1.00, .60), (-.085, -1.00, .70), (.085, -1.00, .70)], .045, 3, "putty")
    h.add(skull)
    for s, lift in ((1, 0), (-1, .028)):
        btn = k.hull([(.012, -.40, .945), (.205, -.40, .925), (.012, -.80, .795), (.175, -.80, .780), (.012, -.40, .990), (.190, -.41, .968), (.012, -.79, .838), (.160, -.79, .822)], .014, 2, "putty_dark").rot(x=lift * 260, about=(0, -.40, .95))
        h.add(btn if s > 0 else btn.mirror())
    h.add(k.wheel(.075, .045, "rubber", "orange", 3).at(0, -.60, .905))
    nose = k.sphere(.052, 14, 9, "oxblood").scale(1.2, .9, .9).at(0, -1.045, .690)
    # incisors, stained by a career in offices
    tooth = k.box(.056, .030, .135, .012, 2, "yellowed", taper=(1.12, 1)).rx(-10)
    h.add(nose, tooth.at(.032, -1.005, .515) + tooth.at(-.032, -1.008, .508), k.quad(.15, .012, "black_glass", 0, .0, .003).at(0, -1.044, .585))
    for s in (-1, 1):  # whiskers: patch wire
        for i, (dz, dx, c) in enumerate(((.05, .34, "steel"), (0, .40, "copper"), (-.05, .33, "steel"))):
            h.add(k.tube([(s * .07, -.98, .64 + dz * .3), (s * (.07 + dx * .5), -1.02, .66 + dz * 1.4), (s * (.07 + dx), -.94, .63 + dz * 2.6)], .0055, 4, c, 3))
        # ears: the retaining rings
        ear = k.ringcyl(.150, .098, .030, .010, 24, "putty_dark") + k.disc(.100, "oxblood", 20, .012).face("top") + k.ring(k.box(.030, .035, .034, .006, 1, "putty_dark").at(0, -.155, .015), 3, "z", 30)
        h.add(ear.stand("front").rot(x=-12, y=s * 24, z=s * 22).at(s * .245, -.33, 1.045))
    for name, s in (("eye_L", 1), ("eye_R", -1)):
        at = (s * .178, -.735, .752)
        eye = k.sphere(.070, 16, 10, "led_red") + k.dome(.026, .012, 10, 3, "black_glass", False).stand("front").at(-s * .006, -.066, .0) + k.torus(.070, .013, 16, 6, "graphite").rx(82).at(0, -.010, 0)
        lid = k.box(.17, .12, .034, .010, 1, "graphite").rot(x=14, y=-s * 17).at(-s * .004, -.018, .060)
        m.part(name, at, "head", pose=HEAD).add((eye + lid).rz(s * 26).at(*at))
    j = m.part("jaw", HEAD((0, -.60, .575)), "head")
    jaw = k.hull([(-.13, -.58, .575), (.13, -.58, .575), (-.070, -.92, .555), (.070, -.92, .555), (-.10, -.60, .515), (.10, -.60, .515), (-.055, -.90, .515), (.055, -.90, .515)], .014, 2, "putty_dark").rot(x=12, about=(0, -.60, .575)) + k.box(.075, .028, .075, .010, 1, "yellowed").at(0, -.895, .515)
    j.add(jaw.rot(3, -4, 10, about=(0, -.40, .74)))


def _paw(at, s=1, claws=4):
    """Pink once. Feeder feet, claws from a stripped ribbon connector."""
    g = k.box(.13, .15, .055, .022, 2, "orange").at(0, -.03, .030)
    for i in range(claws):
        x = (i - (claws - 1) / 2) * .036
        g += k.capsule(.017, .095, 7, 3, "orange").rx(80).at(x, -.075, .024) + k.box(.010, .050, .012, 0, 1, "gold_pin", taper=(.5, 1)).rx(18).at(x, -.180, .016)
    return g.scale(s).at(*at)


def _arms(m):
    for name, s, foot in (("arm_L", 1, (.33, -.62, 0)), ("arm_R", -1, (-.30, -.50, 0))):
        sh, el = (s * .28, -.24, .52), (s * .40, -.22, .26)
        g = k.limb([sh, el, (foot[0], foot[1] + .06, .06)], .046, .74, "graphite", "graphite", "brass", first=True) + _paw(foot, .95)
        m.part(name, sh, "body").add(g)


def _legs(m):
    for name, s in (("leg_L", 1), ("leg_R", -1)):
        hip = (s * .47, .44, .56)
        haunch = k.sphere(.285, 22, 14, "putty_dark").scale(.52, 1.05, 1.06).at(s * .47, .42, .47) + k.bolt(.045, .03, "brass").face("left" if s > 0 else "right").at(s * .615, .42, .50)
        g = haunch + k.segment((s * .50, .56, .27), (s * .52, .46, .05), .045, .040, "graphite") + _paw((s * .53, .34, 0), 1.35)
        m.part(name, hip).add(floor(g, 0))


def _tail(m):
    """A cord with a round plug and something to say."""
    pts = [(0, .84, .56), (.06, 1.02, .34), (.20, 1.16, .10), (.52, 1.12, .035), (.80, .88, .06), (.90, .72, .34), (.80, .74, .70), (.70, .66, 1.00), (.78, .48, 1.22)]
    line = k.curve_pts(pts, 4)
    cut = 14
    t1 = m.part("tail_1", tuple(line[0]), "body")
    t1.add(k.tube([tuple(p) for p in line[:cut + 1]], .032, 8, "graphite", 0), k.Geo.join(k.torus(.055 - i * .004, .014, 12, 5, "rubber").aim(tuple(line[i + 1] - line[i]), 0).at(*line[i]) for i in range(4)))
    t2 = m.part("tail_2", tuple(line[cut]), "tail_1")
    e, d = line[-1], line[-1] - line[-3]
    plug = k.cyl(.034, .09, .012, 12, "rubber", r2=.048) + k.cyl(.068, .15, .016, 18, "graphite").at(0, 0, .08) + k.ringcyl(.056, .048, .080, .003, 18, "steel").at(0, 0, .225)
    plug += k.cyl(.047, .012, .002, 14, "putty_dark").at(0, 0, .225) + k.Geo.join(k.cyl(.0065, .055, .002, 6, "gold_pin").at(.028 * math.cos(a), .028 * math.sin(a), .235) for a in [math.tau * i / 6 for i in range(6)])
    t2.add(k.tube([tuple(p) for p in line[cut:]], .030, 8, "graphite", 0), plug.aim(tuple(d), 0).at(*e))
