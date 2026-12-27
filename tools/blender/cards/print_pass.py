"""Turns a card photograph into a three-ink print: halftone screens, misregistered plates, paper grain.

python3 tools/blender/cards/print_pass.py [ids...] [--raw DIR] [--out DIR] [--sheet FILE]
Without ids, every picture in the raw folder is printed. The inks follow the card type (ART_BIBLE section 5).
"""
import argparse
import json
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[3]
SIZE = (640, 480)
SCALE = 2          # Screens are cut at twice the size and scaled down, which softens the dots.
CELL = 9.0         # Halftone cell in enlarged pixels.
PAPER = "#F2EAD6"
INK = "#1B1A17"
# type: (subject ink, backdrop ink, plate slip in final pixels)
INKS = {
    "exploit": ("#7A2A23", "#E8632B", 1.6),
    "utility": ("#4F7F8C", "#B9C4B4", 1.4),
    "process": ("#1F5B46", "#C9A961", 1.4),
    "peripheral": ("#B8693D", "#D3B878", 1.4),
    "anomaly": ("#4F7F8C", "#C2406F", 5.0),
    "junk": ("#6E6B64", "#B5B0A4", 2.2),
}
WORKERS = 4


def rgb(value):
    return np.array([int(value[i:i + 2], 16) for i in (1, 3, 5)], float) / 255


def ramp(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def blur(plane, radius):
    image = Image.fromarray((np.clip(plane, 0, 1) * 255).astype(np.uint8))
    return np.asarray(image.filter(ImageFilter.GaussianBlur(radius)), float) / 255


def screen(shape, degrees):
    """Threshold pattern of round dots, 0-1, turned by the given angle."""
    y, x = np.mgrid[0:shape[0], 0:shape[1]].astype(float)
    a = np.radians(degrees)
    u, v = (x * np.cos(a) + y * np.sin(a)) / CELL, (-x * np.sin(a) + y * np.cos(a)) / CELL
    return 0.5 - 0.25 * (np.cos(2 * np.pi * u) + np.cos(2 * np.pi * v))


def halftone(cover, degrees):
    """Coverage 0-1 to printed dots. Very light and very dark areas close up to bare paper and solid ink."""
    cover = np.clip((cover - 0.04) / 0.9, 0, 1)
    return ramp(cover - screen(cover.shape, degrees), -0.10, 0.10) * (cover > 0.001)


def slip(plane, dx, dy):
    return np.roll(plane, (round(dy), round(dx)), (0, 1))


def backdrop(kind, shape, rng):
    """Printed pattern behind the subject, 0-1 coverage of the backdrop ink."""
    y, x = np.mgrid[0:shape[0], 0:shape[1]].astype(float)
    h, w = shape
    cx, cy = w * rng.uniform(0.4, 0.6), h * rng.uniform(0.45, 0.62)
    r, angle = np.hypot(x - cx, y - cy), np.arctan2(y - cy, x - cx)
    if kind == "burst":
        return np.where(np.sin(angle * 16 + 0.4) > 0, 0.95, 0.45)
    if kind == "rings":
        return np.where((r / (h * 0.085)) % 2 < 1, 0.95, 0.5)
    if kind == "grid":
        line = (x % (h * 0.1) < h * 0.007) | (y % (h * 0.1) < h * 0.007)
        return np.where(line, 0.25, 0.92)
    if kind == "split":
        return np.where(y - h * 0.5 < (x - w * 0.5) * -0.45, 0.95, 0.35)
    if kind == "stripes":
        return np.where(((x + y) / (h * 0.09)) % 2 < 1, 0.95, 0.6)
    if kind == "sun":
        return np.where(r < h * 0.43, 0.98, 0.32)
    return np.full(shape, 0.92)


def read(raw, card_id):
    big = (SIZE[0] * SCALE, SIZE[1] * SCALE)
    photo = np.asarray(Image.open(raw / f"{card_id}.png").convert("RGB").resize(big, Image.LANCZOS), float) / 255
    mask = np.asarray(Image.open(raw / f"{card_id}_mask.png").convert("RGBA").resize(big, Image.LANCZOS), float)[..., 3] / 255
    return photo, mask, json.loads((raw / f"{card_id}.json").read_text())


def tones(photo, mask):
    """Subject brightness stretched to 0-1, and backdrop shadow depth 0-1."""
    light = photo @ np.array([0.299, 0.587, 0.114])
    subject, behind = light[mask > 0.6], light[mask < 0.02]
    lo, hi = np.percentile(subject, [2, 97]) if subject.size else (0.0, 1.0)
    level = np.percentile(behind, 80) if behind.size else 1.0
    return np.clip((light - lo) / max(hi - lo, 0.05), 0, 1), np.clip(1 - light / max(level, 0.05), 0, 1)


def edges(light, mask):
    """Drawn outline: a firm contour around the subject and finer lines at strong tonal steps inside it."""
    contour = np.abs(blur(mask, 1.6) - 0.5) < 0.40
    gy, gx = np.gradient(blur(light, 1.2))
    return np.maximum(blur(contour.astype(float), 0.8), ramp(np.hypot(gx, gy), 0.05, 0.13) * mask * 0.9)


def plates(photo, mask, back, rng):
    """Coverage of the three plates (black, subject ink, backdrop ink) and the solid line work."""
    light, shadow = tones(photo, mask)
    warm = ramp(photo[..., 0] - photo[..., 2], 0.28, 0.5) * ramp(photo.max(2) - photo.min(2), 0.3, 0.5)
    glow = ramp(photo.max(2), 0.90, 0.99)
    behind = 1 - mask
    black = mask * (1 - ramp(light, 0.10, 0.42)) + behind * ramp(shadow, 0.35, 0.95) * 0.8
    black = black * (1 - glow * 0.9)
    middle = mask * (1 - ramp(light, 0.30, 0.82)) * 0.95 + behind * ramp(shadow, 0.10, 0.55) * 0.75
    tint = mask * np.maximum(warm * 0.95, 0.10 * (1 - light)) * (1 - glow) + behind * backdrop(back, mask.shape, rng)
    return black, middle, tint, edges(light, mask)


def print_card(raw, out, card_id, kind):
    rng = np.random.default_rng(zlib.crc32(card_id.encode()))
    photo, mask, info = read(raw, card_id)
    black, middle, tint, lines = plates(photo, mask, info["back"], rng)
    middle_ink, tint_ink, drift = INKS[kind]
    turn = rng.uniform(0, 2 * np.pi)
    dx, dy = np.cos(turn) * drift * SCALE, np.sin(turn) * drift * SCALE
    sheet = np.ones(photo.shape) * rgb(PAPER)
    wear = 0.94 + 0.06 * blur(rng.random(mask.shape), 1.2)[..., None]
    runs = ((tint, 75, tint_ink, (dx, dy)), (middle, 15, middle_ink, (-dx * 0.7, dy * 0.6)), (black, 45, INK, (0, 0)))
    for cover, angle, ink, shift in runs:
        dots = slip(halftone(cover, angle), *shift)[..., None] * wear
        sheet = sheet * (1 - dots * (1 - rgb(ink)))
    # Lines are printed solid: through the screen they would come out as saw teeth.
    sheet = sheet * (1 - ramp(lines, 0.25, 0.65)[..., None] * wear * (1 - rgb(INK)))
    grain = 1 + (blur(rng.random(mask.shape), 0.7)[..., None] - 0.5) * 0.12
    image = Image.fromarray((np.clip(sheet * grain, 0, 1) * 255).astype(np.uint8)).resize(SIZE, Image.LANCZOS)
    out.mkdir(parents=True, exist_ok=True)
    image.save(out / f"{card_id}.webp", quality=88, method=6)
    return card_id


def card_types():
    found = {}
    for path in (ROOT / "data/cards").glob("*.json"):
        for item in json.loads(path.read_text())["items"]:
            found[item["id"]] = "junk" if path.stem == "junk" else item["type"]
    return found


def contact_sheet(out, ids, target, columns=5):
    rows = -(-len(ids) // columns)
    sheet = Image.new("RGB", (columns * 330, rows * 250), INK)
    for n, card_id in enumerate(ids):
        picture = Image.open(out / f"{card_id}.webp").resize((320, 240))
        sheet.paste(picture, (n % columns * 330 + 5, n // columns * 250 + 5))
    sheet.save(target)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("ids", nargs="*")
    p.add_argument("--raw", type=Path, default=ROOT / ".tools/cardraw")
    p.add_argument("--out", type=Path, default=ROOT / "assets/cards")
    p.add_argument("--sheet", type=Path)
    args = p.parse_args()
    ids = args.ids or sorted(f.stem for f in args.raw.glob("*.json"))
    kinds = card_types()
    with ProcessPoolExecutor(WORKERS) as pool:
        done = list(pool.map(print_card, [args.raw] * len(ids), [args.out] * len(ids), ids, [kinds[i] for i in ids]))
    if args.sheet:
        contact_sheet(args.out, done, args.sheet)
    print(f"printed {len(done)}")


if __name__ == "__main__":
    main()
