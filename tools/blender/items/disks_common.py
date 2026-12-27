"""Disk icons, common shelf. Each has its own shell colour, label colour and one raised motif.

Motifs face the front with their back on y=0, centred on the label, inside about 0.70 by 0.42.
"""
import math

import kit as k
from items.shapes import BOLT, bold_floppy, flexi, item, scaled, show

TURN = (8, -10, -6)  # every disk leans the same way


def pose(g, roll=TURN[2]):
    return show(g, TURN[0], TURN[1], roll)


def flat_bar(w, h, x, z, mat, d=.022):
    return k.slab(k.rect2(w, h, min(w, h) * .12, 2, x, z), d, .005, seg=1, mat=mat, back=False)


@item("disk_rescue")
def rescue():
    """Life ring."""
    ring = k.torus(.185, .072, 36, 12, "bone").scale(1, 1, .62).stand("front")
    bands = k.ring(k.torus(.185, .076, 5, 12, "oxblood", 34).rz(-17).scale(1, 1, .64).stand("front"), 4, "y", 45)
    return pose(bold_floppy("bone", "teal", None, "steel", (ring + bands).at(0, -.03, 0)))


@item("disk_shareware")
def shareware():
    """A sheet of little coloured programs."""
    mats = ("oxblood", "yellowed", "graphite", "orange", "lavender", "brass", "teal", "oxblood", "graphite", "yellowed")
    tiles = k.Geo.join(flat_bar(.115, .145, -.29 + (i % 5) * .145, .095 - (i // 5) * .185, m) for i, m in enumerate(mats))
    return pose(bold_floppy("teal", "bone", None, "steel", tiles))


@item("disk_demoscene")
def demoscene():
    """Raster sun setting behind three mountain ranges."""
    g = k.quad(.80, .58, "toner")
    for i in range(6):
        z0 = -.04 + i * .052
        half = lambda z: math.sqrt(max(.205 ** 2 - (z - .05) ** 2, 0))  # noqa: E731
        z1 = z0 + .038 - .003 * (5 - i)
        g += k.poly([(-half(z0), z0), (half(z0), z0), (half(z1), z1), (-half(z1), z1)], "led_amber" if i > 2 else "orange", .004).at(.06, 0, 0)
    peaks = ((("lavender"), .012, [(-.40, -.29), (.40, -.29), (.40, -.06), (.26, .05), (.14, -.07), (-.04, .10), (-.20, -.05), (-.30, .02), (-.40, -.08)]),
             (("teal"), .024, [(-.40, -.29), (.40, -.29), (.40, -.15), (.28, -.18), (.12, -.05), (-.06, -.20), (-.24, -.06), (-.40, -.20)]))
    g += k.Geo.join(k.slab(p, d, .003, seg=1, mat=m, back=False) for m, d, p in peaks)
    return pose(bold_floppy("graphite", "toner", None, "dark_steel", g))


@item("disk_benchmark")
def benchmark():
    """Bars, going up, the last one off the label."""
    hs = ((.11, "teal"), (.19, "teal"), (.28, "yellowed"), (.44, "orange"))
    g = k.Geo.join(flat_bar(.125, h, -.255 + i * .17, -.20 + h / 2, m, .045) for i, (h, m) in enumerate(hs))
    return pose(bold_floppy("oxblood", "bone", None, "steel", g + k.quad(.72, .022, "graphite", 0, -.215, .004)))


@item("disk_office_wallpaper")
def office_wallpaper():
    """A meadow, tiled."""
    hill = [(-.41, -.30), (.41, -.30), (.41, .0), (.26, .055), (.08, .045), (-.12, -.03), (-.30, -.12), (-.41, -.14)]
    g = k.slab(hill, .020, .004, seg=1, mat="tarp", back=False) + k.slab([(-.41, -.30), (.41, -.30), (.41, -.20), (.10, -.10), (-.18, -.07), (-.41, -.02)], .032, .004, seg=1, mat="pcb_green", back=False)
    cloud = k.Geo.join(k.slab(k.circle2(r, 22, x, z), d, .008, seg=1, mat="bone", back=False) for x, z, r, d in ((-.20, .13, .072, .026), (-.10, .165, .095, .036), (.01, .13, .070, .030)))
    return pose(bold_floppy("putty", "teal", None, "steel", g + cloud))


@item("disk_power_profile")
def power_profile():
    """One lightning bolt. There is no other setting."""
    bolt = k.slab(scaled(BOLT, .56), .055, .006, seg=1, mat="yellowed", back=False).ry(6)
    return pose(bold_floppy("yellowed", "graphite", None, "dark_steel", bolt))


@item("disk_fan_control")
def fan_control():
    """Fan, and the slider that only goes to loud."""
    g = k.fan(.47, .07, 6, "graphite", "teal", hub_label="orange", thick=.012)
    slot = flat_bar(.045, .46, .305, 0, "graphite", .014) + k.box(.135, .06, .085, .018, 2, "orange").at(.305, -.03, .155)
    return pose(bold_floppy("frost", "label", None, "steel", g.at(-.10, 0, 0) + slot))


@item("disk_clip_art")
def clip_art():
    """Man at desk with lightning bolt."""
    man = k.slab(k.circle2(.072, 20, -.17, .13), .024, .008, seg=1, mat="graphite", back=False)
    man += k.slab(k.round2([(-.27, -.13), (-.07, -.13), (-.08, .045), (-.26, .045)], .04, 3), .024, .008, seg=1, mat="graphite", back=False)
    man += k.slab(k.rect2(.20, .042, .018, 2, -.03, -.005), .028, .008, seg=1, mat="graphite", back=False)
    desk = flat_bar(.52, .055, -.02, -.155, "sepia", .036) + flat_bar(.045, .11, -.24, -.23, "sepia", .03) + flat_bar(.045, .11, .20, -.23, "sepia", .03)
    screen = flat_bar(.16, .135, .13, -.055, "teal", .034)
    bolt = k.slab(scaled(BOLT, .31, .235, .125), .045, .010, seg=1, mat="orange", back=False)
    return pose(bold_floppy("lavender", "paper", None, "steel", man + desk + screen + bolt))


@item("disk_typing_tutor")
def typing_tutor():
    """Home row, standing proud of the label."""
    cap = lambda c, m="keycap": k.keycap(c, .25, mat=m, ink="graphite", h=.11).stand("front")  # noqa: E731
    g = k.Geo.join(cap(c, m).at(-.255 + i * .255, 0, .10) for i, (c, m) in enumerate((("A", "keycap"), ("S", "orange"), ("D", "keycap"))))
    g += k.keycap(None, .19, 3.6, "keycap", h=.09).stand("front").at(0, 0, -.145)
    return pose(bold_floppy("oxblood", "graphite", None, "steel", g))


@item("disk_car_park")
def car_park():
    """Found under a wheel."""
    sign = k.slab(k.rect2(.40, .40, .05, 4), .022, .006, seg=1, mat="teal", back=False) + k.slab(k.rect2(.34, .34, .035, 4), .026, .003, [k.rect2(.31, .31, .025, 4)], 1, "bone", False)
    sign += k.text("P", .36, .035, "bone").at(0, -.020, 0)
    tread = []
    for i in range(12):
        t = -.60 + i * .108
        for s in (1, -1):
            tread.append(k.poly([(s * .012, -.030), (s * .10, .0), (s * .10, .045), (s * .012, .015)][::s], "sepia", 0).at(0, 0, t))
    track = k.Geo.join(tread).ry(-38).at(.10, -.040, -.04)
    keep = k.Geo(p for p in track.pieces if max(abs(p.co[:, 0]).max(), abs(p.co[:, 2]).max()) < .49)
    return pose(flexi("graphite", "sepia", sign.at(-.20, 0, 0)) + keep, -10)
