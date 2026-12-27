"""Photographs card scenes: one colour picture and one subject mask each. The print pass turns them into card art.

tools/blender/bl.sh tools/blender/cards/render_cards.py -- redline_strike redline_block [--samples 24] [--raw DIR]
tools/blender/bl.sh tools/blender/cards/render_cards.py -- --set redline     every scene in art/redline.py
Options: --missing   skip cards that already have a picture in the raw folder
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
from cardkit import ROOT, SCENES, k  # noqa: E402

import bpy  # noqa: E402

MASK_SAMPLES = 8
PAPER = "grey"  # Neutral, so the print pass can read light and shadow from the backdrop.


def parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(prog="render_cards.py")
    p.add_argument("ids", nargs="*")
    p.add_argument("--set", action="append", default=[])
    p.add_argument("--samples", type=int, default=48)
    p.add_argument("--raw", type=Path, default=ROOT / ".tools/cardraw")
    p.add_argument("--missing", action="store_true")
    return p.parse_args(argv)


def load_scenes(only_sets):
    """Imports the art modules that load. Returns the ids that belong to the requested sets."""
    chosen = []
    for path in sorted((HERE / "art").glob("*.py")):
        before = set(SCENES)
        try:
            importlib.import_module(f"art.{path.stem}")
        except Exception:  # Someone else's unfinished file must not stop these renders.
            print(f"SKIP art/{path.name}\n{traceback.format_exc(limit=-1)}", flush=True)
        if path.stem in only_sets:
            chosen += [i for i in SCENES if i not in before]
    return chosen


def render(card_id, scene, args):
    k.reset()
    parts = scene.build()
    for n, part in enumerate(parts if isinstance(parts, (list, tuple)) else [parts]):
        if isinstance(part, k.Geo):
            k.place(part, f"set_{n}")
    picture = args.raw / f"{card_id}.png"
    k.card_shot(picture, paper=PAPER, samples=args.samples, **scene.shot)
    render_mask(args.raw / f"{card_id}_mask.png")
    (args.raw / f"{card_id}.json").write_text(json.dumps({"back": scene.back}))


def render_mask(path):
    """Same camera without the paper. The alpha channel separates the subject from the backdrop."""
    scene = bpy.context.scene
    for ob in scene.objects:
        if ob.name.startswith("paper_sweep"):
            ob.hide_render = True
    scene.render.film_transparent = True
    scene.cycles.samples = MASK_SAMPLES
    scene.cycles.use_denoising = False
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def main():
    args = parse()
    ids = args.ids + load_scenes(args.set)
    unknown = [i for i in ids if i not in SCENES]
    if unknown:
        print("FAIL no scene for", ", ".join(unknown))
        ids = [i for i in ids if i in SCENES]
    args.raw.mkdir(parents=True, exist_ok=True)
    failed = len(unknown)
    for card_id in ids:
        if args.missing and (args.raw / f"{card_id}.json").exists():
            continue
        start = time.time()
        try:
            render(card_id, SCENES[card_id], args)
            print(f"SHOT {card_id} {time.time() - start:.1f}s", flush=True)
        except Exception:
            failed += 1
            print(f"FAIL {card_id}\n{traceback.format_exc()}", flush=True)
    sys.exit(1 if failed else 0)


main()
