"""Hardware: bins, trays, drawers, drives, racks and other boxes."""
import math

import kit as k
from items.shapes import bold_cd, bold_floppy, drop, flame, flat, item, jet2, key, padlock, show

np = k.np


@item("plastic_tote")
def plastic_tote():
    """Storage tub, lid from somebody else's tub."""
    lvl = lambda w, d, z: (k.rect2(w, d, .09, 5), (0, 0, z))  # noqa: E731
    g = k.loft([lvl(.86, .58, 0), lvl(.90, .62, .03), lvl(1.0, .70, .52), lvl(1.06, .76, .53), lvl(1.06, .76, .58), lvl(.98, .68, .58)], "teal", sharp=40)
    g += k.Geo.join(k.box(.05, .03, .36, .01, 1, "teal").at(x, -.342, .28) for x in (-.38, -.29, .29, .38)) + k.box(.40, .02, .17, .004, 1, "label").rx(-5).at(0, -.350, .29)
    lid = k.slab(k.rect2(1.12, .80, .08, 5), .09, .025, seg=3, mat="oxblood").face("top") + k.slab(k.rect2(.84, .54, .06, 4), .035, .012, seg=2, mat="oxblood", back=False).face("top").at(0, 0, .09)
    return show(g + lid.rot(-7, 6, 13).at(.04, -.02, .64), 6, 6)


@item("disk_caddy")
def disk_caddy():
    """Locked disk box. The key is on the wrong side of the lid."""
    w, d = 1.0, .74
    g = k.box(w, d, .26, .03, 3, "putty_dark").at(0, 0, .13) + k.box(.14, .03, .12, .01, 1, "steel").at(0, -d / 2 - .01, .20) + k.disc(.022, "toner", 12, .027).at(0, -d / 2, .21)
    for i, m in enumerate(("graphite", "teal", "oxblood", "yellowed", "lavender")):
        g += bold_floppy(m, "label", None, None).scale(.66).rx(-12).at(-.06, .24 - i * .095, .48 - i * .022)
    g += key(.52, "brass", .05).ry(38).rx(-14).at(.20, -.275, .42)
    shine = lambda x, wd: k.poly([(x, .32), (x + wd, .32), (x + wd + .16, .72), (x + .16, .72)], "led_white", 0)  # noqa: E731
    glass = (shine(-.44, .055) + shine(-.355, .022)).at(0, -d / 2 + .01, 0)
    edge = [((-w / 2 + .01, -d / 2 + .02, .77), (w / 2 - .01, -d / 2 + .02, .77)), ((w / 2 - .02, -d / 2 + .02, .77), (w / 2 - .02, d / 2 - .02, .77)),
            ((-w / 2 + .02, -d / 2 + .02, .77), (-w / 2 + .02, d / 2 - .02, .77)), ((-w / 2 + .01, d / 2 - .02, .77), (w / 2 - .01, d / 2 - .02, .77))]
    edge += [((x, y, .26), (x, y, .77)) for x, y in ((-w / 2 + .02, -d / 2 + .02), (w / 2 - .02, -d / 2 + .02), (w / 2 - .02, d / 2 - .02), (-w / 2 + .02, d / 2 - .02))]
    return show(g + k.Geo.join(k.segment(a, b, .016, .016, "bone", "box") for a, b in edge) + glass, 4, 4)


@item("drip_tray")
def drip_tray():
    """Something is leaking. Something is catching it."""
    lvl = lambda w, d, z: (k.rect2(w, d, .14, 6), (0, 0, z))  # noqa: E731
    g = k.loft([lvl(.94, .70, 0), lvl(1.12, .88, .24), lvl(1.18, .94, .25), lvl(1.18, .94, .29), lvl(1.10, .86, .29), lvl(.98, .74, .16)], "graphite", sharp=40)
    g += k.slab(k.rect2(1.03, .79, .13, 6), .02, 0, seg=1, mat="teal").face("top").at(0, 0, .17)
    g += k.Geo.join(k.torus(r, .014, 32, 6, "frost").at(0, 0, .192) for r in (.12, .23, .34))
    splash = k.lathe([(.0, .19), (.075, .19), (.04, .24), (.022, .32), (.03, .36), (0, .385)], 16, "teal", sharp=80)
    return show(g + splash + drop(.115, "teal").at(0, 0, .66), 4, 12)


@item("second_drawer")
def second_drawer():
    """Two-drawer cabinet. The top one is shut and staying shut."""
    w, d, h = .82, .62, 1.0
    g = k.box(w, d, h, .03, 3, "putty_dark").at(0, 0, h / 2)
    front = k.box(w - .08, .05, .42, .02, 2, "putty") + k.box(.24, .03, .10, .01, 1, "steel").at(0, -.03, .08) + k.quad(.20, .065, "label", 0, .08, .047) + k.box(.28, .07, .045, .016, 2, "dark_steel").at(0, -.05, -.06)
    g += front.at(0, -d / 2 - .02, .74) + padlock(.15, "brass").at(.27, -d / 2 - .08, .69) + k.quad(w - .10, .40, "toner", 0, .26).at(0, -d / 2 - .001, 0)
    out = .46
    drawer = front.at(0, -d / 2 - out, .26) + k.box(w - .14, out, .03, .004, 1, "putty_dark").at(0, -d / 2 - out / 2, .10)
    drawer += k.Geo.join(k.box(.03, out, .28, .006, 1, "putty_dark").at(s * (w / 2 - .08), -d / 2 - out / 2, .23) for s in (1, -1))
    files = [k.box(w - .20, .035, .34, .006, 1, m).rx(-6).at(0, -d / 2 - .10 - i * .085, .28) + k.box(.16, .035, .08, .008, 1, m).rx(-6).at(-.18 + i * .12, -d / 2 - .095 - i * .085, .47) for i, m in enumerate(("teal", "bone", "orange", "yellowed"))]
    return show(g + drawer + k.Geo.join(files), 2, 8)


@item("junk_drawer")
def junk_drawer():
    """Kitchen-drawer archaeology."""
    w, d = 1.10, .72
    g = k.box(w, d, .04, .006, 1, "sepia").at(0, 0, .02) + k.box(w + .10, .08, .40, .03, 3, "sepia").at(0, -d / 2 - .02, .19) + k.box(w, .04, .30, .01, 1, "sepia").at(0, d / 2, .16)
    g += k.Geo.join(k.box(.045, d, .30, .01, 1, "sepia").at(s * w / 2, 0, .16) for s in (1, -1)) + k.sphere(.075, 18, 12, "brass").scale(1, .8, 1).at(0, -d / 2 - .12, .19)
    fill = k.box(w - .06, d - .06, .16, .02, 1, "cloth_dark").at(0, 0, .13)
    gear = k.slab(k.gear2(.21, 11, .2), .06, .012, [k.circle2(.07, 18)], 1, "brass").at(0, .03, 0).rot(-28, 0, 12).at(-.30, -.05, .43)
    cell = (k.cyl(.075, .30, .01, 18, "graphite") + k.cyl(.077, .10, .004, 18, "orange").at(0, 0, .20) + k.cyl(.03, .035, .004, 12, "steel").at(0, 0, .295)).ry(62).rz(24).at(-.02, -.16, .30)
    lead = k.tube([(.30 + .15 * math.cos(a) * (1 - i * .01), .06 + .13 * math.sin(a), .30 + i * .008) for i, a in enumerate(math.tau * j / 9 for j in range(20))], .033, 9, "teal", 3)
    bulb = (k.sphere(.115, 18, 12, "led_amber").at(0, 0, .12) + k.cyl(.055, .10, .008, 14, "steel").at(0, 0, -.05)).rot(24, -20, 0).at(.10, .10, .46)
    tool = (k.cyl(.05, .30, .02, 14, "oxblood") + k.cyl(.02, .30, .002, 10, "steel").at(0, 0, .30)).ry(24).rx(-12).at(.36, .12, .26)
    cap = k.keycap("?", .22, ink="oxblood").rot(26, 8, -14).at(-.08, .20, .36) + k.keycap(None, .18, mat="keycap_dark").rot(10, -26, 30).at(.40, -.22, .30)
    return flat(g + fill + gear + cell + lead + bulb + tool + cap, 18, 0)


@item("hot_swap_bay")
def hot_swap_bay():
    """Drive cage with one sled pulled while it is still running."""
    w, d, h = .86, .56, 1.0
    g = k.slab(k.rect2(w, h, .04, 3), d, .02, [k.rect2(w - .14, h - .14, .02, 2)], 2, "graphite").at(0, d / 2, 0) + k.box(w - .1, .02, h - .1, 0, 1, "toner").at(0, .10, 0)
    for i, z in enumerate((.28, 0, -.28)):
        out = -.36 if i == 1 else 0
        front = k.box(w - .17, .06, .235, .016, 2, "steel").at(0, -d / 2 + .02, z) + k.Geo.join(k.quad(.028, .13, "toner", x, z, d / 2 + .0118) for x in (-.24, -.185, -.13, -.075))
        front += k.box(.20, .05, .13, .016, 2, "orange").rx(-16 if i == 1 else 0).at(.14, -d / 2 - .02, z) + k.sphere(.026, 12, 8, "led_green" if i == 1 else "led_amber").at(.295, -d / 2 - .012, z)
        g += (front + (k.box(w - .22, .40, .19, .012, 1, "dark_steel").at(0, -.06, z) if i == 1 else k.Geo())).at(0, out, 0)
    return show(g, 0, -2)


@item("floppy_duplicator")
def floppy_duplicator():
    """A disk goes down the left slot. Two of it exist on the right."""
    g = k.box(1.12, .52, .46, .05, 4, "putty").at(0, 0, .23) + k.slab(k.rect2(.98, .28, .03, 3), .02, .006, seg=1, mat="graphite", back=False).at(0, -.26, .22)
    arrow = [(-.045, .10), (.045, .10), (.045, -.01), (.105, -.01), (0, -.12), (-.105, -.01), (-.045, -.01)]
    up = [(x, -z) for x, z in arrow][::-1]
    g += k.slab(arrow, .012, .003, seg=1, mat="led_amber", back=False).at(-.28, -.28, .22) + k.slab(up, .012, .003, seg=1, mat="led_amber", back=False).at(.28, -.28, .22)
    g += k.Geo.join(k.box(.50, .13, .03, .008, 1, "toner").at(x, 0, .462) for x in (-.275, .275))
    disk = bold_floppy("teal", "label", "oxblood").scale(.45, .62, .45)
    return show(g + disk.at(-.275, 0, .585) + disk.at(.275, 0, .70), 4, 4)


@item("thin_client")
def thin_client():
    """Hardly there. One lamp."""
    g = k.box(.13, .72, 1.12, .045, 4, "graphite").at(0, 0, .62) + k.box(.44, .62, .05, .024, 3, "bone").at(0, 0, .035) + k.box(.18, .40, .05, .02, 2, "bone").at(0, 0, .075)
    face = k.box(.135, .02, .20, .01, 1, "teal").at(0, -.36, 1.0) + k.sphere(.034, 14, 8, "led_green").at(0, -.375, .78) + k.box(.055, .02, .085, .006, 1, "steel").at(0, -.36, .34) + k.box(.055, .02, .085, .006, 1, "steel").at(0, -.36, .20)
    side = k.Geo.join(k.quad(.42, .022, "toner", 0, z) for z in (.92, .86, .80, .74)) + k.slab(k.rect2(.30, .16, .02, 2, 0, .36), .008, .002, seg=1, mat="label", back=False) + k.print_text("THIN", .09, "graphite").at(0, -.009, .36)
    return show(g + face + side.face("left").at(.0655, 0, 0), -26, -2)


@item("twin_drive_bay")
def twin_drive_bay():
    """Two drives, two trays, the same disc twice."""
    w, d = 1.10, .52
    g = k.box(w, d, .74, .03, 3, "putty_dark").at(0, .16, 0)
    for z in (.17, -.19):
        g += k.box(w - .08, .04, .30, .012, 2, "putty").at(0, -.11, z) + k.box(w - .20, .02, .10, .004, 1, "toner").at(0, -.128, z + .03)
        g += k.box(.10, .03, .05, .01, 1, "graphite").at(.40, -.135, z - .09) + k.sphere(.018, 10, 6, "led_green").at(.28, -.135, z - .09)
        g += k.box(w - .24, .52, .035, .012, 2, "graphite").at(0, -.36, z + .02) + k.box(w - .22, .035, .085, .014, 2, "putty").at(0, -.62, z + .02)
        g += bold_cd("steel", "oxblood", .30).face("top").at(0, -.34, z + .045)
    return show(g, 2, 8)


@item("blast_vent")
def blast_vent():
    """Case exhaust, reconsidered as an engine."""
    g = k.slab(k.rect2(1.0, 1.0, .08, 5), .12, .03, seg=2, mat="putty") + k.screws(.80, .80, .060, "steel").at(0, -.12, 0)
    cone = [(.28, 0), (.33, .02), (.32, .08), (.37, .17), (.44, .25), (.44, .30), (.39, .30), (.32, .18), (.26, .10), (0, .09)]
    g += k.lathe(cone, 40, ["dark_steel"] * 5 + ["toner"] * 4, edge=(0,), sharp=40).stand("front").at(0, -.10, 0)
    fire = flame(.92, .16, "orange", "led_amber", 1.12) + k.slab(jet2(.30, 1.2), .28, .003, seg=1, mat="led_white").at(0, .14, .03)
    return show(g + fire.rz(-90).rx(90).at(0, -.24, 0), 70, -4)
