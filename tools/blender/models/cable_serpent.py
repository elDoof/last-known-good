"""Cable Serpent: what the drawer has been doing since you closed it. SCSI at the front, regret at the back."""
import math

from mathutils import Vector

import kit as k
from models._mj import floor

SHOT = dict(az=26, el=9)
HEAD = k.Pose(x=8, y=-6, z=16, about=(0, -.18, 1.42))
SKINS = ("graphite", "putty_dark", "oxblood", "graphite", "teal", "yellowed", "graphite")


def build():
    m = k.Model("cable_serpent", "enemy")
    m.part("body", (0, .10, .25)).add(_coils(), _neck(), _tie())
    m.part("tail_hood", (0, .02, 1.18), "body").add(_hood())
    _head(m)
    _tail(m)
    m.marker("fx_cast", (.1, -.75, 1.45))
    m.marker("fx_hit", (0, -.3, .9))
    return m


def _braid(pts, r, strands=5, wire=.044, twist=9.0, phase=0.0, sub=6, seg=6, taper=1.0):
    """Several cables laid round one another along a path."""
    path = k.curve_pts(pts, sub)
    n, out, nrm = len(path), [], None
    frames = []
    for i, p in enumerate(path):
        d = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        nrm = (d.orthogonal() if nrm is None else nrm - d * nrm.dot(d)).normalized()
        frames.append((p, nrm, d.cross(nrm)))
    for s in range(strands):
        line = []
        for i, (p, a, b) in enumerate(frames):
            t = math.tau * (s / strands + twist * i / n / 10) + phase
            q = r * (1 - (1 - taper) * i / n)
            line.append(Vector(p) + (a * math.cos(t) + b * math.sin(t)) * q)
        out.append(k.tube([tuple(v) for v in line], wire, seg, SKINS[(s + int(phase)) % len(SKINS)], 0, size=lambda f: (1 - (1 - taper) * f, 1 - (1 - taper) * f)))
    return k.Geo.join(out)


def _ring_pts(r, z, a0, a1, n, squash=.86, dz=0.0):
    return [(r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), .12 + r * squash * math.sin(math.radians(a0 + (a1 - a0) * i / n)), z + dz * i / n) for i in range(n + 1)]


def _coils():
    """Three turns, which is two more than anybody coiled it."""
    g = _braid(_ring_pts(.60, .125, 60, 60 + 385, 13), .072, 5, .054, 34, 0, 3) + _braid(_ring_pts(.50, .335, 80, 80 + 385, 12), .070, 5, .052, 30, 2, 3)
    # odds and ends that came with it
    g += k.cable((.50, -.36, .30), (.80, -.62, .03), .016, a_dir=(.10, -.16, .10), b_dir=(-.10, .06, .02), mat="teal", seg=6) + k.plug(.030, .10).rx(-90).rz(48).at(.874, -.687, .031)
    g += k.cable((-.42, -.36, .40), (-.80, -.50, .03), .014, a_dir=(-.10, -.18, .12), b_dir=(.12, .02, .02), mat="yellowed", seg=6) + k.usb(.95).face("right").at(-.80, -.50, .035)
    return floor(g, .002) + k.label(.21, .13, "MISC.", bar="orange", lines=1, seed=4).rot(x=-14, z=8).at(-.10, -.545, .345)


def _neck():
    """The top turn: up out of the middle, once round, and then it stands."""
    turn = _ring_pts(.385, .535, 150, 420, 9)
    rise = [(.04, .46, .63), (-.10, .36, .78), (-.14, .20, .95), (-.08, .06, 1.12), (0, .02, 1.30), (0, -.08, 1.44)]
    return _braid([(.09, .17, .30), (0, .33, .43)] + turn + rise, .066, 5, .050, 46, 4, 4, taper=.88)


def _tie():
    """The cable tie that was supposed to prevent this."""
    ring = k.torus(.128, .016, 18, 6, "bone").scale(1, 1, 1.6) + k.box(.05, .05, .055, .01, 1, "bone").at(0, -.140, 0) + k.box(.022, .15, .008, .002, 1, "bone").rx(22).at(0, -.22, -.03)
    return ring.aim((-.05, .25, 1), 0).at(-.085, .075, 1.09)


def _hood():
    """Ribbon cable spreads very naturally into a cobra."""
    g = k.Geo()
    for s in (-1, 1):
        pts = [(s * .055, .06, 1.52), (s * .30, .055, 1.55), (s * .43, .075, 1.36), (s * .40, .09, 1.10), (s * .24, .10, .92), (s * .055, .12, .82)]
        for j, (q, c) in enumerate(((1.0, "ribbon"), (.70, "ribbon"), (.42, "ribbon"))):
            path = [(x * q, y + j * .012, 1.19 + (z - 1.19) * (.30 + .70 * q)) for x, y, z in pts]
            g += k.ribbon(path, .155, 7, (0, -1, 0), c, "oxblood" if j == 0 else "teal", 3, .012)
    spine = k.pcb(.17, .56, .014, "pcb_green", seed=6, traces=6, parts=3, back=True).rx(3).at(0, .035, 1.17)
    return g + spine


def _head(m):
    """A 50-pin connector that has learned to look at people."""
    h = m.part("head", (0, -.06, 1.44), "body", pose=HEAD)
    z = 1.52
    skull = k.hull([(-.20, .06, z - .06), (.20, .06, z - .06), (-.27, -.24, z - .075), (.27, -.24, z - .075), (-.18, .05, z + .10), (.18, .05, z + .10), (-.25, -.26, z + .055), (.25, -.26, z + .055), (-.17, -.08, z + .155), (.17, -.08, z + .155)], .022, 3, "putty")
    skull += k.row(k.quad(.022, .16, "graphite").face("top"), 5, (.052, 0, 0)).rot(x=-19).at(0, -.165, z + .118) + k.print_text("ID 6", .050, "graphite").at(0, -.268, z - .008)
    h.add(skull, k.cyl(.135, .10, .02, 16, "rubber").stand("back").at(0, .02, z))
    # upper mating face, gold teeth
    snout = k.slab(k.dshape2(.50, .115, .025, .10), .085, .008, mat="steel", back=False).at(0, -.255, z - .040) + k.quad(.42, .062, "graphite", 0, 0, .0862).at(0, -.255, z - .040)
    snout += k.Geo.join(k.box(.014, .050, .026, 0, 1, "gold_pin").at((i - 6) * .031, -.360, z - .040 + dz) for i in range(13) for dz in (-.015, .015))
    h.add(snout)
    for name, s in (("eye_L", 1), ("eye_R", -1)):
        at = (s * .185, -.215, z + .098)
        eye = k.sphere(.062, 16, 10, "led_red") + k.torus(.062, .014, 16, 6, "graphite").rx(78).at(0, -.012, 0) + k.slab([(-.010, -.045), (.010, -.045), (.010, .045), (-.010, .045)], .006, 0, mat="black_glass", back=False).at(0, -.059, 0)
        lid = k.box(.16, .13, .030, .010, 1, "graphite").rot(x=12, y=s * -20).at(-s * .004, -.020, .052)
        m.part(name, at, "head", pose=HEAD).add((eye + lid).rz(s * 16).at(*at))
    _jaw(m, z)


def _jaw(m, z):
    piv = (0, -.05, z - .075)
    j = m.part("jaw", HEAD(piv), "head")
    g = k.hull([(-.19, .03, -.015), (.19, .03, -.015), (-.235, -.22, -.015), (.235, -.22, -.015), (-.15, .01, -.085), (.15, .01, -.085), (-.19, -.20, -.075), (.19, -.20, -.075)], .016, 2, "putty_dark")
    g += k.slab(k.dshape2(.45, .070, .018, -.08), .10, .006, mat="steel", back=False).at(0, -.20, -.045) + k.row(k.box(.014, .05, .020, 0, 1, "gold_pin"), 12, (.031, 0, 0)).at(0, -.315, -.040)
    g += k.quad(.34, .20, "oxblood").face("top").at(0, -.10, -.002)
    # bail clips for fangs
    fang = k.tube([(0, 0, 0), (.020, -.055, .035), (.016, -.085, .115), (-.004, -.075, .185)], .013, 6, "steel", 4) + k.box(.034, .05, .05, .008, 1, "dark_steel")
    g += fang.at(.205, -.235, -.030).both()
    # forked, stripped, live
    tongue = k.tube([(0, -.08, .006), (0, -.26, .030), (.012, -.40, .010), (.02, -.50, .030)], .012, 6, "graphite", 4)
    tongue += k.tube([(.02, -.50, .030), (.055, -.57, .055), (.065, -.64, .100)], .0075, 5, "copper", 3) + k.tube([(.02, -.50, .030), (-.005, -.58, .030), (-.03, -.64, .055)], .0075, 5, "copper", 3)
    j.add((g + tongue).rx(24).at(*piv).rot(8, -6, 16, about=(0, -.18, 1.42)))


def _tail(m):
    """Terminated. In the technical sense."""
    root = (.55, .32, .16)
    t = m.part("tail_1", root, "body")
    pts = [root, (.80, .42, .12), (1.02, .22, .11), (1.06, -.04, .22), (1.00, -.12, .48), (1.06, -.06, .70)]
    end = k.box(.24, .085, .13, .025, 2, "putty").at(0, 0, .09) + k.box(.20, .055, .07, .012, 1, "steel").at(0, 0, .185) + k.box(.165, .030, .012, 0, 1, "graphite").at(0, 0, .218)
    end += k.led(.018, "led_green").at(.07, -.043, .10) + k.print_text("TERM", .040, "graphite").at(-.025, -.0435, .10) + k.cyl(.045, .05, .012, 12, "rubber").at(0, 0, -.01)
    t.add(floor(_braid(pts, .050, 4, .042, 18, 3, 4, 6, .62), .002), end.rot(x=4, y=6, z=24).at(1.06, -.06, .70))
