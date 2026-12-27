"""Hardware: the big boss and shop pieces."""
import math

import kit as k
from items.shapes import bold_floppy, item, padlock, show

np = k.np


@item("overspec_psu")
def overspec_psu():
    """Power supply with more cables than anybody has asked for."""
    g = k.box(1.0, .72, .62, .035, 3, "graphite").at(0, 0, .31)
    g += k.slab(k.circle2(.25, 36), .02, .004, seg=1, mat="toner", back=False).at(-.20, -.36, .32) + k.fan(.46, .05, 7, "graphite", "dark_steel", shroud=False, hub_label=None, thick=.01).at(-.20, -.365, .32)
    g += k.fan_guard(.25, 4, .011, "steel").at(-.20, -.42, .32)
    g += k.slab(k.rect2(.40, .30, .02, 2), .012, .003, seg=1, mat="orange", back=False).at(.24, -.36, .38) + k.print_text("1200W", .125, "bone").at(.24, -.373, .40) + k.quad(.28, .03, "bone", .24, .29, .3735)
    lab = k.slab(k.rect2(.56, .40, .02, 2), .008, .002, seg=1, mat="label", back=False) + k.poly([(.03, .16), (-.11, -.02), (-.01, -.02), (-.05, -.16), (.11, .04), (.01, .04)][::-1], "oxblood", .010)
    g += lab.face("top").at(0, 0, .62)
    mats = ("yellowed", "oxblood", "teal", "orange", "bone", "graphite", "copper")
    for i, m in enumerate(mats):
        y, z = -.22 + (i % 3) * .13, .16 + (i // 3) * .13
        end = (.86 + .10 * math.sin(i * 2.1), -.30 + .11 * i, .02 + .10 * (i % 2))
        g += k.tube([(.48, y, z), (.64, y - .02, z + .10), (.80, (y + end[1]) / 2, z + .04 + .05 * (i % 3)), end], .036, 9, m)
        g += k.box(.12, .09, .09, .012, 1, "bone" if m != "bone" else "graphite").rz(-20 + i * 9).at(*end)
    return show(g, -4, 6)


@item("glued_case")
def glued_case():
    """Sealed box. The seal came out of a tube."""
    g = k.box(1.0, .70, .66, .04, 3, "graphite").at(0, 0, .33) + k.box(1.02, .72, .17, .04, 3, "graphite").at(0, 0, .755)
    g += k.box(1.03, .73, .055, .02, 2, "yellowed").at(0, 0, .665)
    runs = ((-.40, .30, .055), (-.24, .13, .045), (-.08, .42, .062), (.10, .18, .048), (.24, .34, .055), (.41, .12, .05))
    for x, l, r in runs:
        g += k.lathe([(0, -r * 1.25), (r * .8, -r * .9), (r * 1.25, 0), (r * .85, r * 1.6), (r * .8, l), (r * 1.5, l + .05), (0, l + .05)], 16, "yellowed", sharp=85).scale(1, .55, 1).at(x, -.365, .65 - l)
    for y, l in ((-.20, .22), (.04, .36), (.24, .14)):
        g += k.lathe([(0, -.07), (.045, -.05), (.066, 0), (.045, .09), (.043, l), (.08, l + .05), (0, l + .05)], 14, "yellowed", sharp=85).scale(.55, 1, 1).at(.515, y, .65 - l)
    g += k.slab(k.rect2(.30, .14, .02, 2), .008, .002, seg=1, mat="oxblood", back=False).at(.26, -.36, .13) + k.print_text("NO.", .10, "bone").at(.26, -.369, .13)
    return show(g, 4, 4)


@item("rolling_archive")
def rolling_archive():
    """Mobile shelving. Turn the wheel, mind your fingers."""
    w, d, h = .74, .60, 1.06
    g = k.box(.07, d, h, .02, 2, "teal").at(-w / 2, 0, h / 2 + .08) + k.box(.07, d, h, .02, 2, "teal").at(w / 2, 0, h / 2 + .08)
    g += k.Geo.join(k.box(w, d - .02, .045, .008, 1, "teal").at(0, 0, z) for z in (.12, .46, .80, 1.12)) + k.box(w, .03, h, 0, 1, "graphite").at(0, .26, h / 2 + .08)
    cols = ("oxblood", "bone", "yellowed", "graphite", "bone", "orange", "putty")
    for r, z in enumerate((.145, .485, .825)):
        for i in range(6):
            tall = .22 + .035 * ((i * 5 + r * 3) % 3)
            g += k.box(.088, .40, tall, .010, 1, cols[(i + r * 2) % 7]).at(-.255 + i * .102, -.06, z + tall / 2)
    side = k.torus(.21, .030, 36, 10, "bone").stand("front") + k.ring(k.box(.036, .036, .20, .008, 1, "bone").at(0, 0, .10), 3, "y") + k.cyl(.06, .09, .012, 20, "oxblood").stand("front").at(0, .02, 0)
    side += k.ring(k.sphere(.042, 14, 8, "oxblood").at(0, -.03, .21), 3, "y", 60)
    g += side.at(0, -.09, 0).face("left").at(w / 2 + .03, 0, .66)
    g += k.Geo.join(k.box(w + .30, .06, .05, .008, 1, "steel").at(.05, y, .025) for y in (-.20, .20))
    return show(g, -36, 2)


@item("half_height_rack")
def half_height_rack():
    """Four units and a lot of lamps, on castors."""
    w, d, h = .92, .58, .92
    g = k.slab(k.rect2(w, h, .03, 3), d, .015, [k.rect2(w - .13, h - .12, .01, 1)], 1, "graphite").at(0, d / 2, .66) + k.box(w - .1, .02, h - .1, 0, 1, "toner").at(0, -.10, .66)
    kinds = (("steel", "led_green"), ("putty", "led_amber"), ("teal", "led_green"), ("steel", "led_amber"))
    for i, (m, lamp) in enumerate(kinds):
        z = .96 - i * .198
        g += k.box(w - .15, .10, .175, .012, 2, m).at(0, -d / 2 + .06, z)
        f = d / 2 - .008
        g += k.Geo.join(k.sphere(.022, 10, 6, lamp if j != 2 else "led_red").at(-.32 + j * .068, -f, z + .03) for j in range(4))
        g += (k.Geo.join(k.quad(.20, .016, "toner", .20, z + dz, f + .003) for dz in (-.045, 0, .045)) if i % 2 else k.Geo.join(k.box(.075, .02, .11, .008, 1, "graphite").at(.06 + j * .09, -f, z) for j in range(4)))
        g += k.box(.03, .05, .12, .008, 1, "dark_steel").at(-.36, -f - .01, z - .01) if i == 1 else k.quad(.20, .02, "toner", -.22, z - .045, f + .003)
    wheel = k.wheel(.085, .06, "rubber", "steel") + k.box(.08, .08, .08, .01, 1, "steel").at(0, .02, .09)
    return show(g + k.Geo.join(wheel.at(x, y, .085) for x in (-.36, .36) for y in (-.20, .20)), 4, 2)


@item("mineral_oil_tank")
def mineral_oil_tank():
    """An aquarium with a computer in it. Amber, bubbling, serene."""
    w, d, h = 1.04, .56, .86
    g = k.box(w + .06, d + .06, .10, .025, 2, "graphite").at(0, 0, .05) + k.box(w, .02, .62, 0, 1, "yellowed").at(0, d / 2 - .03, .42) + k.box(.02, d - .04, .62, 0, 1, "yellowed").at(-w / 2 + .03, 0, .42)
    g += k.box(w - .06, d - .06, .02, 0, 1, "yellowed").at(0, 0, .11) + k.box(w - .05, d - .05, .025, .004, 1, "brass").at(0, 0, .74)
    board = k.slab(k.rect2(.74, .46, .02, 2), .035, .006, seg=1, mat="pcb_green") + k.fan(.25, .07, 7, "graphite", "orange", hub_label=None, thick=.01).at(-.17, -.035, .04)
    board += k.box(.20, .05, .13, .01, 1, "graphite").at(.17, -.055, .10) + k.box(.24, .06, .10, .01, 1, "steel").at(.15, -.06, -.11)
    g += board.at(0, .06, .40)
    bubbles = ((-.36, .30, .026), (-.33, .44, .034), (-.38, .60, .042), (.40, .24, .024), (.37, .40, .032), (.41, .56, .044), (.36, .67, .03))
    g += k.Geo.join(k.sphere(r, 12, 8, "bone").at(x, -.16, z) for x, z, r in bubbles)
    posts = [((x, y, .08), (x, y, h)) for x in (-w / 2, w / 2) for y in (-d / 2, d / 2)] + [((-w / 2, y, h), (w / 2, y, h)) for y in (-d / 2, d / 2)] + [((x, -d / 2, h), (x, d / 2, h)) for x in (-w / 2, w / 2)]
    g += k.Geo.join(k.segment(a, b, .022, .022, "steel", "box") for a, b in posts)
    glint = k.poly([(-.42, .22), (-.36, .22), (-.18, .62), (-.24, .62)], "led_white", 0).at(0, -d / 2 + .006, 0)
    return show(g + glint, 4, 4)


@item("storage_unit")
def storage_unit():
    """Roller door, padlock, no idea."""
    g = k.slab([(-.52, 0), (.52, 0), (.52, 1.0), (-.52, 1.0)], .44, .02, [k.rect2(.78, .84, .01, 1, 0, .42)], 2, "putty").at(0, .22, 0)
    g += k.box(1.14, .54, .09, .02, 2, "graphite").at(0, 0, 1.03) + k.box(.80, .02, .84, 0, 1, "oxblood").at(0, -.10, .42)
    g += k.Geo.join(k.cyl(.040, .78, 0, 12, "oxblood").ry(90).at(-.39, -.115, .05 + i * .082) for i in range(10))
    mark = k.text("?", .56, .05, "bone").at(0, -.155, .52)
    bar = k.box(.84, .05, .07, .012, 2, "steel").at(0, -.17, .13)
    return show(g + mark + bar + padlock(.24, "brass").at(0, -.25, .06) + k.box(.30, .02, .10, .006, 1, "label").at(.26, -.225, .92), 6, -2)


@item("fifty_pack")
def fifty_pack():
    """A brick of blank disks with a paper band round it."""
    disk = lambda m: k.slab(k.rect2(.86, .86, .04, 3), .058, .014, seg=1, mat=m).face("top")  # noqa: E731
    mats = ("graphite", "graphite", "teal", "graphite", "graphite", "oxblood", "graphite", "graphite", "yellowed", "graphite")
    rng = np.random.default_rng(3)
    g = k.Geo.join(disk(m).rz(rng.uniform(-1.5, 1.5)).at(rng.uniform(-.008, .008), 0, i * .064) for i, m in enumerate(mats))
    top = bold_floppy("graphite", "label", None).scale(.86, .58, .86).face("top").at(0, 0, .675)
    band = k.box(.34, .90, .70, .012, 1, "orange").at(-.10, 0, .345)
    num = k.print_text("50", .34, "bone").at(-.10, -.4515, .33)
    return show(g + top + band + num, 6, 8)
