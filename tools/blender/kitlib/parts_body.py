"""Creature parts: limbs, hands, teeth, wheels. World-space helpers take points."""
from __future__ import annotations

import math

import numpy as np
from mathutils import Vector

from .geo import Geo, ring, row
from .prims import (box, capsule, circle2, cyl, gear2, hull, lathe, loft, rect2, ringcyl, slab, sphere, sweep, tube)


def joint(r=0.04, w=None, mat="graphite", cap="steel", axis="x"):
    """Pivot barrel centred on the origin with a cap bolt on both sides."""
    w = w or r * 1.7
    g = cyl(r, w, r * .15, 18, mat).at(0, 0, -w / 2)
    c = cyl(r * .55, w * 1.12, r * .1, 6, cap).at(0, 0, -w * .56)
    g = g + c
    return g.stand("left") if axis == "x" else (g.stand("front") if axis == "y" else g)


def segment(a, b, r0=0.03, r1=0.025, mat="graphite", style="tube", up=(0, -1, 0)):
    """One bone from a to b. style: tube, plate (two side plates), piston, box, cone,
    blade (slotted actuator-arm plate, flat side towards up)."""
    a, b = Vector(a), Vector(b)
    d = b - a
    l = d.length
    if style == "tube":
        g = lathe([(r0 * .8, 0), (r0, l * .04), (r0, l * .14), (r0 * .72, l * .2), (r1 * .72, l * .8), (r1, l * .86),
                   (r1, l * .96), (r1 * .8, l)], 12, mat, edge=(0, 6))
    elif style == "piston":
        g = cyl(r0, l * .55, r0 * .15, 14, mat) + cyl(r0 * 1.12, l * .06, r0 * .1, 14, "steel").at(0, 0, l * .5)
        g += cyl(r1 * .6, l * .5, .002, 10, "steel").at(0, 0, l * .5)
    elif style == "plate":
        o = [(x, z + l / 2) for x, z in rect2(r0 * 1.6, l + r0 * 1.4, r0 * .78, 4)]
        hole = [(x, z + l / 2) for x, z in rect2(r0 * .7, l * .5, r0 * .3, 3)]
        p = slab(o, r0 * .28, r0 * .06, [hole], 1, mat).at(0, -r0 * .55, 0)
        g = p + p.at(0, r0 * 1.4, 0) + cyl(r0 * .3, r0 * 1.5, .002, 8, "steel").stand("front").at(0, r0 * .75, l * .5)
    elif style == "box":
        g = box(r0 * 2, r0 * 1.7, l, r0 * .3, 2, mat, taper=(r1 / r0, r1 / r0)).at(0, 0, l / 2)
    elif style == "blade":
        o = [(-r0, 0), (-r0 * .5, -r0 * .8), (r0 * .5, -r0 * .8), (r0, 0), (r1, l), (-r1, l)]
        hole = [(-r0 * .5, l * .1), (r0 * .5, l * .1), (r1 * .38, l * .72), (-r1 * .38, l * .72)]
        g = slab(o, r0 * .34, r0 * .08, [hole], 1, mat).at(0, r0 * .17, 0)
    elif style == "cone":
        g = cyl(r0, l, r1 * .4, 14, mat, r1)
    else:
        raise ValueError(f"unknown segment style '{style}'")
    return _aim(g, d, up).at(*a)


def _aim(g, d, up):
    """Point +Z along d while keeping the part's front (-Y) near `up`."""
    from mathutils import Matrix
    z = Vector(d).normalized()
    y = -(Vector(up) - z * Vector(up).dot(z))
    y = y.normalized() if y.length > 1e-5 else z.orthogonal().normalized()
    x = y.cross(z)
    return g.xf(Matrix((x, y, z)).transposed().to_4x4())


def limb(points, r=0.035, taper=0.75, mat="graphite", joint_mat="graphite", cap="steel", style="tube", axis="x",
         first=True, last=False, up=(0, -1, 0)):
    """Jointed limb through points: a segment per span, a pivot barrel at each point."""
    out, rad = [], r
    for i in range(len(points) - 1):
        nxt = rad * taper
        s = style if isinstance(style, str) else style[i % len(style)]
        out.append(segment(points[i], points[i + 1], rad, nxt, mat, s, up))
        if i or first:
            out.append(joint(rad * 1.25, None, joint_mat, cap, axis).at(*points[i]))
        rad = nxt
    if last:
        out.append(joint(rad * 1.25, None, joint_mat, cap, axis).at(*points[-1]))
    return Geo.join(out)


def gooseneck(pts, r=0.022, mat="dark_steel", ribs=None, sub=6):
    """Flexible corrugated neck through points."""
    from .prims import curve_pts
    path = curve_pts(pts, sub)
    n = ribs or len(path) * 2
    dense = curve_pts(path, max(2, round(n * 2 / len(path))))
    k = len(dense) - 1
    return sweep(circle2(r, 9), dense, mat, size=lambda f: 1.0 if round(f * k) % 2 else .78, sharp=80)


def claw(l=0.16, r=0.03, curl=60.0, mat="steel", seg=8, flat=0.7):
    """Curved talon growing up from z=0 and curling towards -Y."""
    secs = []
    for i in range(6):
        f = i / 5
        k = r * (1 - f) ** .75 + r * .05
        secs.append(([(x, y * flat) for x, y in circle2(k, seg)], (0, 0, l * f)))
    return loft(secs, mat, sharp=70).bend(curl, l)


def gripper(l=0.18, fingers=3, r=0.022, spread=28.0, mat="dark_steel", tip="rubber"):
    """Claw hand growing up from z=0: palm plus hooked fingers."""
    palm = cyl(l * .24, l * .2, l * .03, 14, mat)
    f = segment((0, 0, 0), (0, -l * .1, l * .42), r, r * .8, mat, "box") + segment((0, -l * .1, l * .42), (0, l * .02, l * .8), r * .8, r * .5, tip, "box")
    f = f.rx(spread).at(0, -l * .2, l * .16) + joint(r * 1.1, None, mat).at(0, -l * .2, l * .16)
    return palm + ring(f, fingers)


def hand(s=0.14, pose="fist", mat="orange", palm="graphite", fingers=3):
    """Chunky glove: wrist at the origin, fingers up +Z, palm facing -Y, thumb on +X (mirror for the other).

    pose: fist, open, point, grip (curled round a bar along X at y=-0.4s, z=0.75s).
    """
    curl = {"fist": (95, 80), "open": (12, 14), "point": (95, 80), "grip": (55, 65)}[pose]
    g = box(s, s * .5, s * .8, s * .12, 2, mat, taper=(1.12, .9)).at(0, 0, s * .45)
    g += box(s * .7, s * .12, s * .5, s * .04, 1, palm).at(0, -s * .24, s * .42)
    g += cyl(s * .36, s * .16, s * .04, 14, palm)
    w = s * 1.08 / fingers
    for i in range(fingers):
        a, b = (6, 8) if pose == "point" and i == fingers - 1 else curl
        g += _finger(w * .86, s * .5, a, b, mat).at((i - (fingers - 1) / 2) * w, 0, s * .82)
    t = (20, 30) if pose == "open" else (50, 30)
    return g + _finger(s * .3, s * .42, *t, mat).rot(y=62 if pose == "open" else 38, z=-28).at(s * .46, -s * .08, s * .3)


def _finger(w, l, a, b, mat):
    tip = box(w * .94, w * 1.1, l * .62, w * .28, 2, mat).at(0, 0, l * .28).rx(b).at(0, 0, l * .52)
    return (box(w, w * 1.2, l * .7, w * .28, 2, mat).at(0, 0, l * .26) + tip).rx(a)


def pincer(l=0.24, w=0.12, mat="orange", inner="steel", open_deg=24.0):
    """Crab pincer growing up from z=0, opening in X."""
    o = [(0, 0), (w * .34, l * .12), (w * .5, l * .42), (w * .36, l * .78), (w * .08, l), (w * .17, l * .62), (w * .1, l * .34),
         (0, l * .22)]
    jaw = slab(o, w * .34, w * .06, mat=mat).at(0, w * .17, 0).ry(open_deg / 2)
    teeth = Geo.join(box(w * .06, w * .2, l * .05, .002, 1, inner).at(w * .13, 0, l * z) for z in (.42, .52, .62)).ry(open_deg / 2)
    return (jaw + teeth).both() + joint(w * .17, w * .4, "graphite", axis="y").at(0, 0, l * .08)


def teeth(w=0.3, n=7, h=0.05, d=0.03, mat="bone", jag=0.35, seed=1):
    """Row of wedge teeth pointing up from z=0, spread along X, uneven by jag."""
    import random
    rng, p = random.Random(seed), w / n
    out = []
    for i in range(n):
        k = 1 - jag * rng.random()
        out.append(box(p * .9, d, h * k, p * .08, 1, mat, taper=(.3, .5)).ry(rng.uniform(-6, 6)).at(p * (i - (n - 1) / 2), 0, h * k / 2))
    return Geo.join(out)


def foot(w=0.12, l=0.18, h=0.05, mat="graphite", sole="rubber"):
    """Blocky foot on z=0, toe to -Y, ankle above the origin."""
    g = box(w, l, h * .35, .006, 1, sole).at(0, -l * .2, h * .175)
    return g + box(w * .92, l * .92, h * .75, .012, 2, mat, taper=(.72, .6), shift=(0, l * .1)).at(0, -l * .2, h * .68)


def pad(r=0.03, h=0.03, mat="rubber"):
    """Round rubber foot on z=0."""
    return lathe([(r * .9, 0), (r, h * .2), (r * .8, h * .8), (r * .4, h)], 14, mat, edge=(0,))


def wheel(r=0.1, w=0.05, mat="rubber", rim="steel", spokes=5):
    """Wheel centred on the origin, axle along X."""
    g = ringcyl(r, r * .68, w, w * .2, 28, mat) + ringcyl(r * .7, r * .56, w * .8, .003, 24, rim).at(0, 0, w * .1)
    g += cyl(r * .2, w * 1.1, .004, 14, rim).at(0, 0, -w * .05)
    g += ring(box(r * .42, r * .13, w * .35, .003, 1, rim).at(r * .38, 0, w / 2), spokes)
    return g.at(0, 0, -w / 2).stand("left")


def caster(h=0.12, r=None, mat="dark_steel"):
    """Office-chair caster, swivel plate on top at z=h, wheel touching z=0, trailing to +Y."""
    r = r or h * .36
    w = r * .5
    g = (cyl(r, w * .8, w * .15, 18, "rubber").at(0, 0, w * .1) + cyl(r * .3, w, .002, 10, "steel")).at(0, 0, -w / 2).stand("left")
    g = row(g, 2, (w * 1.5, 0, 0)).at(0, h * .16, r)
    fork = box(w * .5, r * 1.1, h * .5, .004, 1, mat, shift=(0, -h * .1)).at(0, h * .12, h * .6)
    return g + fork + cyl(r * .75, h * .1, .003, 16, mat).at(0, 0, h * .85) + cyl(r * .25, h * .12, .002, 10, "steel").at(0, 0, h * .9)


def tread(l=0.5, r=0.09, w=0.14, links=26, mat="rubber", wheel_mat="dark_steel"):
    """Tank tread running along Y, bottom at z=0, centred on X."""
    path, half = [], l / 2 - r
    per = 4 * half + math.tau * r
    for i in range(links):
        s = per * i / links
        if s < 2 * half:
            path.append((-half + s, 0, 0))
        elif s < 2 * half + math.pi * r:
            a = (s - 2 * half) / r
            path.append((half + r * math.sin(a), r - r * math.cos(a), math.degrees(a)))
        elif s < 4 * half + math.pi * r:
            path.append((half - (s - 2 * half - math.pi * r), 2 * r, 180))
        else:
            a = (s - 4 * half - math.pi * r) / r
            path.append((-half - r * math.sin(a), r + r * math.cos(a), 180 + math.degrees(a)))
    p = per / links
    link = box(w, p * .82, r * .16, .004, 1, mat).at(0, 0, r * .1) + box(w * .96, p * .3, r * .16, .002, 1, mat).at(0, 0, 0)
    g = Geo.join(link.rx(a).at(0, y, z) for y, z, a in path)
    ww = cyl(r * .78, w * .8, .006, 20, wheel_mat).at(0, 0, -w * .4).stand("left")
    hub = cyl(r * .3, w * .9, .004, 10, "steel").at(0, 0, -w * .45).stand("left")
    n = max(2, round(l / (r * 2.2)))
    return g + Geo.join((ww + hub).at(0, -half + 2 * half * i / (n - 1), r) for i in range(n))


def gear(r=0.08, teeth_n=12, t=0.02, mat="brass", holes=4):
    """Spur gear facing -Y."""
    hs = [circle2(r * .16, 10, r * .5 * math.cos(math.tau * i / holes), r * .5 * math.sin(math.tau * i / holes)) for i in range(holes)]
    return slab(gear2(r, teeth_n), t, t * .1, hs + [circle2(r * .12, 10)], 1, mat)


def eye_lamps(gap=0.1, r=0.025, mat="led_red", tilt=18.0, slit=0.5):
    """Pair of slanted lamp eyes facing -Y. slit 0-1 closes the lids; tilt > 0 is angry."""
    lid = slab(rect2(r * 2.6, r * 2.2, r * .5, 3), r * .5, r * .12, [rect2(r * 1.9, r * 1.5 * (1 - slit * .7), r * .3, 3)], 1, "graphite", False)
    g = lid + slab(rect2(r * 2, r * 1.6 * (1 - slit * .7), r * .3, 3), r * .2, 0, mat=mat, back=False)
    return (g.ry(-tilt).at(gap / 2, 0, 0)).both()
