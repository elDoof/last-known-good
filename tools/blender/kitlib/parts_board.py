"""Board components. Standing parts grow up from z=0; turn them with .stand(side)."""
from __future__ import annotations

import math
import random

from mathutils import Vector

from .geo import Geo, grid, ring, row
from .parts_fit import LIFT, disc, poly, print_text, quad
from .prims import box, circle2, curve_pts, cyl, lathe, rect2, ringcyl, slab, sweep, torus, tube


def chip_dip(pins=16, l=None, w=0.1, h=0.045, mat="graphite", pin_mat="steel", text=None, leg=0.045):
    """DIP chip lying flat, long side on X, bent pins down to z=0. pins is the total count."""
    n = pins // 2
    l = l or n * 0.036 + 0.02
    lift = leg * 0.7
    body = box(l, w, h * .55, .003, 1, mat, taper=(.97, .92)).at(0, 0, lift + h * .725)
    body += box(l, w, h * .5, .003, 1, mat, taper=(1.02, 1.06)).at(0, 0, lift + h * .25)
    pitch = (l - 0.02) / n
    hor = box(pitch * .5, w * .16, h * .1, 0, 1, pin_mat).at(0, -w * .56, lift + h * .45)
    ver = box(pitch * .5, h * .1, lift + h * .45, 0, 1, pin_mat, taper=(1, 1)).at(0, -w * .63, (lift + h * .45) / 2)
    g = body + row(hor + ver, n, (pitch, 0, 0)).both("y")
    top = lift + h + LIFT * .5
    g += disc(w * .09, "black_glass", 10).face("top").at(-l * .42, 0, top)
    if text:
        g += print_text(text, min(w * .42, l * 1.2 / len(text)), "label", "mono").face("top").at(l * .03, 0, top)
    return g


def chip_qfp(w=0.18, pins=10, h=0.03, mat="graphite", pin_mat="steel", text=None):
    """Square flat chip, gull-wing pins on four sides (pins per side)."""
    b = slab(rect2(w, w, w * .05, 1), h * .8, h * .18, mat=mat, seg=1).face("top").at(0, 0, h * .2)
    pitch = w * .86 / pins
    p = box(pitch * .5, w * .07, h * .08, 0, 1, pin_mat).at(0, -w * .53, h * .45)
    p += box(pitch * .5, h * .1, h * .4, 0, 1, pin_mat).at(0, -w * .565, h * .24)
    p += box(pitch * .5, w * .05, h * .08, 0, 1, pin_mat).at(0, -w * .59, h * .04)
    g = b + ring(row(p, pins, (pitch, 0, 0)), 4)
    top = h + LIFT * .3
    g += disc(w * .045, "black_glass", 8).face("top").at(-w * .38, -w * .38, top)
    if text:
        for i, line in enumerate(text.split("\n")):
            g += print_text(line, w * .15, "label", "mono").face("top").at(0, w * (.12 - .2 * i), top)
    return g


def capacitor(r=0.04, h=0.12, sleeve="graphite", stripe="label", bulge=0.0, legs=0.0, seg=16):
    """Electrolytic can: shrink sleeve with minus stripe, crimped rim, scored vent. bulge 0-1 swells it."""
    b = r * .5 * bulge
    top = [(r * .9, h), (r * .82, h - r * .04 + b * .3), (r * .4, h - r * .04 + b * .85), (0, h - r * .04 + b)]
    prof = [(r * .86, 0), (r * .97, r * .08), (r * .9, h * .1), (r * .97, h * .14)]
    prof += ([(r * (1 + bulge * .12), h * .5)] if bulge else []) + [(r, h - r * .16), (r * .97, h - r * .03)] + top
    n = len(prof) - 1
    can = lathe(prof, seg, ["steel"] + [sleeve] * (n - 5) + ["steel"] * 4, edge=(n - 5, n - 4), sharp=60)
    z0, z1, n = h * .15, h - r * .2, 4
    band = [(r * (1.012 + bulge * .12 * (1 - abs(2 * i / n - 1))), z0 + (z1 - z0) * i / n) for i in range(n + 1)]
    mark = lathe(band, 3, stripe, arc=40).rz(-110)
    dash = Geo.join(quad(r * .3, r * .1, sleeve, 0, z0 + (z1 - z0) * f, r * (1.02 + bulge * .12)) for f in (.2, .5, .8))
    zt = h - r * .035
    score = [(-r * .62, 0, zt + b * .5), (-r * .32, 0, zt + b * .87), (0, 0, zt + b), (r * .32, 0, zt + b * .87), (r * .62, 0, zt + b * .5)]
    cross = tube(score, r * .035, 4, "dark_steel", sub=0)
    g = can + mark + dash + cross + cross.rz(90)
    if legs:
        g = g.at(0, 0, legs) + row(cyl(r * .07, legs + .002, .001, 6, "steel"), 2, (r * .8, 0, 0))
    return g


def ceramic(r=0.03, mat="orange", legs=0.05):
    """Disc capacitor on two wire legs."""
    d = lathe([(0, -r * .3), (r * .8, -r * .22), (r, 0), (r * .8, r * .22), (0, r * .3)], 16, mat, sharp=70).stand("front")
    leg = cyl(r * .06, legs + r * .4, 0, 5, "steel")
    return d.at(0, 0, legs + r * .9) + row(leg, 2, (r * .9, 0, 0))


def resistor(l=0.09, r=0.016, bands=("oxblood", "graphite", "orange", "brass"), mat="sepia", span=None):
    """Axial resistor lying along X just above z=0, wires bent down."""
    prof = [(0, 0), (r * .8, 0), (r, l * .08), (r, l * .18), (r * .82, l * .26), (r * .82, l * .74), (r, l * .82),
            (r, l * .92), (r * .8, l), (0, l)]
    body = lathe(prof, 12, mat, sharp=60).at(0, 0, -l / 2)
    for i, m in enumerate(bands):
        body += lathe([(r * .86, 0), (r * .86, l * .06)], 12, m).at(0, 0, -l * .18 + i * l * .11)
    s = (span or l * 1.5) / 2
    wire = tube([(l * .48, 0, 0), (s * .94, 0, 0), (s, 0, -r * .4), (s, 0, -r * 1.6)], r * .14, 5, "steel", 2)
    return (body.ry(90) + wire + wire.rz(180)).at(0, 0, r * 1.6)


def coil(r=0.09, core=0.035, turns=14, wire=None, mat="copper", core_mat="graphite", wseg=8):
    """Toroidal choke lying flat: ring core wound with thick copper."""
    wire = wire or core * .3
    g = torus(r, core, 28, 8, core_mat)
    pts, k = [], wseg
    for i in range(turns * k):
        a, b = math.tau * i / (turns * k), math.tau * i / k
        rad = r + (core + wire * .8) * math.cos(b)
        pts.append((rad * math.cos(a * .93), rad * math.sin(a * .93), (core + wire * .8) * math.sin(b)))
    return (g + tube(pts, wire, 5, mat, sub=0)).at(0, 0, core + wire * 1.8)


def solenoid(r=0.06, h=0.2, turns=9, wire=None, mat="copper", core_mat="graphite", bobbin=True, seg=14):
    """Upright copper winding on a bobbin."""
    wire = wire or h / turns * .46
    z0 = h * .06 + wire
    n = turns * seg
    pts = [(r * math.cos(math.tau * i / seg), r * math.sin(math.tau * i / seg), z0 + (h * .88 - 2 * wire) * i / n)
           for i in range(n + 1)]
    g = tube(pts, wire, 5, mat, sub=0) + cyl(r - wire * .6, h, .002, 16, core_mat)
    if bobbin:
        fl = cyl((r + wire) * 1.15, h * .06, h * .012, 20, core_mat)
        g += fl + fl.at(0, 0, h * .94)
    return g


def coil_along(pts, r=0.05, turns=20, wire=0.012, mat="copper", core_mat="graphite", seg=9, wseg=4, size=None, sub=6):
    """Copper winding around a curved core: hydra necks, tails, tentacles. size(t) scales the radius."""
    path = curve_pts(pts, sub)
    n, k = turns * seg, len(path) - 1
    first = (path[1] - path[0]).normalized()
    ref = Vector((1, 0, 0)) if abs(first.x) < .8 else Vector((0, 1, 0))
    wound = []
    for i in range(n + 1):
        f = i / n * k
        j = min(int(f), k - 1)
        p, d = path[j].lerp(path[j + 1], f - j), (path[j + 1] - path[j]).normalized()
        ref = (ref - d * ref.dot(d)).normalized()
        a, rad = math.tau * i / seg, (r + wire * .7) * (size(i / n) if size else 1)
        wound.append(p + ref * math.cos(a) * rad + d.cross(ref) * math.sin(a) * rad)
    return tube(path, r, 9, core_mat, 0, size=size) + tube(wound, wire, wseg, mat, sub=0)


def inductor(w=0.12, h=0.09, text="R22", mat="graphite"):
    """Moulded square choke with side terminals."""
    g = box(w, w, h, w * .07, 2, mat, taper=(.95, .95)).at(0, 0, h / 2 + .004)
    g += box(w * .5, w * 1.06, h * .25, .003, 1, "steel").at(0, 0, h * .14)
    return g + print_text(text, w * .34, "label", "mono").face("top").at(0, 0, h + .005)


def heatsink(w=0.3, d=0.3, h=0.15, fins=9, mat="steel", base=0.2, taper=1.0, notch=0.0):
    """Extruded fin heatsink, fins along Y. notch cuts a cross channel (0-0.5 of depth)."""
    g = box(w, d, h * base, .005, 1, mat).at(0, 0, h * base / 2)
    t, fh = w / fins * .3, h * (1 - base)
    dd = d * (1 - notch) / 2 if notch else d
    fin = box(t, dd, fh, t * .25 if t > .012 else 0, 1, mat, taper=(.6, taper)).at(0, 0, h * base + fh / 2 - .002)
    if notch:
        fin = fin.at(0, d / 2 - dd / 2, 0).both("y")
    return g + row(fin, fins, ((w - t * 1.2) / (fins - 1), 0, 0))


def finstack(r=0.14, h=0.2, fins=8, mat="steel", t=None, square=False, pipes=2):
    """Horizontal cooling plates threaded on copper pipes."""
    t = t or h / fins * .16
    o = rect2(2 * r, 1.5 * r, r * .15, 2) if square else circle2(r, 24)
    plate = slab(o, t, t * .3, seg=1, mat=mat).face("top")
    g = row(plate, fins, (0, 0, (h - t) / (fins - 1))).at(0, 0, h / 2 - t / 2)
    return g + row(cyl(r * .1, h * 1.06, r * .02, 10, "copper"), pipes, (r * .8, 0, 0))


def pcb(w=0.6, h=0.5, t=0.012, mat="pcb_green", outline=None, traces=14, parts=0, seed=0, holes=True, back=True):
    """Circuit board. Mountable: solder side on y=0, component side facing -Y at y=-t.

    Adds raised traces, vias and edge holes. parts sprinkles that many small components.
    """
    rng = random.Random(seed)
    o = outline or rect2(w, h, min(w, h) * .03, 2)
    g = slab(o, t, t * .25, seg=1, mat=mat, back=back)
    lift, hw, hh = t + .0014, w * .46, h * .46
    for _ in range(traces):
        g += _trace(rng, hw, hh, min(w, h), lift)
    if holes:
        eye = disc(min(w, h) * .032, "gold_pin", 14, lift) + disc(min(w, h) * .018, "black_glass", 10, lift + .001)
        g += Geo.join(eye.at(x * w * .45, 0, z * h * .45) for x in (-1, 1) for z in (-1, 1))
    for _ in range(parts):
        small = _smd(rng, min(w, h) * .05)
        g += small.stand("front").at(rng.uniform(-hw, hw) * .85, -t, rng.uniform(-hh, hh) * .85)
    return g


def _trace(rng, hw, hh, s, lift):
    """One etched track: straight, 45-degree jog, straight, with a via at both ends."""
    vert = rng.random() < .5
    lu, lv = (hh, hw) if vert else (hw, hh)
    wd = s * rng.choice((.006, .006, .01, .016))
    u0, v0 = rng.uniform(-lu, lu * .3), rng.uniform(-lv, lv) * .9
    a, j, b = rng.uniform(.1, .5) * lu, rng.uniform(-.25, .25) * lv, rng.uniform(.1, .6) * lu
    if abs(v0 + j) > lv:
        j = -j
    pts = [(u0, v0), (u0 + a, v0), (u0 + a + abs(j), v0 + j), (min(u0 + a + abs(j) + b, lu), v0 + j)]
    lo = [(u, v - wd) for u, v in pts]
    hi = [(u, v + wd) for u, v in reversed(pts)]
    p = lo + hi
    if vert:
        p = [(v, u) for u, v in reversed(p)]
        pts = [(v, u) for u, v in pts]
    g = poly(p, "gold_pin" if rng.random() < .22 else "teal", lift)
    via = disc(wd * 2, "gold_pin", 8, lift + .0004)
    return g + via.at(pts[0][0], 0, pts[0][1]) + via.at(pts[-1][0], 0, pts[-1][1])


def _smd(rng, s):
    kind = rng.random()
    if kind < .5:
        w = s * rng.uniform(.7, 1.1)
        c = rng.choice(("sepia", "graphite", "bone"))
        g = box(w * .6, s * .5, s * .35, .001, 1, c) + row(box(w * .22, s * .52, s * .37, .001, 1, "steel"), 2, (w * .8, 0, 0))
        return g.at(0, 0, s * .18).rz(rng.choice((0, 90)))
    if kind < .8:
        return capacitor(s * .45, s * rng.uniform(.9, 1.6), rng.choice(("graphite", "teal", "oxblood")), seg=12)
    return chip_dip(8, s * 2.4, s * 1.4, s * .5, leg=s * .3).rz(rng.choice((0, 90)))


def ram_stick(w=0.5, h=0.12, chips=8, mat="pcb_green", label_text=None):
    """Memory module, component side facing -Y, gold contacts along the bottom, bottom at z=0."""
    t = .012
    o = [(-w / 2, 0), (-w * .06, 0), (-w * .06, h * .1), (-w * .03, h * .1), (-w * .03, 0), (w / 2, 0), (w / 2, h),
         (-w / 2, h)]
    g = slab(o, t, .002, seg=1, mat=mat)
    c = box(w / chips * .72, .014, h * .5, .002 if h > .08 else 0, 1, "graphite").at(0, -t - .006, h * .55)
    g += row(c, chips, (w / chips * .97, 0, 0))
    g += row(quad(w / 44, h * .13, "gold_pin", 0, h * .08, t + LIFT), 26, (w / 28, 0, 0))
    if label_text:
        g += (quad(w * .4, h * .3, "label") + print_text(label_text, h * .2)).at(0, -t - .0145, h * .55)
    return g


def slot(w=0.55, d=0.05, h=0.06, mat="graphite", latches=True):
    """Expansion or memory slot standing on the board, long side on X."""
    g = box(w, d, h, .004, 1, mat).at(0, 0, h / 2) + quad(w * .94, d * .3, "black_glass").face("top").at(0, 0, h)
    g += row(quad(w * .012, d * .5, "gold_pin").face("top").at(0, 0, h + .001), 20, (w * .046, 0, 0))
    if latches:
        g += box(w * .03, d * .8, h * 1.5, .004, 1, "bone").at(w * .515, 0, h * .8).both()
    return g


def pin_header(nx=5, ny=2, pitch=0.026, h=0.07, mat="graphite"):
    """Block of square gold pins."""
    g = box(nx * pitch, ny * pitch, pitch * .9, .002, 1, mat).at(0, 0, pitch * .45)
    p = box(pitch * .26, pitch * .26, h, pitch * .06, 1, "gold_pin").at(0, 0, h / 2)
    return g + grid(p, nx, ny, (pitch, 0, 0), (0, pitch, 0))


def jumper_cap(s=0.03, mat="teal"):
    """Little two-pin jumper."""
    return box(s * 1.9, s, s * 1.7, s * .12, 1, mat).at(0, 0, s * .85) + row(
        quad(s * .4, s * .4, "black_glass").face("top").at(0, 0, s * 1.7), 2, (s * .9, 0, 0))


def crystal(w=0.09, mat="steel"):
    """Metal-can oscillator."""
    return slab(rect2(w, w * .4, w * .19, 4), w * .3, w * .03, seg=1, mat=mat).face("top").at(0, 0, .006) + slab(
        rect2(w * 1.1, w * .48, w * .22, 4), .006, .001, seg=1, mat=mat).face("top")


def coin_cell(r=0.07, text="+"):
    """Backup battery in a clip holder."""
    g = ringcyl(r * 1.18, r * .9, r * .2, r * .03, 24, "graphite") + cyl(r, r * .3, r * .04, 24, "steel")
    g += box(r * .35, r * 1.1, r * .05, .001, 1, "brass").at(0, r * .7, r * .34)
    return g + print_text(text, r * .9, "dark_steel").face("top").at(0, -r * .2, r * .3)


def transistor(s=0.05, mat="graphite", legs=0.05):
    """Power transistor with a steel tab."""
    g = box(s, s * .4, s, s * .06, 1, mat).at(0, 0, legs + s / 2) + slab(
        rect2(s * .95, s * .5, .003, 1), s * .1, .001, [circle2(s * .13, 10)], 1, "steel").at(0, s * .2, legs + s * 1.2)
    return g + row(box(s * .1, s * .06, legs + .004, 0, 1, "steel").at(0, 0, legs / 2), 3, (s * .33, 0, 0))


def solder_blob(r=0.02):
    """Cone of solder on z=0; also a good foot for wire legs."""
    return lathe([(r, 0), (r * .8, r * .25), (r * .35, r * .7), (0, r * .85)], 10, "steel", sharp=80)
