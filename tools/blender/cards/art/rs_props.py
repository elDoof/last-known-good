"""Props shared by the REDLINE and SPOOL card scenes. No scenes in here.

Everything follows the kit conventions: Z up, front is -Y. Props named "standing" grow up from z=0.
"""
import math
import random

from cardkit import k
from mathutils import Matrix, Vector


def toward(az, dist):
    """Offset of `dist` from the subject towards a camera at azimuth `az`."""
    a = math.radians(az)
    return math.sin(a) * dist, -math.cos(a) * dist, 0


def _curve(p, c, q, n=7):
    """Quadratic curve from p towards q, without its last point."""
    return [tuple((1 - t) ** 2 * p[i] + 2 * t * (1 - t) * c[i] + t * t * q[i] for i in (0, 1)) for t in (j / n for j in range(n))]


def fire_outline(w, h, seed=0, licks=True):
    """Comic flame outline, base at the origin, three licks. The seed flips it and moves the tips."""
    rng = random.Random(seed)
    tip, left, right = (rng.uniform(-.06, .10), 1.0), (-.40, rng.uniform(.66, .84)), (.37, rng.uniform(.54, .72))
    steps = [((0, 0), (.38, 0), (.45, .26)), ((.45, .26), (.52, .44), right), (right, (.30, .50), (.21, .46)), ((.21, .46), (.26, .74), tip),
             (tip, (-.06, .74), (-.17, .52)), ((-.17, .52), (-.24, .66), left), (left, (-.58, .50), (-.46, .26)), ((-.46, .26), (-.38, 0), (0, 0))]
    if not licks:
        steps = [((0, 0), (.44, 0), (.40, .32)), ((.40, .32), (.34, .62), tip), (tip, (-.10, .70), (-.36, .42)), ((-.36, .42), (-.52, 0), (0, 0))]
    side = -1 if seed % 2 else 1
    return [(x * w * side, z * h) for step in steps for x, z in _curve(*step)]


def flame(r=.1, h=.4, seed=0, az=0, mat="orange"):
    """Standing flame of belly radius r with a white-hot heart. It faces a camera at azimuth az."""
    d = r * .5
    g = k.slab(fire_outline(r * 2.3, h, seed), d, r * .06, mat=mat).at(0, d / 2, 0)
    g += k.slab(fire_outline(r * 1.25, h * .54, seed + 2, False), d * .5, r * .04, mat="led_amber", back=False).at(0, -d * .4, h * .05)
    return g.rz(az)


def fire(w, r=.1, h=.4, n=5, seed=0, az=0):
    """A row of flames along X, tallest in the middle."""
    rng, out = random.Random(seed), []
    for i in range(n):
        u = (i / max(n - 1, 1) - .5) * 2
        size = (1 - .45 * abs(u)) * rng.uniform(.82, 1.12)
        out.append(flame(r * size, h * size, seed + i, az).at(u * w / 2, (-1) ** i * r * .4, 0))
    return k.Geo.join(out)


def jet(r, l, direction, at, seed=0, az=0, el=5):
    """A flame blown along a direction, turned to show its flat side to the camera."""
    a, e = math.radians(az), math.radians(el)
    up = Vector(direction).normalized()
    cam = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    front = (cam - up * cam.dot(up)).normalized()
    turn = Matrix((front.cross(up) * -1, -front, up)).transposed()
    return flame(r, l, seed).xf(turn.to_4x4()).at(*at)


def smoke(path, r0=.06, r1=.2, n=10, seed=1, mat="bone", spread=.5, res=None):
    """Cartoon smoke: puffs along a path, growing from r0 to r1."""
    rng, balls = random.Random(seed), []
    pts = k.curve_pts(path, 8)
    for i in range(n):
        t = i / max(n - 1, 1)
        r = r0 + (r1 - r0) * t
        p = pts[round(t * (len(pts) - 1))]
        for _ in range(3):
            off = [rng.uniform(-1, 1) * r * spread for _ in range(3)]
            balls.append((tuple(float(p[j]) + off[j] for j in range(3)), r * rng.uniform(.7, 1.05)))
    return k.blob(balls, res or max(r0 * .3, .012), mat, 3)


def bolt(h=.6, w=.3, d=.06, mat="yellowed"):
    """Comic lightning bolt facing -Y, point at the origin, growing up."""
    pts = [(0, 0), (.62, .56), (.30, .56), (.66, 1), (.14, 1), (-.16, .44), (.16, .44)]
    return k.slab([(x * w, z * h) for x, z in pts], d, min(d * .2, .01), mat=mat).at(0, d / 2, 0)


def streak(a, b, r=.012, mat="paper"):
    """Speed line: thick at a, vanishing at b."""
    d = [b[i] - a[i] for i in range(3)]
    return k.cyl(r, math.dist(a, b), 0, 8, mat, r * .08).aim(d).at(*a)


def shards(centre, reach, n=9, size=.07, seed=2, mat="graphite", squash=1.0, inner=.55):
    """Broken bits flying outwards from a centre."""
    rng, out = random.Random(seed), []
    for _ in range(n):
        s = size * rng.uniform(.6, 1.4)
        a, b, d = rng.uniform(0, 2 * math.pi), rng.uniform(-.3, 1.2), reach * rng.uniform(inner, 1)
        bit = k.hull([(0, 0, 0), (s, s * .1, s * .2), (s * .2, s * .7, s * .1), (s * .4, s * .3, s * .8)], s * .05, 1, mat)
        bit = bit.rot(rng.uniform(0, 360), rng.uniform(0, 360), rng.uniform(0, 360))
        out.append(bit.at(centre[0] + math.cos(a) * math.cos(b) * d, centre[1] + math.sin(a) * math.cos(b) * d * squash,
                          centre[2] + math.sin(b) * d))
    return k.Geo.join(out)


def cpu(w=.6, title="LKG 98", lid="steel", pins=9):
    """Processor lying flat: green carrier, metal lid, pins down to z=0."""
    t, p = w * .07, w * .10
    g = k.box(w, w, t, .008, 2, "pcb_green").at(0, 0, p + t / 2)
    g += k.box(w * .72, w * .72, w * .09, w * .025, 3, lid).at(0, 0, p + t + w * .04)
    if title:
        g += k.print_text(title, w * .13).face("top").at(0, w * .08, p + t + w * .085)
        g += k.print_text("CONFIDENTIAL", w * .055).face("top").at(0, -w * .08, p + t + w * .085)
    g += k.poly([(-w * .48, -w * .48), (-w * .38, -w * .48), (-w * .48, -w * .38)], "gold_pin").face("top").at(0, 0, p + t)
    pin = k.cyl(w * .014, p, 0, 6, "gold_pin")
    step = w * .9 / (pins - 1)
    return g + k.Geo.join(pin.at((i - (pins - 1) / 2) * step, (j - (pins - 1) / 2) * step, 0) for i in range(pins) for j in range(pins)
                          if min(i, j, pins - 1 - i, pins - 1 - j) < 2)


def socket(w=.75, mat="bone"):
    """Processor socket lying flat, with its lever down one side."""
    g = k.box(w, w, w * .1, .012, 2, mat).at(0, 0, w * .05)
    g += k.quad(w * .82, w * .82, "graphite").face("top").at(0, 0, w * .1)
    dot = k.disc(w * .018, "gold_pin", 6, .002)
    n, step = 9, w * .085
    return g + k.Geo.join(dot.at((i - (n - 1) / 2) * step, 0, (j - (n - 1) / 2) * step) for i in range(n) for j in range(n)).face("top").at(0, 0, w * .1)


def book(w=.18, d=.5, h=.7, mat="oxblood", title=None, bands=2, page="paper"):
    """Closed hardback standing on z=0, spine facing -Y."""
    t = max(w * .09, .012)
    g = k.box(w - t * 2, d * .94, h * .94, .006, 1, page).at(0, d * .01, h / 2)
    for s in (1, -1):
        g += k.box(t, d, h, t * .35, 2, mat).at(s * (w - t) / 2, 0, h / 2)
    g += k.box(w, t * 1.6, h, t * .7, 3, mat).at(0, -d / 2 + t * .4, h / 2)
    y = -d / 2 - t * .4
    for i in range(bands):
        g += k.box(w * 1.03, t * .9, h * .025, t * .3, 1, "brass").at(0, y + t * .2, h * (.14 if i == 0 else .86))
    g += k.quad(w * .7, h * .3, "label", 0, h * .6, .002).at(0, y, 0)
    if title:
        g += k.print_text(title, min(w * .6, h * .3 * 1.5 / len(title)), lift=.004).ry(-90).at(0, y, h * .6)
    return g


def cart(w=.10, d=.42, h=.46, mat="graphite", spine="label", mark="oxblood"):
    """Tape cartridge standing on z=0, spine label to the front."""
    g = k.box(w, d, h, w * .1, 2, mat).at(0, 0, h / 2)
    g += k.quad(w * .74, h * .66, spine, 0, h * .54, .002).at(0, -d / 2, 0) + k.quad(w * .74, h * .12, mark, 0, h * .76, .004).at(0, -d / 2, 0)
    g += k.Geo.join(k.quad(w * .5, h * .02, "graphite", 0, h * (.56 - i * .06), .004) for i in range(4)).at(0, -d / 2, 0)
    side = k.slab(k.rect2(d * .7, h * .6, .02, 2), .006, .002, mat="putty_dark", back=False) + k.disc(h * .13, "steel", 14, .008)
    return g + side.face("left").at(w / 2, 0, h * .5) + side.face("right").at(-w / 2, 0, h * .5)


def cassette(w=1.0, mat="putty", title="SIDE A", ink="oxblood"):
    """Compact cassette facing -Y, centred. Hubs sit at x = -+w*.21, z = w*.02."""
    h, d, y = w * .64, w * .12, -w * .06
    hubs = [k.circle2(w * .062, 18, s * w * .21, w * .02) for s in (-1, 1)]
    g = k.slab(k.rect2(w, h, w * .035, 3), d, w * .012, hubs, mat=mat).at(0, d / 2, 0)
    g += k.slab(k.rect2(w * .88, h * .68, w * .02, 2, cz=h * .08), .006, .002, hubs, 1, "label", False).at(0, y, 0)
    g += k.quad(w * .88, h * .13, ink, 0, h * .335, .009).at(0, y, 0)
    if title:
        g += k.print_text(title, w * .07, lift=.009).at(0, y, h * .21)
    g += k.slab(k.rect2(w * .26, h * .2, w * .01, 2, cz=w * .02), .008, .002, mat="black_glass", back=False).at(0, y, 0)
    g += k.slab([(-w * .34, -h / 2), (w * .34, -h / 2), (w * .29, -h * .3), (-w * .29, -h * .3)], w * .025, w * .008, mat=mat, back=False).at(0, y, 0)
    for s in (-1, 1):
        ring = k.ringcyl(w * .058, w * .036, d * .8, .003, 18, "bone").stand("front") + \
            k.ring(k.box(w * .014, d * .8, w * .02, .002, 1, "bone").at(0, -d * .4, w * .034), 6, "y")
        g += ring.at(s * w * .21, d * .4, w * .02)
    return g + k.screws(w * .93, h * .9, w * .018).at(0, y, 0)


def pencil(l=1.0, r=.04, mat="yellowed"):
    """Standing pencil, point at z=0."""
    g = k.cyl(r * .22, r * 2.6, 0, 6, "bone", r).at(0, 0, r * .6) + k.cyl(.002, r * .8, 0, 6, "graphite", r * .26)
    g += k.cyl(r, l - r * 6, .002, 6, mat).at(0, 0, r * 3.2)
    return g + k.cyl(r * 1.06, r * 1.4, .004, 12, "brass").at(0, 0, l - r * 2.8) + k.cyl(r, r * 1.6, r * .3, 12, "oxblood").at(0, 0, l - r * 1.5)


def legs(hips, feet, r=.03, mat="graphite", shoe=None, shoe_len=.2, knee=.12):
    """Two running legs. hips and feet are pairs of points; the knee bends towards -Y (or +X, see knee)."""
    g = k.Geo()
    for hip, foot in zip(hips, feet):
        mid = tuple((hip[i] + foot[i]) / 2 for i in range(3))
        bend = (mid[0] + knee, mid[1], mid[2] + abs(knee) * .3)
        g += k.limb([hip, bend, foot], r, .9, mat, mat, "steel")
        if shoe:
            g += k.foot(shoe_len * .55, shoe_len, shoe_len * .42, shoe).rz(90 if knee > 0 else -90).at(foot[0], foot[1], foot[2] - shoe_len * .3)
    return g


def ball_paper(r=.1, seed=0, mat="paper"):
    """Crumpled sheet."""
    rng = random.Random(seed)
    pts = []
    for _ in range(26):
        a, z = rng.uniform(0, 2 * math.pi), rng.uniform(-1, 1)
        q = math.sqrt(1 - z * z) * r * rng.uniform(.8, 1.08)
        pts.append((math.cos(a) * q, math.sin(a) * q, z * r))
    return k.hull(pts, r * .03, 1, mat)


def sheet(w=.5, h=.7, mat="paper", title=None, rows=5, ink="graphite", size=None, t=.008, seed=0):
    """Printed sheet facing -Y, centred: a heading and rows of small print."""
    g = k.slab(k.rect2(w, h, w * .015, 1), t, 0, mat=mat).at(0, t / 2, 0)
    rng, top = random.Random(seed), h * .5
    if title:
        size = size or min(h * .2, w * 1.4 / len(title))
        g += k.print_text(title, size, ink, lift=.003).at(0, -t / 2, top - size * .95)
        top -= size * 1.7
    step = (top + h * .44) / max(rows, 1)
    lines = [k.quad(w * q, step * .34, ink, -w * .4 + w * q / 2, top - step * (i + .5), .003) for i, q in enumerate(rng.uniform(.5, .8) for _ in range(rows))]
    return g + k.Geo.join(lines).at(0, -t / 2, 0)


def bendable(w, h, mat="paper", t=.012, cuts=4):
    """Blank page facing -Y with its front at y=0, gridded so that it can be warped. Bevelled slabs do not subdivide."""
    return k.box(w, t, h, .001, 1, mat).at(0, t / 2, 0).subdivide(cuts)


def turn_arrow(r=.5, start=20, sweep=230, thick=.05, mat="bone", d=.05):
    """Flat curved arrow facing -Y, centred. It runs clockwise for the viewer when sweep is negative."""
    n, side = 26, 1 if sweep > 0 else -1
    a = [math.radians(start + sweep * i / n) for i in range(n + 1)]
    ring = [((r + thick) * math.cos(t), (r + thick) * math.sin(t)) for t in a] + [((r - thick) * math.cos(t), (r - thick) * math.sin(t)) for t in reversed(a)]
    e = a[-1]
    tip = e + side * thick * 5.2 / r
    head = [((r + thick * 2.4) * math.cos(e), (r + thick * 2.4) * math.sin(e)), (r * math.cos(tip), r * math.sin(tip)), ((r - thick * 2.4) * math.cos(e), (r - thick * 2.4) * math.sin(e))]
    return k.slab(ring, d, .006, mat=mat) + k.slab(head, d, .006, mat=mat)
