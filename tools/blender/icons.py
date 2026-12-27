"""Item icons: build -> photograph on nothing -> grade -> 256 px WebP with alpha. Many items in one Blender process.

tools/blender/bl.sh tools/blender/icons.py -- --all                  # every hardware part and disk
tools/blender/bl.sh tools/blender/icons.py -- spare_fuse disk_blank  # just these
Options: --group hardware|disks   --missing (only icons that do not exist yet)   --out DIR (drafts)
         --samples N (default 40)   --check (list ids without a builder, or builders without an id; no rendering)

The camera and the lights are the same for every item. Turn the object in its builder, not the camera.
"""
import argparse
import importlib
import json
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import kit as k  # noqa: E402
from items.shapes import ITEMS  # noqa: E402

ROOT = HERE.parents[1]
DATA = {"hardware": ROOT / "data/hardware/hardware.json", "disks": ROOT / "data/disks/disks.json"}
SIZE, OVER = 256, 2                       # final pixels, supersampling
SHOT = dict(az=24, el=20, lens=85, fit=1.13, fstop=64, light="icon", exposure=.05, transparent=True)
INK = np.array([.105, .10, .09])          # shadow colour, ART_BIBLE "Ink"
# warm key from the upper left, cool rim from the right, enough fill that shadow sides stay readable at 48 px
k.studio.LIGHTS["icon"] = ((1.0, .88, .72), 1.15, (.70, .85, 1.0), 1.5, .62)


def ids_by_group():
    return {g: [d["id"] for d in json.loads(p.read_text())["items"]] for g, p in DATA.items()}


def load_builders():
    for f in sorted((HERE / "items").glob("*.py")):
        if f.stem not in ("__init__", "shapes"):
            importlib.import_module(f"items.{f.stem}")


def parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(prog="icons.py")
    p.add_argument("ids", nargs="*")
    p.add_argument("--all", action="store_true")
    p.add_argument("--group", choices=sorted(DATA))
    p.add_argument("--missing", action="store_true")
    p.add_argument("--check", action="store_true")
    p.add_argument("--samples", type=int, default=40)
    p.add_argument("--out", type=Path, default=ROOT / "assets/icons")
    return p.parse_args(argv)


def pick(a, groups):
    """(group, id) pairs to render, in data order."""
    pairs = [(g, i) for g, ids in groups.items() for i in ids if a.group in (None, g)]
    if a.ids:
        unknown = set(a.ids) - {i for _, i in pairs}
        if unknown:
            sys.exit(f"not in the data files: {sorted(unknown)}")
        pairs = [(g, i) for g, i in pairs if i in a.ids]
    elif not (a.all or a.missing or a.group):
        sys.exit("name some ids, or use --all, --group or --missing")
    return [(g, i) for g, i in pairs if not (a.missing and (a.out / g / f"{i}.webp").exists())]


def blur(m, r):
    """Three box blurs: close enough to a Gaussian for a shadow."""
    w = 2 * r + 1
    for _ in range(3):
        for ax in (0, 1):
            pad = np.concatenate([np.zeros_like(np.take(m, range(r + 1), ax)), m, np.zeros_like(np.take(m, range(r), ax))], ax)
            c = np.cumsum(pad, ax)
            m = (np.take(c, range(w, c.shape[ax]), ax) - np.take(c, range(c.shape[ax] - w), ax)) / w
    return m


def finish(src: Path, dst: Path):
    """Downsample, lift colour for small sizes, add a soft contact shadow, save lossless WebP."""
    img = bpy.data.images.load(str(src))
    n = SIZE * OVER
    px = np.empty(n * n * 4, "f")
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    px = px.reshape(n, n, 4)[::-1].astype(float)
    a = px[..., 3:]
    small = lambda v: v.reshape(SIZE, OVER, SIZE, OVER, -1).mean((1, 3))  # noqa: E731
    alpha = small(a)
    rgb = small(px[..., :3] * a) / np.maximum(alpha, 1e-4)
    grey = rgb @ np.array([.30, .59, .11])
    rgb = np.clip(grey[..., None] + (rgb - grey[..., None]) * 1.30, 0, 1)   # richer
    rgb = np.clip(rgb + .16 * rgb * (1 - rgb) * (2 * rgb - .6), 0, 1)       # a little more contrast
    soft = blur(alpha[..., 0], 1)[..., None]
    rgb = np.clip(rgb + .35 * (rgb - np.stack([blur(rgb[..., i] * alpha[..., 0], 1) for i in range(3)], 2) / np.maximum(soft, 1e-3)) * (alpha > .98), 0, 1)
    sh = .42 * np.roll(np.roll(blur(alpha[..., 0], 3), 4, 0), 2, 1) + .30 * blur(alpha[..., 0], 1)
    sh = np.clip(sh, 0, .55)[..., None]
    out_a = alpha + sh * (1 - alpha)
    out = (rgb * alpha + INK * sh * (1 - alpha)) / np.maximum(out_a, 1e-4)
    out = np.where(out_a > 1e-3, out, INK)
    im = bpy.data.images.new("icon", SIZE, SIZE, alpha=True)
    im.pixels.foreach_set(np.concatenate([out, out_a], 2)[::-1].astype("f").ravel())
    im.file_format = "WEBP"
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(filepath=str(dst), quality=100)                                # 100 is lossless
    bpy.data.images.remove(im)


def render(group, id, a):
    k.reset()
    build, shot = ITEMS[id]
    geo = build()
    k.place(geo, id)
    tmp = a.out / f".{id}.png"
    k.shoot(tmp, res=(SIZE * OVER,) * 2, samples=a.samples, **{**SHOT, **shot})
    finish(tmp, a.out / group / f"{id}.webp")
    tmp.unlink()
    return geo.tris


def main():
    a, groups = parse(), ids_by_group()
    load_builders()
    known = {i for ids in groups.values() for i in ids}
    print("NO BUILDER", sorted(known - set(ITEMS)), "NO DATA", sorted(set(ITEMS) - known), flush=True)
    if a.check:
        return
    failed = []
    for group, id in pick(a, groups):
        t = time.time()
        try:
            if id not in ITEMS:
                raise KeyError(f"no builder for '{id}' in tools/blender/items/")
            print("ICON", group, id, render(group, id, a), "tris", round(time.time() - t, 1), "s", flush=True)
        except Exception as e:  # report every broken item, keep rendering the others
            failed.append(id)
            traceback.print_exc()
            print("FAILED", id, repr(e), flush=True)
    if failed:
        print("FAILED ITEMS", failed)
        sys.exit(1)


main()
