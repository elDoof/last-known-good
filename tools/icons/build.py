"""Writes every icon SVG and renders the contact sheets.

    python3 tools/icons/build.py            write SVGs and sheets
    python3 tools/icons/build.py --no-sheets
Needs Pillow for the sheets and the desktop icons. Rendering is done by Godot itself.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

import control_icons
import desktop_icons
import status_icons
import ui_icons
from kit import INK, PAPER, PUTTY, svg

ROOT = Path(__file__).resolve().parents[2]
STATUS_DIR, UI_DIR = ROOT / "assets/icons/status", ROOT / "assets/icons/ui"
SHOTS = ROOT / "docs/shots/icons"
GODOT = ROOT / ".tools/godot/Godot.app/Contents/MacOS/Godot"
PICTO_SIZES, DESKTOP_SIZES = (24, 32, 64), (48, 64, 96)


def write_all():
    """Returns {sheet name: [svg paths]}."""
    ui = ui_icons.icons()
    groups = {
        "status": (STATUS_DIR, {k: svg(v) for k, v in status_icons.icons().items()}),
        "intents": (UI_DIR, {k: svg(v) for k, v in ui.items() if k.startswith("intent_")}),
        "resources": (UI_DIR, {k: svg(v) for k, v in ui.items() if k.split("_")[0] not in ("intent", "node", "type")}),
        "nodes_types": (UI_DIR, {k: svg(v) for k, v in ui.items() if k.split("_")[0] in ("node", "type")}),
        "controls": (UI_DIR, {k: svg(v) for k, v in control_icons.icons().items()}),
        "desktop": (UI_DIR, desktop_icons.icons()),
    }
    sheets = {}
    for name, (folder, files) in groups.items():
        folder.mkdir(parents=True, exist_ok=True)
        for icon, text in files.items():
            (folder / f"{icon}.svg").write_text(text)
        sheets[name] = [folder / f"{icon}.svg" for icon in files]
    return sheets


def render(paths, sizes, base, tmp):
    jobs = [{"src": str(p), "dst": str(tmp / f"{p.stem}_{s}.png"), "scale": s / base} for p in paths for s in sizes]
    job_file = tmp / "jobs.json"
    job_file.write_text(json.dumps({"jobs": jobs}))
    subprocess.run([str(GODOT), "--headless", "--path", str(ROOT), "-s", "tools/icons/render.gd", "--", str(job_file)],
                   check=True, stdout=subprocess.DEVNULL)


def clipped(paths, size, tmp):
    """Names of icons whose artwork touches the edge of the canvas."""
    def touches(p):
        alpha = Image.open(tmp / f"{p.stem}_{size}.png").convert("RGBA").getchannel("A")
        inner = alpha.copy()
        inner.paste(0, (1, 1, size - 1, size - 1))
        return inner.getextrema()[1] > 90
    return [p.stem for p in paths if touches(p)]


def sheet(name, paths, sizes, tmp, columns=7):
    """One block per background. Each cell shows the icon at every size, with its name."""
    gap, label = 12, 16
    cell_w, cell_h = sum(sizes) + gap * (len(sizes) + 1), max(sizes) + label + gap
    rows = -(-len(paths) // columns)
    page = Image.new("RGB", (cell_w * columns, cell_h * rows * 3), PUTTY)
    has_twin = {p.stem.removesuffix("_light") for p in paths if p.stem.endswith("_light")}
    draw = ImageDraw.Draw(page)
    for b, back in enumerate((PUTTY, PAPER, INK)):
        top = b * cell_h * rows
        draw.rectangle((0, top, page.width, top + cell_h * rows), fill=back)
        for i, p in enumerate(paths):
            x, y = (i % columns) * cell_w + gap, top + (i // columns) * cell_h + gap
            wrong_twin = p.stem in has_twin if back == INK else p.stem.endswith("_light")
            if wrong_twin:
                continue
            draw.text((x, y + max(sizes) + 1), p.stem, fill=PAPER if back == INK else INK)
            for s in sizes:
                icon = Image.open(tmp / f"{p.stem}_{s}.png").convert("RGBA")
                page.paste(icon, (x, y + max(sizes) - s), icon)
                x += s + gap
    SHOTS.mkdir(parents=True, exist_ok=True)
    page.save(SHOTS / f"{name}.png")


def main():
    sheets = write_all()
    print("wrote", sum(len(v) for v in sheets.values()), "svg files")
    if "--no-sheets" in sys.argv:
        return
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        for name, paths in sheets.items():
            sizes, base = (DESKTOP_SIZES, 96) if name == "desktop" else (PICTO_SIZES, 64)
            render(paths, sizes, base, tmp)
            if clipped(paths, sizes[-1], tmp):
                print("touching the edge:", ", ".join(clipped(paths, sizes[-1], tmp)))
            sheet(name, paths, sizes, tmp, 5 if name == "desktop" else 7)
    print("sheets in", SHOTS)


if __name__ == "__main__":
    main()
