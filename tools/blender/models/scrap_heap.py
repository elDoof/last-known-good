"""Scrap Heap: a loyal subject, holding out its best part. Its best part is a heatsink with two fins missing."""
import math

import kit as k
from models._mj import case, drive, floor, keyboard, litter, mound, tangle

SHOT = dict(az=22, el=8)
RX, RY, RH = .56, .46, .74


def build():
    m = k.Model("scrap_heap", "minion")
    m.part("leg_base", (0, 0, 0)).add(floor(litter(.66, .56, .24, 26, 5, (.06, .15)) + tangle(.60, 3, .013, 6)))
    m.part("body", (0, .02, .10)).add(floor(_pile(), .002))
    _face(m)
    _arms(m)
    m.marker("fx_cast", (0, -.8, .75))
    m.marker("fx_hit", (0, -.4, .55))
    return m


def _pile():
    g = mound(RX, RY, RH, 6, "cloth_dark", 20) + litter(RX, RY, RH, 60, 13, (.06, .17), arc=(150, 390))
    g += case(.30, .40, .52, "putty_dark", 2, 5, None).rot(x=-14, y=24, z=18).at(.24, .20, .42) + case(.26, .34, .46, "yellowed", 1, 8, None).rot(x=-8, y=-30, z=-24).at(-.26, .16, .40)
    g += keyboard(.62, "putty", 9, 3, 4, .2).rot(x=58, y=8, z=-10).at(-.06, -.44, .20) + drive(.20).rot(x=28, y=-20, z=36).at(.42, -.24, .22)
    g += k.floppy(.17, "oxblood").rot(x=-30, y=22, z=-24).at(-.44, -.28, .30) + k.cd(.11).rot(x=-24, y=0, z=30).at(.30, -.40, .36)
    # hat: a funnel of ribbon cable and a flag of allegiance
    g += k.cyl(.012, .34, .002, 6, "steel").rot(x=-6, y=9).at(.10, .06, .72)
    flag = k.slab([(0, -.055), (.20, 0), (0, .06)], .006, 0, mat="orange")
    return g + flag.rot(y=9, z=16).at(.152, .025, .99) + k.quad(.10, .012, "paper", .06, 0, .0068).rot(y=9, z=16).at(.152, .025, .99)


def _face(m):
    """One desk lamp, one webcam, and a disk drive that cannot quite smile."""
    big = (-.135, -.36, .575)
    e = m.part("eye_R", big, "body")
    lamp = k.lathe([(.135, 0), (.140, .035), (.118, .050), (.108, .028)], 22, "teal", edge=(1, 2), sharp=45).stand("front") + k.dome(.112, .050, 20, 4, "led_amber", False).stand("front").at(0, -.020, 0) + k.dome(.040, .018, 12, 3, "black_glass", False).stand("front").at(.012, -.058, .010)
    lamp += k.cyl(.085, .14, .02, 16, "teal").stand("back").at(0, .0, 0) + k.disc(.012, "led_white", 8, .001).at(.026, -.077, .024)
    e.add(lamp.rot(x=-10, z=-7).at(*big))
    small = (.150, -.375, .560)
    e = m.part("eye_L", small, "body")
    cam = k.lens(.074, .06, "graphite", "black_glass", pupil=None) + k.dome(.052, .022, 14, 3, "led_amber", False).stand("front").at(0, -.055, 0) + k.dome(.022, .010, 10, 3, "black_glass", False).stand("front").at(-.004, -.072, .004)
    e.add((cam + k.box(.15, .12, .15, .02, 2, "putty").at(0, .055, 0)).rot(x=-10, z=8).at(*small))
    brow = k.box(.20, .030, .030, .008, 1, "graphite")
    m.parts["body"].add(brow.ry(-20).at(-.14, -.415, .755) + brow.scale(.75, 1, 1).ry(22).at(.155, -.415, .675))
    j = m.part("jaw", (0, -.26, .40), "body")
    mouth = k.slab(k.rect2(.34, .085, .015, 2), .16, .010, mat="putty") + k.quad(.27, .018, "black_glass", 0, .010, .1605) + k.quad(.034, .014, "led_green", .125, -.024, .1605) + k.button(.05, .020, .010, "putty_dark", .003).at(-.105, -.1605, -.024)
    j.add(mouth.rot(x=-6, y=4).at(.005, -.26, .395))


def _arms(m):
    """Both hands out. Two different hands."""
    sh, el, wr = (.42, -.08, .46), (.66, -.26, .34), (.42, -.62, .42)
    a = m.part("arm_L", sh, "body")
    a.add(k.limb([sh, el, wr], .038, .80, "steel", "graphite", "brass"), k.gripper(.17, 3, .017, 34, "dark_steel").aim((-.55, -.55, .30), 0).at(*wr))
    sh, el, wr = (-.42, -.08, .46), (-.68, -.26, .30), (-.40, -.60, .36)
    a = m.part("arm_R", sh, "body")
    a.add(k.gooseneck([sh, (-.60, -.14, .42), el, (-.56, -.48, .29), wr], .034, "graphite", sub=3), k.hand(.115, "open", "orange", "graphite", 3).rot(x=88, z=8).at(*wr))
    # the tribute, on a cushion of floppy
    gift = k.floppy(.30, "graphite").face("top") + k.heatsink(.19, 0.19, .125, 6, "copper").at(0, 0, .010)
    a.add(gift.rot(x=4, y=-3, z=12).at(-.385, -.755, .412))
