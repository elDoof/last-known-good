"""Materials named in ART_BIBLE section 3.

Two versions exist of each name:
  flat(name)  - a bare Principled material with base colour only. This is what glTF gets.
  rich(name)  - "<name>.studio": wear, grime, sun-fade, dust and texture for renders.
"""
from __future__ import annotations

import bpy

GRIME = "#2A2118"
DUST = "#B9AD94"


def _m(col, rough=0.5, metal=0.0, wear="#EFE7D2", w=0.5, grime=0.55, dust=0.25, fade=0.0, bump=0.12,
       grain=260.0, coat=0.0, trans=0.0, emit=0.0, sheen=0.0, sss=0.0, ior=1.45, vary=0.10, alpha=1.0):
    return dict(col=col, rough=rough, metal=metal, wear=wear, w=w, grime=grime, dust=dust, fade=fade,
                bump=bump, grain=grain, coat=coat, trans=trans, emit=emit, sheen=sheen, sss=sss, ior=ior,
                vary=vary, alpha=alpha)


METAL = "#D9D6CE"
SPECS = {
    "putty": _m("#D8CDB4", 0.52, fade=0.55), "putty_dark": _m("#A69B82", 0.55, fade=0.3),
    "yellowed": _m("#C9A961", 0.5, fade=0.2), "bone": _m("#EFE7D2", 0.42, wear="#FFFFFF", fade=0.3),
    "graphite": _m("#2F3033", 0.5, wear="#7C7C78", w=0.35, dust=0.35),
    "black_glass": _m("#1B1A17", 0.07, wear="#3A3A38", w=0.1, grime=0.1, dust=0.12, bump=0.0, coat=1.0),
    "smoke": _m("#4A4238", 0.12, w=0.1, grime=0.1, dust=0.1, bump=0.0, trans=0.75),
    "clear_tint": _m("#BFD3D0", 0.08, w=0.1, grime=0.1, dust=0.1, bump=0.0, trans=0.92),
    "pcb_green": _m("#1F5B46", 0.34, wear="#7FA88A", w=0.6, coat=0.35, dust=0.3, bump=0.05),
    "pcb_navy": _m("#22314F", 0.34, wear="#7D8DAA", w=0.6, coat=0.35, dust=0.3, bump=0.05),
    "copper": _m("#B8693D", 0.3, 1.0, wear="#F0B48C", w=0.6, dust=0.1, bump=0.06),
    "brass": _m("#B08D4A", 0.32, 1.0, wear="#F0D79A", w=0.6, dust=0.1, bump=0.06),
    "gold_pin": _m("#D9A94A", 0.22, 1.0, wear="#FFE3A0", w=0.4, grime=0.35, dust=0.0, bump=0.0),
    "steel": _m("#A9ABA8", 0.32, 1.0, wear=METAL, w=0.6, dust=0.08, bump=0.06, vary=0.04),
    "dark_steel": _m("#55585A", 0.42, 1.0, wear=METAL, w=0.7, dust=0.15, bump=0.1),
    "rust": _m("#8A4B2A", 0.85, 0.15, wear="#C27A48", w=0.6, bump=0.6, grain=90, vary=0.45),
    "rubber": _m("#26251F", 0.72, wear="#5A574E", w=0.4, dust=0.4, bump=0.1),
    "orange": _m("#E8632B", 0.42, wear="#F7D9B8", w=0.75, fade=0.15, dust=0.15),
    "oxblood": _m("#7A2A23", 0.42, wear="#D9B79A", w=0.75, fade=0.1, dust=0.15),
    "teal": _m("#4F7F8C", 0.45, wear="#DCE3DC", w=0.7, fade=0.15, dust=0.15),
    "paper": _m("#F2EAD6", 0.9, w=0.0, grime=0.35, dust=0.0, bump=0.1, grain=500, sss=0.05),
    "card_stock": _m("#C9A97C", 0.88, w=0.3, grime=0.4, dust=0.0, bump=0.2, grain=500, vary=0.2),
    "ribbon": _m("#9FA3A3", 0.5, w=0.2, dust=0.2, bump=0.03),
    "cloth_dark": _m("#3B3630", 0.95, wear="#6B6458", bump=0.5, grain=420, sheen=0.4),
    "tarp": _m("#4E6B63", 0.6, wear="#A9BBAF", bump=0.35, grain=160, sheen=0.1),
    "frost": _m("#DCE7E8", 0.65, wear="#FFFFFF", w=0.4, grime=0.05, dust=0.0, bump=0.5, grain=140, sss=0.3),
    "ice": _m("#BFD9DE", 0.12, wear="#FFFFFF", w=0.5, grime=0.05, dust=0.0, bump=0.15, grain=20, trans=0.8, ior=1.31),
    "dust": _m("#9C9384", 1.0, w=0.0, grime=0.3, dust=0.4, bump=0.8, grain=120, sheen=0.6),
    "fur": _m("#8E8678", 1.0, wear="#C9C0AE", w=0.3, grime=0.5, dust=0.2, bump=1.0, grain=150, sheen=0.9, vary=0.25),
    "keycap": _m("#DDD3BC", 0.55, fade=0.45, dust=0.1), "keycap_dark": _m("#8F8772", 0.55, fade=0.2, dust=0.1),
    "label": _m("#EDE3CB", 0.6, w=0.3, grime=0.45, dust=0.05, bump=0.03, vary=0.12),
    "screen_amber": _m("#FFB347", 0.08, emit=1.6, coat=1.0), "screen_green": _m("#A7D98A", 0.08, emit=1.4, coat=1.0),
    "screen_white": _m("#E9EEDF", 0.08, emit=1.4, coat=1.0),
    "led_red": _m("#F51603", 0.3, emit=0.85), "led_amber": _m("#FF8A10", 0.3, emit=1.8),
    "led_green": _m("#6FD845", 0.3, emit=1.8), "led_white": _m("#FFF3DC", 0.3, emit=3),
    "lavender": _m("#9A90B5", 0.5, wear="#E3DEEE", w=0.6, fade=0.1),
    "sepia": _m("#A88D67", 0.8, wear="#E0CFAF", w=0.5, vary=0.2),
    "glass": _m("#DDE5E2", 0.03, w=0.0, grime=0.0, dust=0.08, bump=0.0, trans=1.0),
    "toner": _m("#23222A", 0.95, wear="#3C3A44", w=0.2, grime=0.1, dust=0.0, bump=0.6, grain=300, sheen=0.3),
    "magenta": _m("#C2406F", 0.5, wear="#F0B9CC", w=0.6),
}
NAMES = frozenset(SPECS)


def srgb(hexcol):
    v = [int(hexcol[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in v) + (1.0,)


def _new(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    return mat, mat.node_tree, mat.node_tree.nodes["Principled BSDF"]


def flat(name):
    """Export material: exact contract name, base colour, roughness, metallic."""
    if name not in SPECS:
        raise ValueError(f"material '{name}' is not in ART_BIBLE section 3")
    if (old := bpy.data.materials.get(name)):
        return old
    s = SPECS[name]
    mat, _, b = _new(name)
    b.inputs["Base Color"].default_value = srgb(s["col"])
    b.inputs["Roughness"].default_value = s["rough"]
    b.inputs["Metallic"].default_value = s["metal"]
    mat.diffuse_color = srgb(s["col"])
    return mat


class _Net:
    """Tiny helper for wiring shader nodes."""

    def __init__(self, tree):
        self.t = tree

    def node(self, kind, props=None, **inputs):
        n = self.t.nodes.new(kind)
        for k, v in (props or {}).items():
            setattr(n, k, v)
        for k, v in inputs.items():
            self.put(n.inputs[int(k[1:])] if k[0] == "i" and k[1:].isdigit() else n.inputs[k], v)
        return n

    def put(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.t.links.new(v, sock)
        else:
            sock.default_value = v

    def math(self, op, a, b=0.0, clamp=True):
        return self.node("ShaderNodeMath", dict(operation=op, use_clamp=clamp), i0=a, i1=b).outputs[0]

    def mix(self, fac, a, b, blend="MIX"):
        n = self.node("ShaderNodeMix", dict(data_type="RGBA", blend_type=blend))
        self.put(n.inputs[0], fac), self.put(n.inputs[6], a), self.put(n.inputs[7], b)
        return n.outputs[2]

    def noise(self, vec, scale, detail=3.0, rough=0.55):
        return self.node("ShaderNodeTexNoise", None, Vector=vec, Scale=scale, Detail=detail,
                         Roughness=rough).outputs[0]

    def ramp(self, x, lo, hi):
        return self.node("ShaderNodeMapRange", dict(clamp=True), i0=x, i1=lo, i2=hi).outputs[0]


def rich(name, scale=1.0):
    """Studio material. scale: model height / 1.8, keeps texture grain in proportion."""
    key = f"{name}.studio"
    if (old := bpy.data.materials.get(key)):
        return old
    if name.startswith("screen_"):
        return screen(name, None)
    s = SPECS[name]
    mat, tree, b = _new(key)
    n = _Net(tree)
    pos = n.node("ShaderNodeTexCoord").outputs["Object"]
    vec = n.node("ShaderNodeVectorMath", dict(operation="SCALE"), Vector=pos, Scale=1 / scale).outputs[0]
    if s["emit"]:
        b.inputs["Base Color"].default_value = srgb(s["col"])
        b.inputs["Emission Color"].default_value = srgb(s["col"])
        b.inputs["Emission Strength"].default_value = s["emit"]
        return mat
    big, mid = n.noise(vec, 2.2), n.noise(vec, 14.0, 5.0)
    col, rough = _layers(n, s, vec, big, mid)
    n.put(b.inputs["Base Color"], col), n.put(b.inputs["Roughness"], rough)
    b.inputs["Metallic"].default_value = s["metal"]
    b.inputs["IOR"].default_value = s["ior"]
    b.inputs["Transmission Weight"].default_value = s["trans"]
    b.inputs["Coat Weight"].default_value = s["coat"]
    b.inputs["Sheen Weight"].default_value = s["sheen"]
    b.inputs["Subsurface Weight"].default_value = s["sss"]
    b.inputs["Subsurface Radius"].default_value = (0.02, 0.015, 0.01)
    if s["bump"]:
        fine = n.noise(vec, s["grain"], 2.0)
        bump = n.node("ShaderNodeBump", None, Strength=s["bump"], Distance=0.004 * scale, Height=fine)
        n.put(b.inputs["Normal"], bump.outputs[0])
    return mat


def _layers(n, s, vec, big, mid):
    """Colour stack: base variation, sun-fade, grime in creases, dust on top, worn edges."""
    geo = n.node("ShaderNodeNewGeometry")
    up = n.node("ShaderNodeSeparateXYZ", None, i0=geo.outputs["Normal"]).outputs[2]
    att = n.node("ShaderNodeAttribute", dict(attribute_name="Color"))
    rgb = n.node("ShaderNodeSeparateColor", None, i0=att.outputs[0])
    baked, edge = rgb.outputs[0], rgb.outputs[1]
    base = srgb(s["col"])
    dark = tuple(c * (1 - s["vary"] * 2.2) for c in base[:3]) + (1,)
    col = n.mix(n.ramp(big, 0.35, 0.7), base, dark)
    if s["fade"]:  # sunlight from one window: the exposed side yellows more
        sun = n.node("ShaderNodeVectorMath", dict(operation="DOT_PRODUCT"), i0=geo.outputs["Normal"],
                     i1=(0.55, -0.2, 0.8)).outputs[1]
        warm = n.math("ADD", n.math("MULTIPLY", n.ramp(sun, -0.4, 1.0), 0.55), n.math("MULTIPLY", n.ramp(big, 0.3, 0.75), 0.45))
        col = n.mix(n.math("MULTIPLY", warm, s["fade"] * 0.8), col, srgb("#C9A961"))
    ao = n.node("ShaderNodeAmbientOcclusion", dict(samples=6), Distance=0.09).outputs["AO"]
    crease = n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.math("MULTIPLY", ao, n.math("ADD", baked, 0.25))),
                    n.math("ADD", mid, 0.35))
    col = n.mix(n.math("MULTIPLY", crease, s["grime"] * 1.9), col, srgb(GRIME))
    # rain-and-coffee streaks running down the sides, finger dirt in broad patches
    tall = n.node("ShaderNodeVectorMath", dict(operation="MULTIPLY"), i0=vec, i1=(16.0, 16.0, 1.3)).outputs[0]
    streak = n.math("MULTIPLY", n.ramp(n.noise(tall, 1.0, 3.0), 0.52, 0.72), n.ramp(big, 0.35, 0.65))
    streak = n.math("MULTIPLY", streak, n.math("SUBTRACT", 1.0, n.math("ABSOLUTE", up)))
    col = n.mix(n.math("MULTIPLY", streak, s["grime"] * 0.42), col, srgb("#6B5537"))
    dusty = n.math("MULTIPLY", n.math("POWER", n.math("MAXIMUM", up, 0.0), 4.0), n.math("ADD", 0.35, n.math("MULTIPLY", big, 0.7)))
    dusty = n.math("MULTIPLY", dusty, s["dust"])
    col = n.mix(dusty, col, srgb(DUST))
    where = n.ramp(n.noise(vec, 5.0, 2.0), 0.36, 0.58)            # some edges get handled, others do not
    fleck = n.ramp(n.noise(vec, 38.0, 6.0, 0.72), 0.5, 0.56)
    chips = n.math("ADD", n.math("MULTIPLY", n.math("MULTIPLY", where, fleck), 0.8), 0.14)
    col = n.mix(n.math("MULTIPLY", n.math("MULTIPLY", chips, edge), s["w"]), col, srgb(s["wear"]))
    r = n.math("ADD", s["rough"] - 0.07, n.math("MULTIPLY", mid, 0.18 if s["rough"] > 0.1 else 0.03))
    r = n.math("ADD", r, n.math("ADD", n.math("MULTIPLY", dusty, 0.4), n.math("MULTIPLY", crease, 0.2)))
    return col, r


def screen(name, image=None, key=None):
    """CRT glass for previews: phosphor image (UV 0-1), scanlines, vignette, glossy coat."""
    key = key or f"{name}.studio"
    if (old := bpy.data.materials.get(key)):
        return old
    s = SPECS[name]
    mat, tree, b = _new(key)
    n = _Net(tree)
    uv = n.node("ShaderNodeTexCoord").outputs["UV"]
    xyz = n.node("ShaderNodeSeparateXYZ", None, i0=uv)
    wave = n.math("SINE", n.math("MULTIPLY", xyz.outputs[1], 420.0, False), 0.0, False)
    scan = n.math("ADD", 0.8, n.math("MULTIPLY", wave, 0.2, False), False)
    d = n.node("ShaderNodeVectorMath", dict(operation="DISTANCE"), i0=uv, i1=(0.5, 0.5, 0.0)).outputs[1]
    vig = n.ramp(d, 0.78, 0.25)
    if image:
        tex = n.node("ShaderNodeTexImage", dict(image=image, interpolation="Closest", extension="EXTEND"),
                     Vector=uv).outputs[0]
        lum = n.math("ADD", n.node("ShaderNodeRGBToBW", None, i0=tex).outputs[0], 0.05)
    else:
        lum = 0.35
    amount = n.math("MULTIPLY", n.math("MULTIPLY", lum, scan, False), vig, False)
    b.inputs["Base Color"].default_value = srgb("#1B1A17")
    b.inputs["Roughness"].default_value = 0.12
    b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Emission Color"].default_value = srgb(s["col"])
    n.put(b.inputs["Emission Strength"], n.math("MULTIPLY", amount, s["emit"], False))
    return mat
