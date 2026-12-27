"""Office props used by the shared, anomaly and junk card scenes. No cards are registered here."""
import math

from cardkit import k


def staple(w=.3, h=.26, r=.022, mat="steel"):
    """One wire staple, points down at z=0."""
    leg = k.cyl(r, h, r * .5, 8, mat, r2=r)
    tip = k.cyl(r * .2, r * 2.4, 0, 8, mat, r2=r).at(0, 0, -r * 2.4)
    bar = k.cyl(r, w + 2 * r, r * .5, 8, mat).stand("left").at(-w / 2 - r, 0, h)
    return (leg + tip).at(w / 2, 0, 0) + (leg + tip).at(-w / 2, 0, 0) + bar


def arm(s=.4, pose="fist", mat="orange", length=.8, cuff="graphite", sleeve="cloth_dark"):
    """Gloved hand with a cuff and a sleeve running down from the wrist."""
    g = k.hand(s, pose, mat, "graphite") + k.cyl(s * .44, s * .22, s * .05, 18, cuff).at(0, 0, -s * .2)
    return g + k.cyl(s * .55, length, s * .05, 18, sleeve, r2=s * .4).at(0, 0, -s * .18 - length)


def envelope(w=1.0, name="FIRSTNAME", back=False, mat="paper"):
    """Letter facing -Y, centred. back=True shows the flap instead of the address."""
    h = w * .62
    g = k.slab(k.rect2(w, h, w * .015, 2), w * .03, w * .006, mat=mat)
    y = -w * .03
    if back:
        flap = k.slab([(-w * .49, h * .49), (0, -h * .08), (w * .49, h * .49)], w * .02, w * .004, mat="label")
        seal = k.cyl(w * .07, w * .03, w * .01, 18, "oxblood").stand("front")
        return g + flap.at(0, y, 0) + seal.at(0, y - w * .015, -h * .06)
    stamp = k.quad(w * .15, w * .18, "oxblood") + k.quad(w * .11, w * .14, "label", lift=.002)
    lines = k.quad(w * .42, h * .035, "graphite", 0, -h * .2) + k.quad(w * .3, h * .035, "graphite", -w * .06, -h * .31)
    return g + (stamp.at(w * .37, 0, h * .29) + k.print_text(name, w * .115, "graphite").at(0, 0, -h * .02) + lines).at(0, y - .001, 0)


def mug(r=.3, h=.56, mat="bone"):
    """Straight mug on z=0, handle towards +X."""
    g = k.lathe([(r * .9, 0), (r, r * .1), (r, h - .02), (r * .97, h), (r * .88, h), (r * .86, h * .12), (0, h * .1)], 32, mat, edge=(3,))
    grip = k.tube([(r * .95, 0, h * .8), (r * 1.55, 0, h * .78), (r * 1.6, 0, h * .3), (r * .95, 0, h * .2)], r * .13, 10, mat)
    return g + grip


def tie(l=.6, mat="oxblood"):
    """Necktie hanging from the origin, facing -Y."""
    knot = k.slab([(-.11 * l, 0), (-.07 * l, -.16 * l), (.07 * l, -.16 * l), (.11 * l, 0)], .06 * l, .015 * l, mat=mat)
    blade = k.slab([(-.06 * l, -.15 * l), (-.15 * l, -.84 * l), (0, -l), (.15 * l, -.84 * l), (.06 * l, -.15 * l)], .04 * l, .01 * l, mat=mat)
    return knot + blade


def chair(seat="teal", frame="graphite"):
    """Swivel chair, seat at about z=.55, facing -Y."""
    star = k.ring(k.box(.06, .36, .05, .015, mat=frame).at(0, -.18, .13) + k.caster(.11).at(0, -.35, 0), 5, "z", 18)
    g = star + k.cyl(.045, .36, .01, 14, "steel").at(0, 0, .12) + k.box(.3, .3, .05, .01, mat=frame).at(0, 0, .48)
    g += k.box(.62, .6, .13, .05, 3, seat).at(0, 0, .57)
    back = k.box(.56, .11, .62, .05, 3, seat, taper=(.86, .9)).at(0, .33, 1.05)
    g += back + k.tube([(0, .1, .49), (0, .4, .5), (0, .42, .9)], .03, 8, frame)
    for s in (-1, 1):
        g += k.tube([(s * .3, .05, .55), (s * .4, .05, .62), (s * .4, .05, .8)], .022, 8, frame)
        g += k.box(.08, .36, .04, .015, mat=frame).at(s * .4, 0, .82)
    return g


def leaf(l=.8, w=.16, droop=.5, mat="pcb_green"):
    """Broad plastic leaf growing up from the origin and falling over towards -Y."""
    path = [(0, -droop * t * t * l, l * t * (1 - .45 * droop * t)) for t in (i / 12 for i in range(13))]
    prof = [(-1, .1), (0, -.02), (1, .1), (1, .13), (0, .02), (-1, .13)]
    blade = k.sweep([(x * w, z * w) for x, z in prof], path, mat, up=(0, -1, .3),
                    size=lambda t: (max(.05, math.sin(math.pi * min(1, .12 + t * .88)) ** .7), 1))
    return blade


def keyboard(w=1.3, mat="putty", missing=()):
    """Full keyboard lying flat, front edge towards -Y."""
    s = w / 11.5
    rows = ("1234567890", "QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM")
    return k.box(w, s * 5.2, s * .6, s * .2, mat=mat).at(0, 0, s * .3) + k.keyboard_rows(rows, s, .25, 2, missing).at(0, 0, s * .55)


def tower_block(h=1.9, w=.75, d=.8, units=9, mat="putty"):
    """Equipment rack standing on z=0."""
    g = k.box(w, d, h, .02, mat="graphite").at(0, 0, h / 2)
    uh = (h - .14) / units
    for i in range(units):
        kind = ("vent", "blank", "optical", "vent", "floppy")[i % 5]
        g += k.bay_blank(w * .88, uh * .86, mat if i % 4 != 2 else "putty_dark", kind).at(0, -d / 2, .07 + uh * (i + .5))
        g += k.led(.016, "led_red" if i % 3 else "led_amber").at(w * .37, -d / 2 - .012, .07 + uh * (i + .5))
    return g


def sheet(w, h, title=None, lines=6, bar=None, mat="paper", t=.012, seed=1):
    """Stiff printed page facing -Y, centred."""
    return k.slab(k.rect2(w, h, .01, 1), t, .002, mat=mat) + k.label(w * .9, h * .92, title, mat=mat, lines=lines, bar=bar, seed=seed).at(0, -t, 0)


def spokes(n, r0, r1, w=.03, mat="oxblood", start=0.0, arc=360.0):
    """Impact lines around the origin, in the XZ plane facing -Y."""
    return k.ring(k.hull([(r0, 0, 0), (r1, 0, w), (r1, 0, -w), (r1, .02, 0)], 0, mat=mat), n, "y", start, arc)


def mouse(l=1.0, mat="putty", cord=None):
    """Two-button mouse pointing to -Y on z=0, with button seams that survive the print. cord: points for the cable."""
    w, h = l * .58, l * .34
    side = [(-w * .5, h * .12), (-w * .49, h * .45), (-w * .42, h * .78), (-w * .3, h * .95), (-w * .14, h)]
    across = [(x, -l * .08, z) for x, z in side] + [(-x, -l * .08, z) for x, z in reversed(side)]
    split = [(0, -l * .08, h), (0, -l * .22, h), (0, -l * .33, h * .95), (0, -l * .428, h * .78), (0, -l * .49, h * .45)]
    g = k.mouse_body(l, mat) + k.tube(across, l * .014, 6, "black_glass", 0) + k.tube(split, l * .014, 6, "black_glass", 0)
    return g + k.tube([(0, -l * .48, h * .3), *cord], l * .035, 10, "rubber") if cord else g


def blaze(h=1.0, turn=0.0):
    """Flat cartoon flame standing on z=0, facing -Y: orange tongue with a white-hot heart."""
    out = [(-.05, 0), (.2, .03), (.34, .18), (.36, .36), (.29, .58), (.23, .42), (.17, .6), (.13, .8), (0, 1.0), (.01, .78),
           (-.09, .6), (-.17, .42), (-.22, .64), (-.34, .42), (-.37, .24), (-.28, .08)]
    core = [(x * .55, .03 + z * .5) for x, z in out]
    g = k.slab([(x * h, z * h) for x, z in out], .09 * h, 0, mat="orange")
    return (g + k.slab([(x * h, z * h) for x, z in core], .03 * h, 0, mat="led_white").at(0, -.09 * h, 0)).rz(turn)


def moods(w, mood="sad"):
    """Eyes and mouth for a lit monitor of width w: dark shapes that sit just in front of the glass at y=0."""
    r, y = w * .055, -.012
    g = k.Geo.join(*[k.slab(k.circle2(r, 16, s * w * .16, w * .07), .008, 0, mat="black_glass").at(0, y, 0) for s in (-1, 1)])
    bow = {"sad": -1, "glad": 1, "flat": 0}[mood]
    lips = [(w * .13 * t, y - .004, -w * .13 - bow * w * .05 * (1 - t * t)) for t in (-1, -.5, 0, .5, 1)]
    brows = [k.box(w * .12, .008, w * .025, 0, 1, "black_glass").rot(y=s * 22 * -bow).at(s * w * .17, y, w * .18) for s in (-1, 1)] if bow < 0 else []
    return g + k.tube(lips, w * .014, 6, "black_glass") + k.Geo.join(*brows)


def bold(words, size, mat="graphite", depth=.008):
    """Heavy lettering, back on y=0. Single-weight text gets lost between the halftone dots on a tilted page."""
    d = size * .028
    return k.Geo.join(*[k.text(words, size, depth, mat).at(x, 0, z) for x, z in ((-d, 0), (d, 0), (0, d), (0, -d))])
