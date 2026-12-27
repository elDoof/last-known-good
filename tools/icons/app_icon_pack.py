"""Draws, renders and packs the application icon.

    python3 tools/icons/app_icon_pack.py [--keep-render]
Large sizes come from the Blender render. 64 px and below use hand-plotted pixel versions, because
a photographed screen turns to mush there. `--keep-render` reuses the last render.
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from kit import AMBER, INK, ORANGE, OXBLOOD, PUTTY, PUTTY_DARK, PUTTY_LIGHT

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets/icons"
WORK = ROOT / ".tools/scratch/app_icon"
BLENDER = "/Applications/Blender.app/Contents/MacOS/Blender"
GLYPHS = {
    "[": ("111", "100", "100", "100", "100", "100", "111"), "]": ("111", "001", "001", "001", "001", "001", "111"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "N": ("10001", "11001", "11001", "10101", "10011", "10011", "10001"),
    "/": ("001", "001", "010", "010", "010", "100", "100"),
}
BOLD = {  # two-pixel strokes for the 32 px icon
    "Y": ("110011", "110011", "111111", "011110", "001100", "001100", "001100", "001100", "001100"),
    "/": ("0011", "0011", "0011", "0110", "0110", "0110", "1100", "1100", "1100"),
    "N": ("1100011", "1110011", "1110011", "1111011", "1101111", "1100111", "1100111", "1100011", "1100011"),
}
PHOSPHOR = "#FF9626"  # drawn deeper than Phosphor amber, because the render brightens it
MARGIN = 100  # macOS icon grid: an 824 px tile centred on a 1024 px canvas


def draw_word(draw, word, x, y, unit, fill, glyphs=GLYPHS):
    for ch in word:
        for r, row in enumerate(glyphs[ch]):
            for c, bit in enumerate(row):
                if bit == "1":
                    draw.rectangle((x + c * unit, y + r * unit, x + (c + 1) * unit - 1, y + (r + 1) * unit - 1), fill=fill)
        x += (len(glyphs[ch][0]) + 1) * unit


def screen_picture():
    """Phosphor text with glow and scanlines, 1200 x 928."""
    text = Image.new("RGB", (1200, 928), "#070502")
    draw = ImageDraw.Draw(text)
    unit = 42
    draw_word(draw, "[Y/N]", (1200 - 23 * unit) // 2, 215, unit, PHOSPHOR)
    draw.rectangle((600 - 3 * unit, 625, 600 + 3 * unit, 625 + 2 * unit), fill=PHOSPHOR)
    glow = text.filter(ImageFilter.GaussianBlur(34)).point(lambda v: int(v * 0.42))
    lit = ImageChops.add(text, glow)
    lines = Image.new("RGB", lit.size, "white")
    pen = ImageDraw.Draw(lines)
    for y in range(0, lit.height, 14):
        pen.rectangle((0, y, lit.width, y + 3), fill="#B0B0B0")
    path = WORK / "screen.png"
    ImageChops.multiply(lit, lines).save(path)
    return path


def tile_mask(size, radius):
    big = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(big).rounded_rectangle((0, 0, size * 4 - 1, size * 4 - 1), radius * 4, fill=255)
    return big.resize((size, size), Image.LANCZOS)


def tile(render, margin):
    """Crops the photo to a rounded tile with a moulded edge and a soft drop shadow."""
    size = 1024 - 2 * margin
    radius = int(size * 0.2237)
    photo = render.convert("RGB").resize((size, size), Image.LANCZOS)
    mask = tile_mask(size, radius)
    inner = Image.new("L", (size, size), 0)
    inner.paste(tile_mask(size - 12, radius - 6), (6, 6))
    edge = ImageChops.subtract(mask, inner)
    light = Image.linear_gradient("L").resize((size, size)).point(lambda v: 255 - v)
    photo.paste(Image.new("RGB", photo.size, PUTTY_LIGHT), (0, 0), ImageChops.multiply(edge, light.point(lambda v: v * 6 // 10)))
    photo.paste(Image.new("RGB", photo.size, INK), (0, 0), ImageChops.multiply(edge, light.point(lambda v: (255 - v) // 2)))
    canvas = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    if margin >= 60:
        shade = Image.new("L", (1024, 1024), 0)
        shade.paste(mask.point(lambda v: v * 2 // 5), (margin, margin + 12))
        canvas.paste(Image.new("RGBA", canvas.size, INK), (0, 0), shade.filter(ImageFilter.GaussianBlur(14)))
    canvas.paste(photo, (margin, margin), mask)
    return canvas


def small():
    """32x32 pixel version: the same monitor, with only Y/N on the glass."""
    icon = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(icon)
    d.rounded_rectangle((0, 0, 31, 31), 6, fill=ORANGE)
    d.line((6, 31, 25, 31), fill=OXBLOOD)
    d.rectangle((9, 27, 22, 29), fill=PUTTY_DARK, outline=INK)
    d.rounded_rectangle((2, 3, 29, 26), 2, fill=PUTTY, outline=INK)
    d.line((4, 4, 27, 4), fill=PUTTY_LIGHT)
    d.line((3, 5, 3, 24), fill=PUTTY_LIGHT)
    d.line((28, 5, 28, 24), fill=PUTTY_DARK)
    d.rectangle((5, 6, 26, 21), fill=INK)
    d.rectangle((23, 23, 25, 24), fill=ORANGE)
    draw_word(d, "Y/N", 7, 9, 1, AMBER, BOLD)
    return icon


def medium():
    """24x24 version for list views."""
    icon = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(icon)
    d.rounded_rectangle((0, 0, 23, 23), 4, fill=ORANGE)
    d.rectangle((7, 20, 16, 22), fill=PUTTY_DARK, outline=INK)
    d.rounded_rectangle((1, 2, 22, 20), 1, fill=PUTTY, outline=INK)
    d.line((3, 3, 20, 3), fill=PUTTY_LIGHT)
    d.rectangle((3, 4, 20, 16), fill=INK)
    d.rectangle((17, 18, 19, 18), fill=ORANGE)
    draw_word(d, "Y/N", 4, 7, 1, AMBER)
    return icon


def tiny():
    """16x16: a screen, a prompt mark and a cursor. Nothing else survives."""
    icon = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(icon)
    d.rounded_rectangle((0, 1, 15, 13), 1, fill=PUTTY, outline=INK)
    d.rectangle((2, 3, 13, 10), fill=INK)
    d.rectangle((4, 14, 11, 15), fill=PUTTY_DARK)
    for x, y in ((3, 4), (5, 4), (4, 5), (4, 6), (4, 7), (8, 4), (8, 5), (8, 6), (8, 7), (9, 5), (10, 6), (11, 4), (11, 5), (11, 6), (11, 7)):
        d.point((x, y), fill=AMBER)
    d.line((4, 9, 11, 9), fill=ORANGE)
    d.point((13, 12), fill=ORANGE)
    return icon


def at_size(large, px):
    if px <= 16:
        return tiny()
    if px in (24, 32):
        return medium() if px == 24 else small()
    if px in (48, 64):
        return small().resize((px * 4, px * 4), Image.NEAREST).resize((px, px), Image.BOX)
    return large.resize((px, px), Image.LANCZOS)


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    render = WORK / "render.png"
    if "--keep-render" not in sys.argv or not render.exists():
        subprocess.run([BLENDER, "-b", "-P", str(Path(__file__).with_name("app_icon_scene.py")), "--",
                        str(screen_picture()), str(render)], check=True, stdout=subprocess.DEVNULL)
    photo = Image.open(render)
    full, mac = tile(photo, 24), tile(photo, MARGIN)
    full.save(OUT / "app_icon.png")
    iconset = WORK / "app_icon.iconset"
    iconset.mkdir(exist_ok=True)
    for px in (16, 32, 128, 256, 512):
        at_size(mac, px).save(iconset / f"icon_{px}x{px}.png")
        at_size(mac, px * 2).save(iconset / f"icon_{px}x{px}@2x.png")
    subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(OUT / "app_icon.icns")], check=True)
    sizes = (16, 24, 32, 48, 64, 128, 256)
    frames = [at_size(full, px) for px in sizes]
    frames[-1].save(OUT / "app_icon.ico", sizes=[(px, px) for px in sizes], append_images=frames[:-1])
    print("wrote app_icon.png, app_icon.icns, app_icon.ico")


if __name__ == "__main__":
    main()
