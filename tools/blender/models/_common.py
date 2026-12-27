"""Shapes shared by the Dead Internet, Mainframe and secret creatures: cloth, chain, cards, arms, page tiles."""
import math
import random

import numpy as np

import kit as k


# ---------------------------------------------------------------- cloth
def cloth(rings, folds=8, seg=56, mat="cloth_dark", hem=0.0, phase=0.0, lift=.35):
    """Draped, pleated tube with an open, turned-in hem.

    rings: [(z, rx, ry, fold_amp[, cx, cy]), ...] from the hem upwards. hem waves the lower edge.
    lift: how far the lining runs back up inside, as a fraction of the height.
    """
    full = [tuple(r) + (0, 0) if len(r) == 4 else tuple(r) for r in rings]
    z0, z1, first = full[0][0], full[-1][0], full[0]
    inside = _between(full, z0 + (z1 - z0) * lift)
    lining = [(inside[0], inside[1] * .86, inside[2] * .86, *inside[3:]), (z0, first[1] * .955, first[2] * .955, *first[3:])]
    secs = [([(math.cos(a) * rx * w, math.sin(a) * ry * w) for a, w in _pleats(seg, folds, amp, phase)], (cx, cy, z))
            for z, rx, ry, amp, cx, cy in lining + full]
    g = k.loft(secs, mat, sharp=85)
    if not hem:
        return g

    def wave(co):
        t = np.clip((z1 - co[:, 2]) / (z1 - z0), 0, 1) ** 3
        a = np.arctan2(co[:, 1], co[:, 0])
        dz = hem * (.5 + .5 * np.sin(a * 3 + phase * 1.7 + 1)) * (.6 + .4 * np.sin(a * 7 + phase))
        return np.stack([co[:, 0], co[:, 1], co[:, 2] + dz * t], 1)
    return g.warp(wave)


def paint(geo, mat, test):
    """Repaint faces whose centre passes test(x, y, z): hem bands, stripes, worn patches."""
    from dataclasses import replace
    return k.Geo(replace(p, mats=tuple(mat if test(*p.co[list(f)].mean(0)) else old for f, old in zip(p.faces, p.mats))) for p in geo.pieces)


def sleeve(path, r0, r1, drop=.25, mat="cloth_dark", seg=16):
    """Wide sleeve hanging from an arm: round on top, cloth sagging below. Opens at the wrist."""
    prof = [(math.cos(math.tau * i / seg), math.sin(math.tau * i / seg)) for i in range(seg)]
    prof = [(x * (1 if z > 0 else 1 + .1 * z), z if z > 0 else z * 1.7) for x, z in prof]
    pts = k.curve_pts(path, 4)
    pts = pts + [pts[-1] + (pts[-2] - pts[-1]) * .5]
    n = len(pts) - 2

    def size(f):
        i = round(f * (n + 1))
        s = r0 + (r1 - r0) * min(i, n) / n
        s = s * .72 if i > n else s
        return s, s * (1 + drop * min(i, n) / n * 2)
    return k.sweep(prof, pts, mat, up=(0, 0, 1), size=size, sharp=85)


def _between(rings, z):
    for a, b in zip(rings, rings[1:]):
        if a[0] <= z <= b[0]:
            f = (z - a[0]) / max(b[0] - a[0], 1e-6)
            return tuple(p + (q - p) * f for p, q in zip(a, b))
    return rings[-1]


def _pleats(seg, folds, amp, phase):
    for i in range(seg):
        a = math.tau * i / seg
        yield a, 1 + amp * (.68 * math.sin(folds * a + phase) + .32 * math.sin((folds * 2 - 3) * a + phase * 2.3))


# ---------------------------------------------------------------- chain
def link(l=.26, w=.17, r=.032, mat="steel", n=6, seg=8):
    """One oval chain link standing on Z, flat side facing the viewer, centred on the origin."""
    R, a = w / 2 - r, l / 2 - w / 2
    pts = [(R * math.cos(math.pi * i / n), 0, a + R * math.sin(math.pi * i / n)) for i in range(n + 1)]
    pts += [(-x, 0, -z) for x, _, z in pts]
    return k.tube(pts, r, seg, mat, 0, closed=True)


def chain(path, l=.26, w=.17, r=.032, mats=("steel",), roll=0.0, n=6, seg=8):
    """Interlocked links along a path of points. Colours cycle through mats."""
    pts, pitch = [np.array(p, float) for p in k.curve_pts(path, 10)], l - r * 2.15
    d = [0.0]
    for a, b in zip(pts, pts[1:]):
        d.append(d[-1] + float(np.linalg.norm(b - a)))

    def on(s):
        i = max(0, min(len(pts) - 2, int(np.searchsorted(d, s)) - 1))
        f = (s - d[i]) / max(d[i + 1] - d[i], 1e-9)
        return pts[i] + (pts[i + 1] - pts[i]) * f
    out = []
    for i in range(max(1, int(d[-1] // pitch))):
        p, q = on(i * pitch), on((i + 1) * pitch)
        out.append(link(l, w, r, mats[i % len(mats)], n, seg).aim(tuple(q - p), roll + 90 * (i % 2)).at(*((p + q) / 2)))
    return k.Geo.join(out)


# ---------------------------------------------------------------- limbs
def arm(points, side, r=.05, pose="open", size=.16, hand="bone", palm="graphite", mat="graphite", cap="steel", aim=None, roll=0.0,
        style="tube", taper=.85, fingers=3, joint="graphite", axis="x"):
    """Jointed arm with a glove. side +1 is the creature's left. aim turns the fingers (default: along the forearm)."""
    a, b = np.array(points[-2], float), np.array(points[-1], float)
    g = k.hand(size, pose, hand, palm, fingers)
    g = g.mirror() if side > 0 else g
    turn = g.rz(roll).aim(tuple(aim if aim is not None else b - a))
    return k.limb(points, r, taper, mat, joint, cap, style, axis) + turn.at(*points[-1])


# ---------------------------------------------------------------- printed things
def punch_card(w=.34, h=.16, seed=0, mat="card_stock", rows=5, cols=14, title=None, t=.004, ink="black_glass", dens=.26):
    """Punched card facing -Y, centred, one corner cut."""
    rng, c = random.Random(seed), h * .16
    g = k.slab([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2 + c, h / 2), (-w / 2, h / 2 - c)], t, 0, mat=mat)
    for i in range(cols):
        for j in range(rows):
            if rng.random() < dens:
                g += k.quad(w * .028, h * .10, ink, -w * .43 + i * w * .86 / (cols - 1), -h * .36 + j * h * .62 / (rows - 1), t + .0008)
    return g + (k.print_text(title, h * .15, "graphite", "mono").at(0, -t, h * .40) if title else k.Geo())


def page(w=.6, h=.45, bar="lavender", title=None, d=.05, mat="putty", back=True, fill=None, buttons=True):
    """A little browser page: moulded frame, title bar, three buttons. Front face at y=-d."""
    bh = min(h * .17, .16)
    g = k.slab(k.rect2(w, h, min(w, h) * .05, 3), d, min(d * .35, .014), mat=mat, back=back)
    g += k.slab(k.rect2(w * .95, bh, bh * .12, 2, 0, h / 2 - bh * .72), .005, .0015, mat=bar, back=False).at(0, -d, 0)
    if title:
        g += k.print_text(title, bh * .62, "paper", align="LEFT").at(-w * .455, -d - .005, h / 2 - bh * .74)
    if buttons:
        for i in range(3):
            g += k.slab(k.rect2(bh * .5, bh * .5, bh * .06, 1), .006, .002, mat="putty", back=False).at(w * .44 - i * bh * .62, -d - .005, h / 2 - bh * .72)
    if fill:
        g += k.quad(w * .92, h - bh * 1.55 - w * .02, fill, 0, -bh * .62, d + .0012)
    return g


def eye_slot(w=.16, h=.05, mat="led_amber", rim="graphite", depth=.03):
    """Horizontal lamp eye in a moulded socket, facing -Y."""
    g = k.slab(k.rect2(w * 1.35, h * 2.0, h * .5, 3), depth, depth * .3, [k.rect2(w * 1.04, h * 1.16, h * .4, 3)], 1, rim, False)
    return g + k.slab(k.rect2(w, h, h * .42, 3), depth * .5, .003, mat=mat, back=False)


def lamps(nx, nz, dx, dz, r=.012, mats=("led_red", "oxblood", "oxblood", "graphite"), seed=0, n=6):
    """Field of small blinkenlights facing -Y, centred. Flat discs, cheap enough for whole walls."""
    rng = random.Random(seed)
    return k.Geo.join(k.disc(r, rng.choice(mats), n, .002).at((i - (nx - 1) / 2) * dx, 0, (j - (nz - 1) / 2) * dz)
                      for i in range(nx) for j in range(nz))


# ---------------------------------------------------------------- shared props
def wrap(geo, r):
    """Bend flat work facing -Y round an upright cylinder of radius r centred on the Z axis."""
    def fn(co):
        a, rad = co[:, 0] / r, r - co[:, 1]
        return np.stack([rad * np.sin(a), -rad * np.cos(a), co[:, 2]], 1)
    return geo.warp(fn)


def strip(xs, low, high, depth=.02, mat="black_glass"):
    """Panel between two curves low(x) and high(x), split along X so it can be wrapped. Facing -Y, back on y=0."""
    from kitlib.geo import Piece
    n, co, faces = len(xs), [], []
    for x in xs:
        a, b = low(x), high(x)
        co += [(x, 0, a), (x, -depth, a), (x, -depth, b), (x, 0, b)]
    for i in range(n - 1):
        p, q = i * 4, i * 4 + 4
        faces += [(p, q, q + 1, p + 1), (p + 1, q + 1, q + 2, p + 2), (p + 2, q + 2, q + 3, p + 3)]
    faces += [(0, 1, 2, 3), tuple(reversed([4 * n - 4 + j for j in range(4)]))]
    return k.Geo([Piece(np.array(co, float), tuple(faces), (mat,) * len(faces), (False,) * len(faces), None, "strip", "", 40)])


def spread(lo, hi, n):
    return [lo + (hi - lo) * i / (n - 1) for i in range(n)]


def picture(w, h, kind="wow", seed=0):
    """What a thumbnail shows, as flat print on y=0. kinds: wow arrow card text versus."""
    rng, L = random.Random(seed), .0016
    bg = rng.choice(("teal", "yellowed", "lavender", "sepia", "oxblood"))
    g = k.quad(w, h, bg, lift=L)
    if kind == "wow":
        rays = [k.poly([(0, 0), (w * .8 * math.cos(a - .13), w * .8 * math.sin(a - .13)), (w * .8 * math.cos(a + .13), w * .8 * math.sin(a + .13))], "paper", L * 2) for a in (math.tau * i / 9 for i in range(9))]
        g += k.Geo.join(_clip_to(p, w, h) for p in rays)
        o = lambda rx, rz, x, z, mat, lift: k.poly([(x + rx * math.cos(math.tau * i / 14), z + rz * math.sin(math.tau * i / 14)) for i in range(14)], mat, lift)
        g += o(h * .30, h * .38, -w * .06, -h * .05, "bone", L * 3)
        g += o(h * .075, h * .095, -w * .06 - h * .13, h * .06, "black_glass", L * 4) + o(h * .075, h * .095, -w * .06 + h * .13, h * .06, "black_glass", L * 4)
        g += o(h * .085, h * .125, -w * .06, -h * .22, "black_glass", L * 4)
        g += k.Geo.join(k.quad(h * .16, h * .035, "graphite", 0, 0, L * 4).ry(-s * 16).at(-w * .06 + s * h * .14, 0, h * .235) for s in (-1, 1))
    elif kind == "arrow":
        g += k.poly([(-w * .5, -h * .5), (w * .5, -h * .5), (w * .5, -h * .18), (w * .1, h * .06), (-w * .15, -h * .14), (-w * .5, h * .12)], "graphite", L * 2)
        ring = k.slab(k.circle2(h * .20, 18), .001, 0, [k.circle2(h * .15, 18)], 1, "orange", False).at(w * .20, -L * 2, h * .05)
        g += ring + k.poly([(-w * .36, h * .30), (-w * .30, h * .38), (-w * .02, h * .18), (.02 * w, h * .26), (.06 * w, h * .06), (-w * .14, h * .06), (-w * .08, h * .11)], "orange", L * 3)
    elif kind == "card":
        g += k.quad(h * .54, h * .78, "bone", 0, 0, L * 2).ry(-9) + k.quad(h * .44, h * .32, "oxblood", 0, h * .14, L * 3).ry(-9)
        g += k.Geo.join(k.quad(h * .40, h * .035, "graphite", 0, z * h, L * 3).ry(-9) for z in (-.12, -.20, -.28))
    elif kind == "text":
        g += k.print_text("WHY", h * .52, "paper", lift=L * 3).at(0, 0, h * .06) + k.quad(w * .7, h * .07, "orange", 0, -h * .26, L * 3)
    else:
        g += k.poly([(-w * .5, -h * .5), (w * .06, -h * .5), (-w * .06, h * .5), (-w * .5, h * .5)], "orange", L * 2)
        g += k.disc(h * .2, "bone", 14, L * 3).at(-w * .25, 0, -h * .04) + k.disc(h * .2, "graphite", 14, L * 3).at(w * .26, 0, -h * .04) + k.print_text("VS", h * .26, "paper", lift=L * 4).at(0, 0, h * .02)
    return g


def _clip_to(g, w, h):
    return g.warp(lambda co: np.stack([np.clip(co[:, 0], -w / 2, w / 2), co[:, 1], np.clip(co[:, 2], -h / 2, h / 2)], 1))


def tile(w=.5, h=.34, kind="wow", seed=0, d=.045, mat="graphite", both=True):
    """A thumbnail: moulded frame, picture, progress bar and a length nobody will reach. Back on y=0."""
    b = h * .07
    g = k.slab(k.rect2(w, h, h * .07, 2), d, h * .025, mat=mat, seg=1)
    pw, ph = w - 2 * b, h - 2.6 * b
    face = picture(pw, ph, kind, seed) + k.quad(pw, b * .55, "putty_dark", 0, -h / 2 + b * .85, .0016) + k.quad(pw * .3, b * .55, "led_red", -pw * .35, -h / 2 + b * .85, .0024)
    face += k.quad(w * .16, h * .11, "black_glass", pw / 2 - w * .10, -ph / 2 + b * .8 + h * .06, .009)
    front = face.at(0, -d, b * .3)
    return g + front + (face.face("back").at(0, 0, b * .3) if both else k.Geo())


def dial(r=.5, mat="bone", ink="graphite", numerals=True, rim="brass", minutes=False):
    """Clock dial facing -Y, on y=0, with a raised rim. Hands are the model's business."""
    g = k.slab(k.circle2(r, 40), .02 * r, 0, mat=mat, back=False)
    g += k.ringcyl(r * 1.12, r * .975, r * .13, r * .022, 40, rim, True).stand("front")
    lift = .02 * r + .001
    for i in range(12):
        a, big = i * 30, i % 3 == 0
        if not (numerals and big):
            g += k.quad(r * (.050 if big else .032), r * .15, ink, 0, r * .84, lift).ry(a)
    if numerals:
        for i, s in ((0, "12"), (3, "3"), (6, "6"), (9, "9")):
            a = math.radians(i * 30)
            g += k.print_text(s, r * .27, ink).at(math.sin(a) * r * .79, -lift + .001, math.cos(a) * r * .79)
    if minutes:
        g += k.Geo.join(k.quad(r * .012, r * .05, ink, 0, r * .935, lift).ry(i * 6) for i in range(60) if i % 5)
    return g


def clock_hand(l=.4, w=.05, mat="graphite", tail=.25, t=.012, spade=True):
    """Clock hand facing -Y, pivot at the origin, pointing up."""
    o = [(-w * .3, -l * tail), (w * .3, -l * tail), (w * .32, l * .55), (w * .95, l * .68), (w * .30, l * .84), (0, l), (-w * .30, l * .84), (-w * .95, l * .68), (-w * .32, l * .55)]
    if not spade:
        o = [(-w * .35, -l * tail), (w * .35, -l * tail), (w * .5, 0), (w * .14, l), (-w * .14, l), (-w * .5, 0)]
    return k.slab(o, t, t * .3, seg=1, mat=mat) + k.cyl(w * .8, t * 1.8, t * .4, 14, "brass").stand("front")


def keycard(w=.20, h=.30, band="oxblood", seed=0, t=.010, mat="bone", photo=True):
    """Access card facing -Y, centred, back on y=0: colour band, photograph, chip, small print."""
    rng = random.Random(seed)
    g = k.slab(k.rect2(w, h, w * .09, 1), t, t * .3, mat=mat, seg=1)
    L = t + .0010
    g += k.quad(w * .97, h * .17, band, 0, h * .36, L) + k.quad(w * .24, h * .035, "black_glass", 0, h * .445, L + .0008)
    if photo:
        g += k.quad(w * .40, h * .30, "putty_dark", -w * .20, h * .06, L) + k.disc(w * .10, "graphite", 9, L + .0008).at(-w * .20, 0, h * .10)
        g += k.poly([(-w * .36, -h * .09), (-w * .04, -h * .09), (-w * .09, h * .01), (-w * .31, h * .01)], "graphite", L + .0008)
        g += k.quad(w * .20, h * .12, "gold_pin", w * .24, h * .12, L)
    for i in range(3):
        g += k.quad(w * rng.uniform(.4, .8), h * .025, "graphite", -w * .05, -h * (.18 + i * .07), L)
    return g + k.quad(w * .97, h * .07, "toner", 0, -h * .43, L)


def shade(r, d, lid, mat="graphite", n=16):
    """Half-round eyelid for a lamp or lens of radius r, facing -Y. lid tilts it."""
    return k.lathe([(r * 1.16, 0), (r * 1.18, d * .55), (r * .97, d)], n, mat, arc=180, sharp=80).stand("front").ry(-lid)


def striped(a, b, r0, r1, n, mats=("bone", "oxblood"), seg=14):
    """Smooth leg or pole from a to b with n painted stripes."""
    d = np.array(b, float) - np.array(a, float)
    l, prof, names = float(np.linalg.norm(d)), [], []
    for i in range(n):
        for f in (i / n, (i + 1) / n):
            prof.append((r0 + (r1 - r0) * f, l * f))
            names.append(mats[i % len(mats)])
    return k.lathe(prof, seg, names, sharp=60).aim(tuple(d)).at(*a)


def dither(rings, cols=48, rows=8, folds=9, phase=0.0, mats=("paper",), t=.008, seed=0, keep=(1.0, .5, .5, .25)):
    """Cloth breaking up into square cells towards the floor, like a bad scan. rings as in cloth(), hem first."""
    full = [tuple(r) + (0, 0) if len(r) == 4 else tuple(r) for r in rings]
    z0, z1, rng, g = full[0][0], full[-1][0], random.Random(seed), []
    lines = []
    for j in range(rows + 1):
        z, rx, ry, amp, cx, cy = _between(full, min(z1, z0 + (z1 - z0) * j / rows))
        lines.append([(np.array([cx + math.cos(a) * rx * w, cy + math.sin(a) * ry * w, z]), np.array([math.cos(a), math.sin(a), 0])) for a, w in _pleats(cols, folds, amp, phase)])
    from kitlib.geo import Piece
    co, faces, names = [], [], []
    for j in range(rows):
        dens = keep[min(len(keep) - 1, int((rows - 1 - j) / rows * len(keep)))]
        for i in range(cols):
            on = True if dens >= 1 else ((i + j) % 2 == 0 if dens >= .5 else (i % 2 == 0 and j % 2 == 0) or ((i + j) % 2 == 0 and rng.random() < .3))
            if not on or rng.random() < .03:
                continue
            q = [lines[j][i], lines[j][(i + 1) % cols], lines[j + 1][(i + 1) % cols], lines[j + 1][i]]
            b = len(co)
            co += [tuple(p) for p, _ in q] + [tuple(p - n * t) for p, n in q]
            fs = [(0, 1, 2, 3), (7, 6, 5, 4), (1, 0, 4, 5), (2, 1, 5, 6), (3, 2, 6, 7), (0, 3, 7, 4)]
            faces += [tuple(b + v for v in f) for f in fs]
            names += [rng.choice(mats)] * 6
    return k.Geo([Piece(np.array(co), tuple(faces), tuple(names), (False,) * len(faces), None, "dither", "", 40)])


def chair(seat="oxblood", frame="graphite", casters=True):
    """The operator's chair. Sitter faces -Y, floor at z=0, 1.16 m tall. It is always empty."""
    g = k.box(.52, .50, .10, .04, 3, seat, taper=(.94, .92)).at(0, 0, .50) + k.box(.40, .40, .04, .01, 1, frame).at(0, .02, .435)
    back = k.box(.48, .10, .54, .045, 3, seat, taper=(.90, .8)).at(0, 0, .30) + k.box(.36, .03, .40, .012, 1, frame).at(0, .062, .28) + k.box(.07, .05, .34, .012, 1, frame).at(0, .06, -.04)
    g += back.rot(x=-9).at(0, .27, .60)
    g += (k.box(.055, .30, .035, .014, 2, frame).at(.285, -.02, .72) + k.box(.03, .05, .24, .008, 1, frame).at(.285, .07, .60)).both()
    g += k.cyl(.030, .30, .004, 12, "steel").at(0, 0, .14) + k.cyl(.055, .10, .012, 14, frame).at(0, 0, .13)
    leg = k.box(.30, .055, .045, .012, 1, frame, taper=(1, .7)).at(.17, 0, .115)
    g += k.ring(leg, 5, "z", 18)
    if casters:
        g += k.ring(k.caster(.10, .036, frame).rz(90).at(.31, 0, 0), 5, "z", 18)
    return g


def day_page(w=.30, h=.34, day="31", month="DEC", bar="oxblood", t=.006):
    """Tear-off calendar page facing -Y, centred."""
    g = k.slab(k.rect2(w, h, w * .03, 1), t, 0, mat="paper") + k.quad(w * .98, h * .23, bar, 0, h * .375, t + .001)
    g += k.print_text(month, h * .16, "paper").at(0, -t - .001, h * .375) + k.print_text(day, h * .50, "graphite").at(0, -t, -h * .06)
    return g + k.Geo.join(k.disc(w * .03, "black_glass", 6, t + .002).at(s * w * .28, 0, h * .455) for s in (-1, 1))


def mitt(r=.05, mat="bone", cuff=None):
    """Cheap cartoon mitten: wrist at the origin, knuckles up +Z, thumb on +X. About 130 triangles."""
    g = k.box(r * 1.9, r * 1.35, r * 2.1, r * .55, 1, mat, taper=(1.08, .9)).at(0, 0, r * 1.15) + k.box(r * .62, r * .7, r * 1.1, r * .26, 1, mat).ry(34).at(r * 1.12, -r * .15, r * 1.15)
    return g + (k.cyl(r * .92, r * .55, r * .12, 10, cuff).at(0, 0, -r * .18) if cuff else k.Geo())


def handset(l=.56, r=.062, mat="oxblood", cup="graphite", rise=.14):
    """Telephone handset lying along X, cups facing down, centred, on z=0 at the cups."""
    pts = [(-l / 2, 0, r * 1.2), (-l * .40, 0, r * 1.9 + rise * .55), (-l * .16, 0, r * 1.6 + rise), (l * .16, 0, r * 1.6 + rise), (l * .40, 0, r * 1.9 + rise * .55), (l / 2, 0, r * 1.2)]
    g = k.sweep(k.rect2(r * 1.25, r * .95, r * .3, 2), k.curve_pts(pts, 3), mat, up=(0, 1, 0))
    cupg = k.lathe([(r * .9, 0), (r * 1.35, r * .10), (r * 1.42, r * .45), (r * 1.15, r * 1.1), (r * .5, r * 1.5)], 16, [cup, mat, mat, mat], sharp=50)
    return g + (cupg.at(l / 2, 0, 0) + cupg.at(-l / 2, 0, 0))


def lid(r, d, lift=20.0, tilt=0.0, mat="graphite", n=18):
    """Eyelid: half a dome of radius r and depth d over a lens facing -Y, hinged across the middle. lift opens it."""
    return k.lathe([(r * 1.10, 0), (r * 1.08, d * .35), (r * .86, d * .74), (r * .45, d * .95), (0, d)], n, mat, arc=180, sharp=80).stand("front").rot(x=-lift).ry(-tilt)
