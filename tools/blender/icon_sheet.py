"""Contact sheets for the item icons: every icon at 48 and at 128 px, on light putty and on dark.

python3 tools/blender/icon_sheet.py [ICON_DIR] [OUT_DIR] [--ids a,b,c] [--big 128] [--cols 11]
Writes <group>_128.png and <group>_48.png (light half on the left or on top, dark half next to it), and
exits with 1 when an icon is missing, has the wrong size or no transparent corner. Needs Pillow.
"""
import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
DATA = {"hardware": ROOT / "data/hardware/hardware.json", "disks": ROOT / "data/disks/disks.json"}
LIGHT, DARK = (216, 205, 180), (43, 41, 37)
SIZE = 256


def ids(group):
    return [d["id"] for d in json.loads(DATA[group].read_text())["items"]]


def problems(path):
    """What is wrong with one icon file, as a list of words."""
    if not path.exists():
        return ["missing"]
    im = Image.open(path)
    out = [] if im.size == (SIZE, SIZE) else [f"size {im.size}"]
    if im.mode != "RGBA":
        return out + ["no alpha"]
    a = im.getchannel("A")
    if max(a.getpixel(p) for p in ((0, 0), (SIZE - 1, 0), (0, SIZE - 1), (SIZE - 1, SIZE - 1))) > 8:
        out.append("corner not transparent")
    return out + ([] if a.getextrema()[1] == 255 else ["never opaque"])


def panel(folder, names, px, cols, back, text):
    """One grid of icons on one background, with ids under the big ones."""
    pad, foot = max(4, px // 12), 14 if text else 0
    w, h = px + pad, px + pad + foot
    rows = -(-len(names) // cols)
    im = Image.new("RGB", (cols * w + pad, rows * h + pad), back)
    draw = ImageDraw.Draw(im)
    ink = (40, 38, 34) if sum(back) > 380 else (200, 192, 172)
    for i, n in enumerate(names):
        x, y = pad + i % cols * w, pad + i // cols * h
        f = folder / f"{n}.webp"
        if f.exists():
            ic = Image.open(f).convert("RGBa").resize((px, px), Image.LANCZOS).convert("RGBA")
            im.paste(ic, (x, y), ic)
        if text:
            draw.text((x, y + px), n[: px // 6], ink)
    return im


def sheet(folder, names, px, cols, dst, text=True, side=False):
    a, b = (panel(folder, names, px, cols, c, text) for c in (LIGHT, DARK))
    size = (a.width * 2, a.height) if side else (a.width, a.height * 2)
    im = Image.new("RGB", size)
    im.paste(a, (0, 0))
    im.paste(b, (a.width, 0) if side else (0, a.height))
    im.save(dst)
    print("SHEET", dst, im.size)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("icons", nargs="?", type=Path, default=ROOT / "assets/icons")
    p.add_argument("out", nargs="?", type=Path, default=ROOT / "docs/shots/icons")
    p.add_argument("--ids", default="")
    p.add_argument("--big", type=int, default=128)
    p.add_argument("--cols", type=int, default=11)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    only, bad = set(filter(None, a.ids.split(","))), 0
    for group in DATA:
        names = [i for i in ids(group) if not only or i in only]
        if not names:
            continue
        for n in names:
            if why := problems(a.icons / group / f"{n}.webp"):
                bad += 1
                print("BAD", group, n, ", ".join(why))
        sheet(a.icons / group, names, a.big, a.cols, a.out / f"{group}_{a.big}.png")
        sheet(a.icons / group, names, 48, a.cols, a.out / f"{group}_48.png", False, True)
    print("ICONS", "ok" if not bad else f"{bad} bad")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
