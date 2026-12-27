"""Tabletop photo studio: seamless paper, tungsten key, cool window rim, shallow focus."""
from __future__ import annotations

import math
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

from . import materials
from .geo import Geo
from .model import Model, _bake_ao, _harden, _mesh

# Seamless paper colours. Card inks are applied later in the print pass.
PAPERS = {"putty": "#DCCFB4", "warm": "#B99B72", "oxblood": "#8A3A30", "teal": "#6C97A1", "green": "#4C7F69",
          "brass": "#B79552", "magenta": "#B65078", "grey": "#A8A499", "ink": "#2B2925", "orange": "#D9713F",
          "lavender": "#A79DBF", "frost": "#C3D0D1"}
# key colour, key power, rim colour, rim power, fill strength
LIGHTS = {
    "catalogue": ((1.0, 0.80, 0.58), 1.0, (0.62, 0.80, 1.0), 1.1, 0.24),
    "dusk": ((1.0, 0.62, 0.32), 1.15, (0.70, 0.66, 0.85), 0.8, 0.22),
    "daylight": ((0.86, 0.93, 1.0), 1.0, (1.0, 0.86, 0.66), 0.7, 0.42),
    "sodium": ((1.0, 0.56, 0.18), 1.2, (0.45, 0.62, 0.75), 0.6, 0.12),
    "drama": ((1.0, 0.78, 0.55), 1.5, (0.55, 0.75, 1.0), 1.6, 0.06),
}


def reset():
    """Empty scene. Call once at the start of every script."""
    bpy.ops.wm.read_factory_settings(use_empty=True)


def place(geo: Geo, name="set") -> bpy.types.Object:
    """Turn loose geometry into one studio-dressed object (card art, set dressing)."""
    me = _mesh(name, geo)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    _harden([ob])
    _bake_ao([ob], 12)
    for i, m in enumerate(ob.data.materials):
        ob.data.materials[i] = materials.rich(m.name.split(".")[0], max(geo.size) / 1.8)
    return ob


def strike():
    """Remove camera, lights and paper so the same subject can be shot again."""
    for o in list(bpy.context.scene.objects):
        if o.type in ("LIGHT", "CAMERA") or o.name.startswith("paper_sweep"):
            bpy.data.objects.remove(o, do_unlink=True)


def _cycles(scene, samples):
    prefs = bpy.context.preferences.addons["cycles"].preferences
    scene.render.engine = "CYCLES"
    c = scene.cycles
    try:
        prefs.compute_device_type = "METAL"
        prefs.kernel_optimization_level = "OFF"  # Compiling kernels per scene takes longer than these renders do.
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == "METAL"
        c.device = "GPU"
    except TypeError:
        c.device = "CPU"
    c.samples, c.use_adaptive_sampling, c.adaptive_threshold = samples, True, 0.03
    c.use_denoising = True
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 8, 3, 4, 8
    c.sample_clamp_indirect = 4.0


def _area(name, loc, target, size, power, color, size_y=None):
    li = bpy.data.lights.new(name, "AREA")
    li.shape = "RECTANGLE"
    li.size, li.size_y, li.energy, li.color = size, size_y or size, power, color
    ob = bpy.data.objects.new(name, li)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _sweep_paper(centre, size, color, z0, turn):
    """Seamless paper: floor, curved cove, wall."""
    s = size
    prof = [(-5.0 * s, 0.0), (1.4 * s, 0.0)]
    prof += [(1.4 * s + math.sin(a) * 1.2 * s, 1.2 * s * (1 - math.cos(a)))
             for a in (math.pi / 2 * i / 14 for i in range(1, 15))]
    prof.append((2.6 * s, 9 * s))
    vs = [(x * 7 * s, y, z0 + z) for y, z in prof for x in (-1, 1)]
    fs = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)]
    me = bpy.data.meshes.new("paper_sweep")
    me.from_pydata(vs, [], fs)
    me.polygons.foreach_set("use_smooth", [True] * len(fs))
    mat = bpy.data.materials.new("paper_sweep")
    mat.use_nodes = True
    n = materials._Net(mat.node_tree)
    b = mat.node_tree.nodes["Principled BSDF"]
    col = materials.srgb(PAPERS.get(color, color))
    vec = n.node("ShaderNodeTexCoord").outputs["Object"]
    dark = tuple(c * 0.86 for c in col[:3]) + (1,)
    n.put(b.inputs["Base Color"], n.mix(n.ramp(n.noise(vec, 0.9 / s), 0.3, 0.75), col, dark))
    b.inputs["Roughness"].default_value = 0.85
    n.put(b.inputs["Normal"], n.node("ShaderNodeBump", None, Strength=0.12, Distance=0.004 * s,
                                     Height=n.noise(vec, 180 / s)).outputs[0])
    me.materials.append(mat)
    ob = bpy.data.objects.new("paper_sweep", me)
    ob.location, ob.rotation_euler = (centre[0], centre[1], 0), (0, 0, turn)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def scene_points():
    """World positions of every subject vertex (studio fittings excluded)."""
    out = []
    bpy.context.view_layer.update()
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or o.name.startswith("paper_sweep"):
            continue
        co = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", co)
        w = np.array(o.matrix_world)
        out.append(co.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3])
    return np.concatenate(out)


def shoot(path, res=(1024, 1024), paper="putty", light="catalogue", az=28.0, el=11.0, lens=70.0,
          target=None, fit=1.14, dist=None, fstop=None, blur=1.0, roll=0.0, samples=96, transparent=False,
          engine="CYCLES", exposure=0.0) -> Path:
    """Light and photograph the scene.

    az/el: camera angle in degrees (az > 0 moves the camera to the viewer's right).
    fit: 1.0 frames the subject edge to edge; below 1 crops in. target/dist override framing.
    blur: 1 keeps the subject sharp with a soft backdrop, 3 is macro photography. fstop overrides it.
    The focus sits on target when one is given, else on the front third of the subject.
    """
    sc = bpy.context.scene
    pts = scene_points()
    lo, hi = pts.min(0), pts.max(0)
    size = float(max(hi - lo))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens, cam.data.sensor_width = lens, 36
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    q = (-d).to_track_quat("-Z", "Y")
    c, auto = _frame(pts, q, lens, res, fit, target)
    dist = dist or auto
    cam.location = c + d * dist
    q = q @ Quaternion((0, 0, 1), math.radians(roll))
    cam.rotation_mode, cam.rotation_quaternion = "QUATERNION", q
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.clip_end = 500
    cam.data.dof.use_dof = True
    focus = dist - (size * 0.16 if target is None else 0.0)
    cam.data.dof.focus_distance = focus
    cam.data.dof.aperture_fstop = fstop or _fstop(lens, focus, size * min(fit, 1.0) * 0.4) / max(blur, 0.01)
    kc, kp, rc, rp, fill = LIGHTS[light]
    turn = math.radians(az - 26)  # the whole set turns with the camera: key always upper left
    spin = Matrix.Rotation(turn, 3, "Z")
    s2 = size * size
    _area("key", c + spin @ Vector((-1.35, -1.55, 1.6)) * size, c, size * 0.75, 62 * s2 * kp, kc)
    _area("rim", c + spin @ Vector((1.7, 1.15, 1.25)) * size, c, size * 0.5, 80 * s2 * rp, rc, size * 1.6)
    _area("kick", c + spin @ Vector((1.9, -1.4, 0.25)) * size, c, size * 1.6, 12 * s2 * (0.4 + fill), (1, .93, .84))
    # weak overhead softbox: gives metal and glass something to reflect
    _area("top", c + spin @ Vector((0.2, 0.9, 2.3)) * size, c, size * 2.4, 26 * s2 * (0.5 + fill), (1, .96, .9), size * 1.4)
    world = bpy.data.worlds.new("studio")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value, bg.inputs[1].default_value = (0.75, 0.80, 0.88, 1), fill
    sc.world = world
    if not transparent:
        _sweep_paper(c, size, paper, lo[2], turn)
    if engine == "CYCLES":
        _cycles(sc, samples)
    else:
        sc.render.engine = "BLENDER_EEVEE"
        sc.eevee.taa_render_samples, sc.eevee.use_raytracing = min(samples, 64), True
    sc.render.film_transparent = transparent
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.view_transform, sc.view_settings.look = "AgX", "AgX - Medium High Contrast"
    sc.view_settings.exposure = exposure
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = str(path)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.render.render(write_still=True)
    return Path(path)


def _fstop(lens, focus, depth, soft=0.0022):
    """Aperture that blurs a point `depth` behind the focus by `soft` of the frame width."""
    f = lens / 1000
    return f * f * depth / (max(focus - f, 0.01) * (focus + depth) * 0.036 * soft)


def _frame(pts, q, lens, res, fit, target):
    """Aim point and distance that put the subject's silhouette in the middle of the frame."""
    big = max(res)
    tx, tz = 18 / lens * res[0] / big / fit, 18 / lens * res[1] / big / fit
    m = np.array(q.to_matrix())
    c = np.array(target if target is not None else (pts.min(0) + pts.max(0)) / 2, float)
    dist = 1.0
    for _ in range(12):
        v = (pts - c) @ m
        dist = max((np.abs(v[:, 0]) / tx + v[:, 2]).max(), (np.abs(v[:, 1]) / tz + v[:, 2]).max())
        if target is not None:
            break
        px, pz = v[:, 0] / (dist - v[:, 2]), v[:, 1] / (dist - v[:, 2])
        c = c + m[:, 0] * (px.max() + px.min()) / 2 * dist + m[:, 1] * (pz.max() + pz.min()) / 2 * dist
    return Vector(c), float(dist)


def card_shot(path, paper="putty", res=(640, 480), fit=0.92, blur=1.6, samples=64, az=24.0, el=16.0, **kw) -> Path:
    """Card illustration framing: tight crop, softer backdrop, 4:3. Build the scene with place() and
    Model.realise().dress(), then call this. The three-ink print pass happens later, on the PNG."""
    return shoot(path, res=res, paper=paper, fit=fit, blur=blur, samples=samples, az=az, el=el, **kw)


def portrait(model: Model, path, **kw) -> Path:
    """Standard preview of a realised model."""
    model.dress()
    return shoot(path, **kw)
