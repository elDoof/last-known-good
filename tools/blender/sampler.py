"""Contact sheets of the kit parts: docs/shots/models/_kit_<sheet>.png

Blender -b -P tools/blender/sampler.py -- [fit|board|case|body|materials ...]
"""
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit as k  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "docs/shots/models"


def wall(*parts):
    """Show mountable parts on a small putty tile, leaning back a little."""
    return [k.slab(k.rect2(.36, .36, .02), .02, .004, mat="putty").at(0, .02, 0) + p.at(0, 0, 0) for p in parts]


def sheet_fit():
    g = wall(k.label(.26, .2, "TESTED", bar="orange", lines=3), k.barcode(.26, .12), k.hazard(.3, .1), k.screws(.2, .2, .025, skip=(2,)),
             k.bolt(.05, .035), k.led(.04), k.lens(.12, pupil="led_red"), k.vents(.24, .24, 7), k.slots(.26, .2), k.grille(.15),
             k.knob(.07, .06), k.button(.16, .1, .03), k.rocker(.1, .18), k.handle(.24, .09, .014), k.tape_strip(.28, .1),
             k.sevenseg("42", .2), k.dsub(9, 2.4), k.usb(1.8), k.usb_port(2), k.rj45(2.2), k.din(5, .1), k.jack(.06), k.mains_inlet(.24, .2),
             k.text("OK", .16, .03, "oxblood"))
    up = [k.antenna(.5, .014), k.spring(.07, .3), k.plug(.06, .2), k.idc(.26, .07, .1), k.eye_lamps(.18, .05).at(0, 0, .15),
          k.cable((-.17, 0, .3), (.17, 0, .3), .016, .2), k.bundle((-.17, 0, .3), (.17, 0, .3), r=.012, spread=.06, sag=.12),
          k.ribbon([(-.05, .1, .02), (-.1, -.1, .1), (.05, 0, .25), (.1, .1, .3)], .16, 8, up=(0, -1, .2)),
          k.gauge(.14, title="x100C", needle=.9).at(0, 0, .17), k.clamp(.34), k.fan_guard(.15).at(0, 0, .16),
          k.paper_strip([(0, .1, .30), (0, -.02, .28), (0, -.08, .12), (0, -.16, .02), (0, -.28, .006)], .26, up=(0, 0, 1)),
          k.pipe([(-.13, 0, .06), (-.1, 0, .25), (.13, 0, .25)], .035)]
    return g, up


def sheet_board():
    up = [k.chip_dip(16, text="LKG411", w=.15, h=.07), k.chip_qfp(.28, 10, text="SB-2\n1998"), k.capacitor(.08, .24), k.capacitor(.09, .24, "teal", bulge=1),
          k.coil_along([(-.1, 0, 0), (.08, 0, .15), (-.02, 0, .34)], .045, 14, .014),
          k.ceramic(.08, legs=.12), k.resistor(.24, .045), k.coil(.12, .045), k.solenoid(.09, .28), k.inductor(.24, .18), k.heatsink(.32, .3, .2),
          k.heatsink(.32, .3, .2, 7, "copper", notch=.2), k.finstack(.16, .28), k.ram_stick(.36, .14, 6), k.slot(.34, .06, .08), k.pin_header(5, 2, .055, .16),
          k.jumper_cap(.09), k.crystal(.24), k.coin_cell(.14), k.transistor(.14, legs=.1), k.solder_blob(.1)]
    return wall(k.pcb(.34, .34, seed=3, parts=9)), up


def sheet_case():
    up = [k.crt(.36, .3, .3).at(0, -.1, .15), k.tower(.42, .7, .9).scale(.4), k.tower(.42, .7, .9, open_side="right").scale(.4), k.fan(.34, .07).at(0, 0, .17),
          k.fan_guard(.16).at(0, 0, .17), k.psu(), k.floppy(.3).at(0, 0, .15), k.floppy(.3, "orange", title="BOOT").at(0, 0, .15), k.cd(.16).at(0, 0, .16),
          k.tape_reel(.17).at(0, 0, .17), k.platter(.17, 3, .04), k.actuator(.3, 3, .04), k.drive_case(.26, .36, .08), k.keycap("F", .24),
          k.keycap("ESC", .16, 1.5, "orange"), k.keyboard_rows(s=.055, missing=((1, 2),)), k.mouse_body(.3), k.speaker_box(.2, .16, .32),
          k.cone(.15).at(0, 0, .17), k.gear(.15, 14, .04).at(0, 0, .15),
          k.tower_rear(.3, .6).ground(), *(k.bay_blank(.36, .09, "putty", b).at(0, 0, .1) for b in ("optical", "floppy", "vent"))]
    return [], up


def sheet_body():
    up = [k.limb([(0, 0, .36), (0, -.08, .2), (0, 0, .04)], .035), k.limb([(0, 0, .36), (0, -.08, .2), (0, 0, .04)], .035, style="plate"),
          k.limb([(0, 0, .36), (0, -.08, .2), (0, 0, .04)], .035, style=("piston", "box"), mat="orange"), k.gooseneck([(0, 0, 0), (.1, 0, .15), (-.05, 0, .3)], .025),
          k.claw(.3, .06), k.limb([(0, 0, .36), (0, -.08, .2), (0, 0, .04)], .05, style="blade", mat="steel"),
          *(k.hand(.2, p) for p in ("fist", "open", "point", "grip")), k.gripper(.32), k.pincer(.32, .2), k.teeth(.32, 7, .12, .06), k.foot(.18, .28, .1), k.pad(.1, .1), k.wheel(.16, .08).rz(40).at(0, 0, .16),
          k.caster(.3), k.tread(.36, .08, .14).rz(50), k.joint(.12, axis="y").at(0, 0, .12), k.blob([((0, 0, .12), .11), ((.09, 0, .2), .07), ((-.08, .03, .22), .06)], .02),
          k.lumpy(k.sphere(.14, 24, 14, "toner"), .05, 9).at(0, 0, .15), k.hull([(-.12, -.1, 0), (.12, -.1, 0), (.1, .1, 0), (-.1, .1, 0), (0, -.05, .25), (.08, .08, .2)], .02, mat="teal"),
          k.cut(k.box(.28, .2, .24, .02, 2, "yellowed").at(0, 0, .12), k.cyl(.07, .4, 0, 20, "graphite").stand("front").at(0, .2, .12), rim=.006)]
    return [], up


def sheet_materials():
    ball = k.lathe([(.05, 0), (.13, 0), (.14, .012), (.14, .05), (.08, .07), (.13, .11), (.155, .17), (.14, .24), (.08, .29), (0, .305)], 32, "putty",
                   edge=(1, 2, 3), sharp=70)
    return [], [(ball + k.print_text(m.replace("_", " "), .042).at(0, -.17, .015).rx(-20)).mat(m, "putty") for m in sorted(k.materials.NAMES)]


def main():
    want = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["fit", "board", "case", "body", "materials"]
    for name in want:
        k.reset()
        t = time.time()
        tiles, up = globals()[f"sheet_{name}"]()
        items = [g.at(0, 0, .2).rx(-8) for g in tiles] + up
        n = math.ceil(math.sqrt(len(items) * 1.5))
        for i, g in enumerate(items):
            k.place(g.at((i % n) * .46, (i // n) * .62, 0), f"p{i}")
        print("SHEET", name, len(items), "items", sum(g.tris for g in items), "tris", f"{time.time() - t:.1f}s build")
        rows = math.ceil(len(items) / n)
        k.shoot(OUT / f"_kit_{name}.png", res=(1600, int(1600 * min(1, .16 + rows / n * .8))), az=0, el=36, fit=1.0, fstop=16, samples=48)
        print("SHEET", name, f"{time.time() - t:.1f}s total")


main()
