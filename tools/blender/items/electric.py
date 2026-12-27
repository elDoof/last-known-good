"""Hardware: components, boards, switches and power."""
import math

import kit as k
from items.shapes import item, key, show, star, waves


@item("spare_fuse")
def spare_fuse():
    """Glass cartridge fuse with its wire showing, held by a strip of old tape."""
    cap = k.lathe([(0, 0), (.15, 0), (.175, .025), (.175, .25), (.16, .27), (0, .27)], 30, "steel", edge=(1, 3))
    g = cap.at(0, 0, -.62) + cap.at(0, 0, .35) + k.cyl(.145, .72, 0, 30, "clear_tint").at(0, 0, -.36) + k.cyl(.10, .72, 0, 24, "label").scale(1, .2, 1).at(0, .08, -.36)
    g += k.tube([(0, -.03, -.36), (.055, -.03, -.20), (-.055, -.03, -.04), (.055, -.03, .12), (0, -.03, .36)], .024, 9, "copper", 5)
    strip = [(-.46, .15), (-.24, .13), (-.17, -.08), (0, -.178), (.17, -.08), (.24, .13), (.46, .15)]
    tape = k.sweep(k.rect2(.20, .014), k.curve_pts([(x, y, 0) for x, y in strip], 5), "yellowed", up=(0, -1, .001))
    return show((g + tape.at(0, 0, .02)).ry(40), 14, -10)


@item("nail_in_the_fusebox")
def nail_in_the_fusebox():
    """White ceramic fuse holder. Where the fuse belongs there is a nail."""
    g = k.box(1.0, .30, .56, .06, 3, "bone") + k.box(.40, .10, .34, .03, 2, "graphite").at(0, -.125, 0)
    for s in (1, -1):
        g += k.box(.20, .06, .40, .012, 2, "copper").at(s * .35, -.17, 0)
        g += k.Geo.join(k.box(.17, .19, .045, .010, 1, "copper").at(s * .35, -.26, z) for z in (.10, -.10))
    nail = k.lathe([(0, -.80), (.02, -.70), (.05, -.58), (.05, .60), (.17, .61), (.17, .67), (0, .68)], 16, "dark_steel", sharp=35).ry(90)
    spark = k.slab(star(8, .15, .42), .03, .008, seg=1, mat="led_amber").at(-.36, -.40, .17)
    return show((g + nail.at(0, -.29, 0) + spark).ry(-32), 10, -14)


@item("second_hand_fan")
def second_hand_fan():
    """Case fan, yellowed, with one blade snapped short."""
    f = k.fan(1.0, .24, 7, "graphite", "yellowed", thick=.022, hub_label=None)
    blades = k.fan(1.0, .24, 7, "graphite", "yellowed", shroud=False, hub_label=None, thick=.022)
    cutter = k.box(.60, .60, .20, 0, 1, "yellowed").ry(12).at(.40, -.12, .03)
    rotor = k.Geo(p for p in blades.pieces)
    snapped = k.cut(rotor, cutter.at(.03, 0, .0))
    hub = k.cyl(.12, .012, .004, 24, "oxblood").stand("front").at(0, -.215, 0) + k.print_text("50", .11, "bone").at(0, -.229, 0)
    return show(f.only("shroud") + snapped + hub, 8, -8)


@item("bent_heatsink")
def bent_heatsink():
    """Tall fins on a copper base. Three of them have been sat on."""
    g = k.box(.96, .66, .12, .015, 2, "copper").at(0, 0, .06)
    lean = {4: 8, 5: 24, 6: 40, 7: 58}
    for i in range(8):
        fin = k.box(.045, .62, .66, .008, 1, "steel").at(0, 0, .33)
        a = lean.get(i, 0)
        fin = fin.subdivide(3).warp(lambda c, a=a: _curl(c, a, .66)) if a else fin
        g += fin.at(-.42 + i * .12, 0, .11)
    return show(g, 6, 10)


def _curl(c, deg, length):
    """Bend a fin standing on z=0 sideways, more towards the top."""
    out, a = c.copy(), math.radians(deg)
    t = (c[:, 2] / length).clip(0, 1)
    ang = a * t ** 1.5
    out[:, 0] = c[:, 0] * k.np.cos(ang) + length * t * k.np.sin(ang * .62)
    out[:, 2] = length * t * k.np.cos(ang * .72) - c[:, 0] * k.np.sin(ang)
    return out


@item("boot_delay_jumper")
def boot_delay_jumper():
    """Three gold pins, and a jumper cap on two of them."""
    g = k.box(1.0, .40, .20, .03, 2, "graphite").at(0, 0, .10)
    g += k.Geo.join(k.box(.10, .10, .78, .02, 2, "gold_pin", taper=(.8, .8)).at(x, 0, .56) for x in (-.32, 0, .32))
    cap = k.box(.58, .34, .46, .05, 3, "teal").at(.16, 0, .62) + k.box(.30, .10, .14, .03, 2, "teal").at(.16, 0, .90)
    cap += k.box(.40, .02, .10, .008, 1, "bone").at(.16, -.17, .62)
    return show(g + cap, 6, 6)


@item("bent_pin")
def bent_pin():
    """Chip seen from above. One leg has gone its own way."""
    g = k.slab(k.rect2(.50, .98, .03, 3), .17, .03, seg=2, mat="graphite")
    g += k.slab(k.circle2(.055, 18, 0, .40), .004, .001, seg=1, mat="putty", back=False).at(0, -.17, 0)
    g += k.print_text("4 LEGS", .10, "putty").ry(-90).at(.05, -.172, -.06) + k.quad(.03, .50, "putty", -.09, -.06, .172)
    for s in (1, -1):
        for i, z in enumerate((.36, .12, -.12, -.36)):
            if s > 0 and i == 1:
                continue
            g += k.box(.16, .05, .11, .01, 1, "steel").at(s * .31, -.08, z) + k.box(.05, .16, .11, .01, 1, "steel").at(s * .39, -.02, z)
    bent = [(.24, -.08, .12), (.36, -.09, .12), (.47, -.12, .20), (.52, -.16, .36), (.50, -.18, .50)]
    g += k.sweep(k.rect2(.11, .05, .01, 1), k.curve_pts(bent, 5), "gold_pin", up=(0, -1, 0))
    return show(g, 10, -10)


@item("grounding_plate")
def grounding_plate():
    """Copper plate, earth symbol, a fat bolted lead."""
    g = k.slab(k.round2([(-.48, -.48), (.48, -.48), (.48, .48), (-.48, .48)], .06, 4), .07, .015, mat="copper")
    f = -.07
    bar = lambda w, z: k.box(w, .05, .075, .014, 2, "graphite").at(-.06, f - .015, z)  # noqa: E731
    g += bar(.60, -.02) + bar(.38, -.16) + bar(.17, -.30) + k.box(.075, .05, .26, .014, 2, "graphite").at(-.06, f - .015, .12)
    g += k.cyl(.10, .03, .006, 6, "steel").stand("front").at(-.06, f - .02, .28) + k.cyl(.065, .06, .01, 18, "steel").stand("front").at(-.06, f - .03, .28)
    lead = [(-.06, f - .05, .28), (.10, f - .07, .33), (.28, f - .10, .30), (.44, f - .10, .12), (.56, f - .06, -.10), (.60, f - .02, -.40)]
    g += k.tube(lead, .052, 12, "teal", 6) + k.cyl(.075, .16, .012, 14, "brass").aim((1, -.05, .32)).at(-.02, f - .05, .29)
    g += k.Geo.join(k.disc(.032, "black_glass", 14).at(x, f, z) for x, z in ((-.40, .40), (.40, .40), (-.40, -.40), (.40, -.40)))
    return show(g, 8, -8)


@item("seven_segment")
def seven_segment():
    """A single digit doing its best."""
    g = k.box(.84, .22, 1.12, .04, 3, "graphite") + k.slab(k.rect2(.76, 1.04, .03, 3), .02, .005, seg=1, mat="black_glass", back=False).at(0, -.11, 0)
    w, h, t = .50, .84, .135
    bar = lambda ln: [(-ln / 2, 0), (-ln / 2 + t / 2, -t / 2), (ln / 2 - t / 2, -t / 2), (ln / 2, 0), (ln / 2 - t / 2, t / 2), (-ln / 2 + t / 2, t / 2)]  # noqa: E731
    lit = {"a": (0, h / 2, 0), "b": (w / 2, h / 4, 1), "c": (w / 2, -h / 4, 1)}
    dark = {"g": (0, 0, 0), "d": (0, -h / 2, 0), "f": (-w / 2, h / 4, 1), "e": (-w / 2, -h / 4, 1)}
    for group, m, d in ((lit, "led_red", .030), (dark, "dark_steel", .004)):
        for x, z, up in group.values():
            seg = k.slab(bar((h / 2 if up else w) - .03), d, d * .3, seg=1, mat=m, back=False)
            g += (seg.ry(90) if up else seg).at(x, -.13, z)
    pins = k.Geo.join(k.box(.07, .06, .16, .01, 1, "gold_pin").at(x, .02, z) for x in (-.26, 0, .26) for z in (-.62, .62))
    return show(g + pins, 10, -8)


@item("turbo_button")
def turbo_button():
    """One big square button in a beige bezel, lamp lit."""
    g = k.slab(k.rect2(1.0, 1.0, .10, 5), .16, .03, [k.rect2(.70, .58, .06, 4, 0, .08)], 3, "putty")
    g += k.box(.72, .06, .60, .01, 1, "graphite").at(0, -.03, .08)
    g += k.slab(k.rect2(.64, .52, .07, 5), .24, .045, seg=3, mat="orange").at(0, -.04, .08)
    g += k.text("TURBO", .165, .012, "bone").at(0, -.28, .08)
    g += k.box(.24, .03, .07, .012, 2, "led_amber").at(0, -.165, -.355)
    return show(g, 6, -10)


@item("hot_plate")
def hot_plate():
    """Soup simmering on a graphics card."""
    card = k.box(1.06, .52, .05, .01, 1, "pcb_green").at(0, 0, .05) + k.box(.92, .46, .10, .02, 2, "graphite").at(.02, 0, .12)
    card += k.Geo.join(k.torus(r, .022, 30, 8, "led_red").at(-.02, 0, .175) for r in (.13, .21))
    card += k.box(.03, .62, .30, .006, 1, "steel").at(-.54, 0, .10)
    card += k.Geo.join(k.box(.045, .02, .05, .004, 1, "gold_pin").at(-.20 + i * .065, -.27, .03) for i in range(9))
    pot = k.lathe([(0, .19), (.23, .19), (.26, .22), (.27, .52), (.295, .54), (.27, .56), (.245, .53), (.24, .48), (0, .47)], 36, "steel", edge=(1, 3), sharp=40)
    pot += k.disc(.245, "orange", 30).face("top").at(-0, 0, .505)
    pot += k.Geo.join(k.torus(.07, .022, 10, 8, "graphite", 180).rz(-90 if s > 0 else 90).at(s * .27, 0, .46) for s in (1, -1))
    return show(card + pot.at(-.02, 0, 0) + waves(3, .30, .13, .026, "bone", .04).at(-.02, 0, .56), 4, 6)


@item("blank_slot_cover")
def missing_slot_cover():
    """Expansion slots at the back of a case. One cover short."""
    g = k.slab(k.rect2(1.0, 1.0, .05, 4), .12, .02, [k.rect2(.74, .145, .015, 2, -.03, z) for z in (.33, .11, -.11, -.33)], 2, "putty")
    g += k.box(.90, .02, .90, .004, 1, "toner").at(0, .0, 0)
    for z in (.33, -.11, -.33):
        g += k.box(.76, .03, .15, .008, 1, "steel").at(-.03, -.115, z) + k.box(.11, .05, .16, .008, 1, "steel").at(.40, -.125, z)
        g += k.screw(.042, "dark_steel").at(.405, -.15, z)
    g += k.disc(.028, "toner", 14).at(.405, -.121, .11)
    return show(g, 6, -8)


@item("capacitor_bank")
def capacitor_bank():
    """Six big cans bolted to copper bars."""
    can = k.lathe([(.0, 0), (.145, 0), (.155, .02), (.155, .60), (.145, .63), (0, .63)], 26, ["teal"] * 4 + ["steel"], edge=(1, 3))
    can += k.box(.05, .02, .52, .004, 1, "bone").at(-.06, -.148, .31)
    g = k.Geo.join(can.at(x, y, .10) for x in (-.34, 0, .34) for y in (-.17, .17))
    g += k.box(1.10, .74, .10, .02, 2, "graphite").at(0, 0, .05)
    for y in (-.17, .17):
        g += k.box(.98, .10, .035, .008, 1, "copper").at(0, y, .765)
        g += k.Geo.join(k.bolt(.045, .035, "steel").at(x, y, .78) for x in (-.34, 0, .34))
    return show(g, 6, 8)


@item("bad_ram_stick")
def bad_ram_stick():
    """Memory module. One chip has started to improvise."""
    g = k.slab([(-.58, -.30), (-.10, -.30), (-.10, -.22), (-.03, -.22), (-.03, -.30), (.58, -.30), (.58, .32), (-.58, .32)], .07, .014, seg=2, mat="pcb_green")
    g += k.Geo.join(k.box(.066, .014, .13, .004, 1, "gold_pin").at(x, -.072, -.225) for x in [-.525 + i * .093 for i in range(5)] + [.035 + i * .093 for i in range(6)])
    for i, x in enumerate((-.385, 0, .385)):
        g += k.box(.31, .09, .34, .018, 2, "magenta" if i == 1 else "graphite").at(x, -.11, .09)
    crack = [(-.05, .17), (.03, .06), (-.03, .01), (.07, -.17), (.0, -.03), (.055, .03), (.0, .17)]
    g += k.poly([(p[0], p[1] + .09) for p in crack][::-1], "toner", .1565)
    smoke = k.tube([(.05, -.10, .28), (-.01, -.10, .42), (.10, -.10, .55), (.03, -.10, .70)], .055, 11, "toner", 6, size=lambda t: .45 + .95 * t)
    return show(g.ry(-14) + smoke, 12, -8)


@item("gold_contacts")
def gold_contacts():
    """The business end of an expansion card, close up."""
    out = [(-.5, -.42), (.12, -.42), (.12, -.10), (.22, -.10), (.22, -.42), (.5, -.42), (.5, .42), (-.5, .42)]
    g = k.slab(out, .09, .02, seg=2, mat="pcb_navy")
    g += k.Geo.join(k.slab(k.rect2(.095, .40, .03, 3), .025, .008, seg=1, mat="gold_pin", back=False).at(x, -.09, -.20) for x in (-.41, -.285, -.16, -.035, .30, .425))
    g += k.Geo.join(k.box(.022, .008, .26, 0, 1, "gold_pin").at(x, -.092, .12) for x in (-.41, -.285, -.16, -.035, .30, .425))
    g += k.Geo.join(k.cyl(.036, .008, .002, 16, "gold_pin").stand("front").at(x, -.09, z) for x, z in ((-.41, .27), (-.285, .33), (-.16, .27), (-.035, .33), (.30, .27), (.425, .33)))
    return show(g, 10, -10, -8)


@item("lever_socket")
def lever_socket():
    """Zero-force chip socket, lever up, chip waiting above it."""
    g = k.box(.94, .94, .16, .03, 2, "bone").at(0, 0, .08) + k.box(.60, .60, .03, .01, 1, "graphite").at(-.04, 0, .165)
    g += k.grid(k.box(.045, .045, .02, 0, 1, "gold_pin"), 7, 7, (.078, 0, 0), (0, .078, 0)).at(-.04, 0, .185)
    lever = k.tube([(.43, .40, .16), (.43, .36, .20), (.43, .16, .66), (.43, .08, .84), (.52, .06, .90)], .030, 10, "steel", 3)
    chip = k.box(.62, .62, .07, .012, 1, "pcb_green").at(-.04, 0, .52) + k.box(.36, .36, .06, .015, 2, "steel").at(-.04, 0, .575)
    pins = k.grid(k.box(.026, .026, .08, 0, 1, "gold_pin"), 7, 7, (.078, 0, 0), (0, .078, 0)).at(-.04, 0, .45)
    return show(g + lever + chip + pins, 4, 12)


@item("panic_button")
def panic_button():
    """Red mushroom on a yellow box."""
    g = k.box(.90, .90, .34, .06, 3, "yellowed").at(0, 0, .17) + k.cyl(.36, .045, .012, 40, "graphite").at(0, 0, .335)
    g += k.cyl(.20, .12, .01, 30, "steel").at(0, 0, .37)
    cap = [(0, .46), (.29, .46), (.345, .485), (.365, .535)]
    cap += [(.365 * math.cos(a), .535 + .20 * math.sin(a)) for a in (math.pi / 2 * i / 9 for i in range(1, 9))] + [(0, .735)]
    g += k.lathe(cap, 44, "oxblood", sharp=75)
    g += k.Geo.join(k.screw(.05, "steel").face("top").at(x, y, .34) for x in (-.36, .36) for y in (-.36, .36))
    return show(g, 6, 14)


@item("key_switch")
def key_switch():
    """Front panel lock with the key in it, and the only other key hanging off the ring."""
    g = k.slab(k.rect2(1.0, 1.0, .10, 5), .10, .025, seg=3, mat="putty")
    g += k.ringcyl(.27, .19, .10, .02, 40, "steel", True).stand("front").at(0, -.10, .16) + k.cyl(.20, .05, .01, 36, "dark_steel").stand("front").at(0, -.10, .16)
    tick = k.quad(.035, .09, "graphite", 0, .335, .102)
    g += tick.ry(-50).at(0, 0, .16) + tick.ry(50).at(0, 0, .16) + k.poly(k.circle2(.038, 18, .36, .36), "led_green", .104)
    stem = k.box(.055, .26, .13, .012, 2, "brass").at(0, -.22, .16)
    loop = k.torus(.115, .020, 28, 8, "steel").ry(90)
    hanging = key(.74, "brass", .06).ry(-9).at(.03, -.36, -.27)
    return show(g + stem + loop.rz(28).at(0, -.33, .10) + hanging, 8, -8)
