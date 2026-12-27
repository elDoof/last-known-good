"""Region sets: static layers, instanced masters, moving nodes and markers, exported as one GLB.

Uses the geometry of the modelling kit, but not its Model class: a region has one material for everything.
Vertex colour carries  R occlusion, G worn edge, B a random number per piece, A the palette index / 255.
src/shaders/set.gdshader looks the colour up; the palette order must match RegionLooks.PALETTE.

Node names tell src/stage/region_set.gd what to do:
  set_*    static geometry                      far_*    static, never casts shadows
  floor*   ground, gets the region's floor      many_*   instances, merged into one MultiMesh per mesh
  near_L*, near_R*, near_T*   foreground frame, fixed to the edges of the picture. What rises above z = -.42 is pushed out
           until it clears the units, so keep low pieces in a node of their own, near_L_low or near_R_low
  fan_*, reel_*   spin about their local Z      sway_*   hang and swing from their origin
  screen_*   glass with UV 0-1                  shaft_*  light beams, UV.y runs along the beam
  Empties: light_<kind>_n, steam_n, ember_n, drip_n, prop_<ext model>_n
"""
from __future__ import annotations

import json
import math
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Euler, Matrix, Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import kit as k  # noqa: E402
from kitlib.geo import Piece  # noqa: E402
from kitlib.model import _box_uv, _harden, _hemisphere, _mark_sharp  # noqa: E402

ROOT = HERE.parents[2]
PALETTE = ("putty putty_dark yellowed bone graphite black_glass smoke clear_tint pcb_green pcb_navy copper brass gold_pin "
           "steel dark_steel rust rubber orange oxblood teal paper card_stock ribbon cloth_dark tarp frost ice dust fur keycap "
           "keycap_dark label screen_amber screen_green screen_white led_red led_amber led_green led_white lavender sepia glass "
           "toner magenta case window window_cold shade trace silk snow soil blink_red blink_amber blink_green office_blue lamp_warm").split()
INDEX = {n: i for i, n in enumerate(PALETTE)}
MAX_TRIS = 150_000
AO_RAYS = 18


def place(pos=(0, 0, 0), rot=(0, 0, 0), scale=1.0) -> Matrix:
    s = scale if hasattr(scale, "__len__") else (scale,) * 3
    return (Matrix.Translation(pos) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
            @ Matrix.Diagonal((*s, 1.0)))


class Env:
    def __init__(self, id: str, seed: int = 1):
        self.id = id
        self.rng = random.Random(seed)
        self.layers: dict[str, list] = {}
        self.masters: dict[str, k.Geo] = {}
        self.places: dict[str, list] = {}
        self.nodes: dict[str, tuple] = {}
        self.markers: dict[str, Matrix] = {}

    def add(self, layer: str, *geos):
        """Static geometry in world space. Each argument becomes one piece with its own tint."""
        self.layers.setdefault(layer, []).extend((g, self.rng.random()) for g in geos)

    def master(self, name: str, geo):
        self.masters[name] = geo
        self.places.setdefault(name, [])

    def put(self, name: str, pos, rot=(0, 0, 0), scale=1.0):
        self.places[name].append(place(pos, rot, scale))

    def node(self, name: str, geo, pos, rot=(0, 0, 0), scale=1.0):
        """A separate object, modelled around its own origin."""
        if name in self.nodes:
            raise ValueError(f"node {name} exists")
        self.nodes[name] = (geo, place(pos, rot, scale))

    def spin(self, name: str, geo, pos, rot=(0, 0, 0), scale=1.0):
        """A fan or reel facing -Y, turning about its own axis."""
        self.node(name, geo, pos, rot, scale)

    def mark(self, kind: str, pos, rot=(0, 0, 0), scale=1.0):
        n = sum(1 for m in self.markers if m.rsplit("_", 1)[0] == kind)
        self.markers[f"{kind}_{n}"] = place(pos, rot, scale)

    @property
    def tris(self) -> dict:
        out = {n: sum(g.tris for g, _ in gs) for n, gs in self.layers.items()}
        out.update({f"many_{n}": g.tris * len(self.places[n]) for n, g in self.masters.items()})
        out["nodes"] = sum(g.tris for g, _ in self.nodes.values())
        return out


# ------------------------------------------------------------------ mesh building
def _to_mesh(name: str, parts: list) -> bpy.types.Mesh:
    """parts: [(Geo, seed)]. One material, all shading data in vertex colour."""
    cos, faces, idx, edge, seeds, uvs, soft, base = [], [], [], [], [], [], [], 0
    pieces = [(p, s) for g, s in parts for p in g.pieces]
    has_uv = any(p.uv for p, _ in pieces)
    for p, seed in pieces:
        unknown = set(p.mats) - set(INDEX)
        if unknown:
            raise ValueError(f"{name}: materials {unknown} are not in the palette")
        cos.append(p.co)
        faces += [tuple(i + base for i in f) for f in p.faces]
        idx += [INDEX[m] for m in p.mats]
        edge += p.edge
        seeds += [seed] * len(p.faces)
        soft += [p.sharp] * len(p.faces)
        if has_uv:
            uvs += [c for f in (p.uv or [((0, 0),) * len(f) for f in p.faces]) for c in f]
        base += len(p.co)
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.concatenate(cos).tolist(), [], faces)
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    counts = np.array([len(f) for f in faces])
    layer = me.uv_layers.new(name="UVMap")
    layer.data.foreach_set("uv", (np.array(uvs, float) if has_uv else _box_uv(me, counts)).ravel())
    att = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    rgba = np.ones((counts.sum(), 4))
    rgba[:, 1] = np.repeat(np.array(edge, float), counts)
    rgba[:, 2] = np.repeat(np.array(seeds, float), counts)
    rgba[:, 3] = np.repeat(np.array(idx, float) / 255.0, counts)
    att.data.foreach_set("color", rgba.ravel())
    me.color_attributes.active_color = att
    _mark_sharp(me, counts, np.array(soft))
    me.materials.append(_material())
    return me


def _material():
    mat = bpy.data.materials.get("env")
    if mat:
        return mat
    mat = bpy.data.materials.new("env")
    mat.use_nodes = True
    # Wired up so the exporter keeps all four channels of the vertex colour.
    tree = mat.node_tree
    attr = tree.nodes.new("ShaderNodeVertexColor")
    attr.layer_name = "Color"
    bsdf = tree.nodes["Principled BSDF"]
    tree.links.new(attr.outputs["Color"], bsdf.inputs["Base Color"])
    tree.links.new(attr.outputs["Alpha"], bsdf.inputs["Alpha"])
    return mat


def _soup(geo, matrix=None):
    g = geo.xf(matrix) if matrix else geo
    co, polys, base = [], [], 0
    for p in g.pieces:
        co.append(p.co)
        polys += [tuple(i + base for i in f) for f in p.faces]
        base += len(p.co)
    return np.concatenate(co), polys


def _tree(geos_with_matrix, ground=True):
    cos, polys, base = [], [], 0
    for geo, m in geos_with_matrix:
        co, fs = _soup(geo, m)
        cos.append(co)
        polys += [tuple(i + base for i in f) for f in fs]
        base += len(co)
    pts = [Vector(c) for c in np.concatenate(cos)]
    if ground:
        pts += [Vector(c) for c in ((-90, -90, -.03), (90, -90, -.03), (90, 90, -.03), (-90, 90, -.03))]
        polys.append((base, base + 1, base + 2, base + 3))
    return BVHTree.FromPolygons(pts, polys)


def _bake_ao(ob, tree, reach):
    me, dirs = ob.data, _hemisphere(AO_RAYS)
    rot, world = ob.matrix_world.to_3x3(), ob.matrix_world
    vals = np.empty(len(me.vertices))
    for i, v in enumerate(me.vertices):
        n = (rot @ v.normal)
        if n.length < 1e-6:
            vals[i] = 1.0
            continue
        n.normalize()
        t = n.orthogonal().normalized()
        b, o, total = n.cross(t), (world @ v.co) + n * .012, 0.0
        for x, y, z in dirs:
            d = tree.ray_cast(o, t * x + b * y + n * z, reach)[3]
            total += 1.0 if d is None else d / reach
        vals[i] = total / len(dirs)
    vi = np.empty(len(me.loops), int)
    me.loops.foreach_get("vertex_index", vi)
    att = me.color_attributes["Color"]
    rgba = np.empty(len(vi) * 4)
    att.data.foreach_get("color", rgba)
    rgba = rgba.reshape(-1, 4)
    rgba[:, 0] = vals[vi]
    att.data.foreach_set("color", rgba.ravel())


def _write_glb(path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(
        filepath=str(path), export_format="GLB", use_selection=True, export_yup=True, export_apply=False,
        export_animations=False, export_materials="EXPORT", export_vertex_color="ACTIVE", export_all_vertex_colors=False,
        export_normals=True, export_texcoords=True, export_cameras=False, export_lights=False)


def export(env: Env) -> dict:
    t0 = time.time()
    k.reset()
    col = bpy.context.scene.collection
    objects, baked = [], []

    def make(name, mesh, matrix=None):
        ob = bpy.data.objects.new(name, mesh)
        col.objects.link(ob)
        if matrix:
            ob.matrix_basis = matrix
        objects.append(ob)
        return ob

    everything = [(g, None) for gs in env.layers.values() for g, _ in gs if g.pieces]
    everything += [(env.masters[n], m) for n, ms in env.places.items() for m in ms]
    for name, parts in env.layers.items():
        baked.append((make(name, _to_mesh(name, parts)), "world"))
    for name, geo in env.masters.items():
        if env.places[name]:
            baked.append((make(f"many_{name}_0", _to_mesh(name, [(geo, .5)])), name))
    for name, (geo, matrix) in env.nodes.items():
        make(name, _to_mesh(name, [(geo, env.rng.random())]), matrix)
    _harden(objects)
    bpy.context.view_layer.update()
    world = _tree(everything)
    for ob, kind in baked:
        if kind == "world":
            if not ob.name.startswith("near"):
                _bake_ao(ob, world, 2.4)
        else:
            _bake_ao(ob, _tree([(env.masters[kind], None)]), max(env.masters[kind].size) * .3)
    for name, places in env.places.items():
        if not places:
            continue
        first = bpy.data.objects[f"many_{name}_0"]
        first.matrix_basis = places[0]
        for i, m in enumerate(places[1:], 1):
            make(f"many_{name}_{i}", first.data, m)
    for name, m in env.markers.items():
        make(name, None, m)
    path = ROOT / f"assets/models/env/{env.id}.glb"
    _write_glb(path)
    total = sum(env.tris.values())
    heavy = dict(sorted(env.tris.items(), key=lambda kv: -kv[1])[:12])
    return dict(id=env.id, tris=total, instances=sum(map(len, env.places.values())), kb=path.stat().st_size // 1024,
                seconds=round(time.time() - t0, 1), over_budget=total > MAX_TRIS, heavy=heavy)


def main(build):
    info = export(build())
    print("REGION", json.dumps(info), flush=True)
    if info["over_budget"]:
        sys.exit(1)


# ------------------------------------------------------------------ terrain helpers
def fbm(x, y, scale=1.0, seed=0.0, octaves=4) -> float:
    return noise.fractal(Vector((x * scale, y * scale, seed)), 1.0, 2.0, octaves)


def sheet(x0, x1, y0, y1, nx, ny, height, mat="soil"):
    """Height field. height(x, y) -> z. mat may be a function of the cell centre."""
    xs, ys = np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1)
    co = np.array([(x, y, height(x, y)) for y in ys for x in xs], float)
    faces, mats = [], []
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
            mats.append(mat if isinstance(mat, str) else mat((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2))
    return k.Geo([Piece(co, tuple(faces), tuple(mats), (False,) * len(faces), None, "sheet", "", 75.0)])


def raw(co, faces, mat, uv=None, sharp=50.0):
    mats = (mat,) * len(faces) if isinstance(mat, str) else tuple(mat)
    return k.Geo([Piece(np.array(co, float), tuple(map(tuple, faces)), mats, (False,) * len(faces), uv, "raw", "", sharp)])


def mound(cx, cy, rx, ry, h, rough=.18, seed=0.0, power=1.4):
    """Height function of one heap: a noisy bell that reaches zero at the ellipse rx, ry."""
    def f(x, y):
        d = math.hypot((x - cx) / rx, (y - cy) / ry)
        if d >= 1.15:
            return 0.0
        n = fbm(x, y, .45, seed) * rough
        return max(0.0, h * (max(0.0, 1.0 - d) ** power * (1 + n) + n * .25 * max(0.0, 1 - d)))
    return f


def slope_rot(f, x, y, e=.35):
    """Euler tilt (degrees) that lays an upright object on the height field f."""
    nx, ny = (f(x - e, y) - f(x + e, y)) / (2 * e), (f(x, y - e) - f(x, y + e)) / (2 * e)
    return math.degrees(-math.atan(ny)), math.degrees(math.atan(nx))
