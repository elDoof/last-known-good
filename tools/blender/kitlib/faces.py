"""Phosphor faces for preview renders and card art, drawn as small bitmaps.

Each look is a list of strings; '#' is lit, '+' half lit, anything else dark.
"""
from __future__ import annotations

import bpy
import numpy as np

LOOKS = {
    "angry": ["                        ", "                        ", "   ##              ##   ", "   ####          ####   ",
              "     ####      ####     ", "       ##      ##       ", "    ####        ####    ", "    ####        ####    ",
              "                        ", "                        ", "     ##############     ", "     # ## ## ## ## #    ",
              "     ##############     ", "                        ", "                        "],
    "smug": ["                        ", "                        ", "                        ", "    ######    ######    ",
             "                        ", "     ####      ####     ", "     ####      ####     ", "                        ",
             "                        ", "                  ##    ", "                 ##     ", "       ##########       ",
             "                        ", "                        ", "                        "],
    "grin": ["                        ", "                        ", "     ###        ###     ", "    #   #      #   #    ",
             "    #   #      #   #    ", "                        ", "                        ", "   ##################   ",
             "   # ## ## ## ## ## #   ", "    #################   ", "     ##+##+##+##+##     ", "       ##########       ",
             "                        ", "                        ", "                        "],
    "worried": ["                        ", "         ##  ##         ", "      ###      ###      ", "    ##            ##    ",
                "                        ", "     ###        ###     ", "     ###        ###     ", "     ###        ###     ",
                "                        ", "                        ", "        ########        ", "       ##      ##       ",
                "      ##        ##      ", "                        ", "                        "],
    "blank": ["                        ", "                        ", "                        ", "                        ",
              "     ###        ###     ", "     ###        ###     ", "     ###        ###     ", "     ###        ###     ",
              "                        ", "                        ", "                        ", "       ##########       ",
              "                        ", "                        ", "                        "],
    "window": ["########################", "#################  # # #", "########################", "#                      #",
               "#    ####      ####    #", "#    ####      ####    #", "#    ####      ####    #", "#                      #",
               "#   #              #   #", "#    ##############    #", "#                      #", "#   +++++++  +++++++   #",
               "#   +++++++  +++++++   #", "#                      #", "########################"],
    "eye": ["                        ", "        ########        ", "     ####++++++####     ", "   ###++++####++++###   ",
            "  ##++++##    ##++++##  ", " ##++++##  ##  ##++++## ", " ##++++##  ##  ##++++## ", " ##++++##      ##++++## ",
            "  ##++++##    ##++++##  ", "   ###++++####++++###   ", "     ####++++++####     ", "        ########        ",
            "                        ", "                        ", "                        "],
    "text": ["                        ", " ### ## #### #          ", "                        ", " ##### ### ## ####      ",
             " ## ##### ###           ", "                        ", " #### # ### #####       ", " ### ####               ",
             "                        ", " ## ### ##### ## ##     ", "                        ", " ##                     ",
             "                        ", "                        ", "                        "],
    "yn": ["                        ", "  ### ### ### # # # ##  ", "  # # ##  ##  ### # ##  ", "  ### # # ###  #  ### #  ",
           "                        ", "  ##### #### ### ##     ", "                        ", "                        ",
           "   #  # #     #  # #    ", "   #  #  #    ## # #    ", "   ##    #    # ## #    ", "    #    #    #  # #    ",
           "                        ", "   ##                   ", "                        "],
}
SCALE = 8


def image(look):
    """Bitmap for a look name, or for a custom list of strings."""
    rows = LOOKS[look] if isinstance(look, str) else look
    key = f"face_{look}" if isinstance(look, str) else f"face_{hash(tuple(look))}"
    if (old := bpy.data.images.get(key)):
        return old
    w = max(len(r) for r in rows)
    level = {"#": 1.0, "+": 0.45}
    px = np.array([[level.get(c, 0.0) for c in r.ljust(w)] for r in rows])[::-1]
    px = np.kron(px, np.ones((SCALE, SCALE)))
    pad = np.pad(px, 1)
    glow = sum(np.roll(np.roll(pad, a, 0), b, 1) for a in (-1, 0, 1) for b in (-1, 0, 1))[1:-1, 1:-1] / 9
    lum = np.clip(px * 0.85 + glow * 0.35, 0, 1)
    img = bpy.data.images.new(key, lum.shape[1], lum.shape[0], float_buffer=True)
    img.pixels.foreach_set(np.stack([lum, lum, lum, np.ones_like(lum)], 2).astype("f").ravel())
    img.pack()
    return img
