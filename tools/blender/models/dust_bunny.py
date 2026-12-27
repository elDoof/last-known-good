"""Dust Bunny: lint with two lights in it. It has brought you a screw."""
import random

import numpy as np
from mathutils import Vector

import kit as k

SHOT = dict(az=24, el=9)


def build():
    m = k.Model("dust_bunny", "enemy")
    lint = [((0, .14, .44), .43), ((0, -.10, .40), .36), ((.24, .10, .30), .27), ((-.24, .12, .28), .27), ((0, .50, .46), .17),
            ((.27, -.24, .13), .14), ((-.27, -.24, .13), .14), ((0, -.20, .64), .25), ((.16, .30, .62), .22)]
    body = k.blob(_puffs(lint, 130, 2, (.055, .105)), .052, "fur", 1)
    m.part("body", (0, .1, .30)).add(_feet_flat(body), _fuzz(body, 1150, .085, 3), _loops(body, 52, 31), _hairs(body, 16, 5), _finds())
    _head(m)
    _ear(m, "antenna_ear_L", [(.13, -.10, 1.10), (.18, -.08, 1.28), (.21, -.05, 1.46), (.20, -.03, 1.64), (.17, -.02, 1.76)], 7)
    _ear(m, "antenna_ear_R", [(-.13, -.10, 1.10), (-.20, -.08, 1.28), (-.28, -.08, 1.42), (-.42, -.14, 1.46), (-.54, -.20, 1.34)], 9)
    _paws(m)
    m.marker("fx_cast", (0, -.7, .7))
    m.marker("fx_hit", (0, -.4, .7))
    return m


def _feet_flat(g):
    """Settle the lint on the floor."""
    def fn(c):
        c[:, 2] = np.maximum(c[:, 2], 0.0)
        return c
    return g.warp(fn)


def _surface(g):
    """Face centres and normals of a blob, as arrays."""
    p = g.pieces[0]
    tri = np.array([p.co[list(f[:3])] for f in p.faces])
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    return np.array([p.co[list(f)].mean(0) for f in p.faces]), n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


def _fuzz(g, count, length, seed, mats=("fur", "dust", "fur"), keep=lambda c: True):
    """Loose fibres standing off a blob, hair-thin, three triangles each."""
    rng, (cen, nrm) = random.Random(seed), _surface(g)
    co, faces, mat = [], [], []
    for _ in range(count):
        i = rng.randrange(len(cen))
        c, n = Vector(cen[i]), Vector(nrm[i])
        if c.z < .015 or not keep(c):
            continue
        d = (n + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, .8))) * 1.5).normalized()
        a = d.orthogonal().normalized()
        b, r, tip = d.cross(a), rng.uniform(.003, .0055), c + d * length * rng.uniform(.4, 1.5)
        tip.z = max(tip.z, .004)
        o, base = len(co), c - n * .010
        co += [tuple(base + (a * x + b * y) * r) for x, y in ((1, 0), (-.5, .87), (-.5, -.87))] + [tuple(tip)]
        faces += [(o + j, o + (j + 1) % 3, o + 3) for j in range(3)]
        mat += [rng.choice(mats)] * 3
    return k.Geo([k.Piece(np.array(co), tuple(faces), tuple(mat), (False,) * len(faces), None, "fuzz", "", 90)])


def _loops(g, count, seed, keep=lambda c: True):
    """Curly lint: fibres that leave the surface, think about it and come back."""
    rng, (cen, nrm), out = random.Random(seed), _surface(g), []
    while len(out) < count:
        i = rng.randrange(len(cen))
        c, n = Vector(cen[i]), Vector(nrm[i])
        if c.z < .05 or not keep(c):
            continue
        t = n.cross(Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))).normalized()
        u, l, h = n.cross(t), rng.uniform(.05, .12), rng.uniform(.02, .06)
        pts = [c - t * l - n * .02, c - t * l * .5 + n * h + u * l * .3, c + t * l * .3 + n * h * .9 + u * l * .55, c + t * l * .8 + n * h * .2, c + t * l * .6 - n * .03 - u * l * .3]
        pts = [Vector((p.x, p.y, max(p.z, .010))) for p in pts]
        out.append(k.tube(pts, rng.uniform(.0035, .0055), 3, rng.choice(("dust", "fur", "dust")), 2, caps=False))
    return k.Geo.join(out)


def _puffs(balls, count, seed, size=(.07, .12)):
    """Cotton-wool lumps round a set of spheres, so the outline is cloud and not egg."""
    rng, out = random.Random(seed), list(balls)
    for _ in range(count):
        c, r = rng.choice(balls)
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-.6, 1))).normalized()
        out.append((tuple(Vector(c) + d * r * .90), rng.uniform(*size) * min(1, r / .25)))
    return out


def _hairs(g, count, seed):
    """Longer ones. Best not to ask whose."""
    rng, (cen, nrm) = random.Random(seed), _surface(g)
    out = []
    while len(out) < count:
        i = rng.randrange(len(cen))
        c, n = Vector(cen[i]), Vector(nrm[i])
        if c.z < .15:
            continue
        s = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-.3, 1))) * .12
        out.append(k.tube([c - n * .02, c + n * .10 + s * .3, c + n * .16 + s, c + n * .15 + s * 1.9], .0035, 3, rng.choice(("graphite", "sepia", "dust")), 3))
    return k.Geo.join(out)


def _finds():
    """Things from under the desk: a keycap, a paper clip, a staple, a resistor, part of a receipt."""
    clip = k.tube([(-.02, 0, .10), (-.02, 0, -.08), (.02, 0, -.10), (.045, 0, -.07), (.045, 0, .09), (.012, 0, .13), (-.045, 0, .11), (-.045, 0, -.03)], .0065, 5, "steel", 3)
    g = k.keycap("?", .15).rot(x=52, y=14, z=38).at(.37, -.13, .50) + clip.rot(y=35, z=70).at(.46, .22, .42)
    g += k.resistor(.15, .028).rot(x=-20, y=-24, z=-50).at(-.40, -.14, .52) + k.paper_strip([(0, 0, 0), (.01, -.03, .10), (.0, .01, .22)], .12, holes=False, up=(0, -1, 0), sub=2, seed=4).rot(x=-14, y=-28).at(-.30, .10, .74)
    g += k.jumper_cap(.10, "teal").rot(x=20, y=30).at(.27, .20, .76) + k.screw(.035).face("left").rot(z=-15).at(.47, .05, .30)
    return g


def _head(m):
    lint = [((0, -.24, .92), .285), ((.15, -.30, .84), .16), ((-.15, -.30, .84), .16), ((0, -.10, 1.06), .16)]
    blob = k.blob(_puffs(lint, 34, 8, (.04, .07)), .045, "fur", 1)
    h = m.part("head", (0, -.12, .72), "body")
    clear = [Vector((.135, -.53, .95)), Vector((-.135, -.52, .915)), Vector((0, -.55, .84))]
    far = lambda c: all((c - e).length > .10 for e in clear)  # noqa: E731
    h.add(blob, _fuzz(blob, 700, .07, 11, keep=far), _loops(blob, 24, 33, far), _hairs(blob, 7, 21))
    for name, s, r, z in (("eye_L", 1, .064, .955), ("eye_R", -1, .056, .925)):
        at = (s * .135, -.475, z)
        lamp = k.dome(r, r * .95, 18, 5, "led_amber", False).at(0, 0, .02) + k.ringcyl(r * 1.22, r * .94, .035, .008, 20, "graphite", True)
        lamp = lamp.stand("front") + k.slab(k.rect2(r * .50, r * .74, r * .24, 3), .012, .004, mat="black_glass", back=False).at(-s * r * .10, -.020 - r * .88, -r * .05)
        m.part(name, at, "head").add(lamp.rot(z=s * 11, x=-4).at(*at))
        brow = k.tube([(-.055, .03, -.012), (-.050, -.012, 0), (.050, -.012, 0), (.055, .03, -.012)], .009, 5, "steel", 0)
        h.add(brow.ry(s * 24).at(s * .145, -.505, z + .115))
    h.add(k.sphere(.030, 10, 6, "oxblood", .75).at(0, -.545, .845))
    h.add(k.tube([(-.032, -.520, .790), (0, -.530, .803), (.032, -.520, .790)], .006, 5, "graphite", 3))


def _ear(m, name, pts, seed):
    radii = (.09, .085, .080, .070, .045)
    balls = []
    for (a, ra), (b, rb) in zip(zip(pts, radii), zip(pts[1:], radii[1:])):
        balls += [(tuple(Vector(a).lerp(Vector(b), t)), ra + (rb - ra) * t) for t in (0, .5)]
    blob = k.blob(_puffs(balls + [(pts[-1], radii[-1])], 16, seed, (.12, .19)), .040, "fur", 1)
    m.part(name, pts[0], "head").add(blob, _fuzz(blob, 260, .06, seed), _loops(blob, 7, seed + 40), _hairs(blob, 3, seed))


def _paws(m):
    """Held out in both paws: one screw, possibly yours."""
    for name, s in (("arm_L", 1), ("arm_R", -1)):
        blob = k.blob([((s * .21, -.36, .56), .10), ((s * .16, -.47, .54), .085), ((s * .10, -.57, .55), .075)], .036, "fur", 1)
        m.part(name, (s * .22, -.32, .56), "body").add(blob, _fuzz(blob, 120, .045, 13 + s))
    r = .085
    head = k.lathe([(.034, 0), (r, .035), (r, .055), (r * .75, .080), (0, .085)], 18, "brass", edge=(1, 2), sharp=50)
    cross = k.box(r * 1.25, .022, .012, 0, 1, "graphite").at(0, 0, .083)
    shank = [(.034 + (.010 if i % 2 else 0), -.23 + i * .0165) for i in range(14)]
    screw = head + cross + cross.rz(90) + k.lathe([(0, -.28)] + shank + [(.034, 0)], 10, "brass", sharp=20)
    m.parts["arm_R"].add(screw.rot(x=24, y=14).at(.0, -.63, .64))
