"""Model assembly: named parts with joints, vertex bake, checks and glTF export."""
from __future__ import annotations

import math
from collections import Counter
from pathlib import Path

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

from . import faces, materials
from .geo import Geo

ROOT = Path(__file__).resolve().parents[3]
PREFIXES = ("body", "head", "jaw", "eye", "arm_L", "arm_R", "leg_", "fan", "reel", "tail_", "antenna",
            "screen", "lamp", "float_", "orbit_", "cable_", "prop_")
# kind: (assets/models subfolder, triangle budget, min height, max height)
KINDS = {
    "character": ("characters", 25000, 1.6, 2.1), "enemy": ("enemies", 25000, 1.2, 2.0),
    "minion": ("enemies", 12000, 0.6, 1.4), "elite": ("enemies", 25000, 2.2, 2.8),
    "boss": ("enemies", 60000, 3.5, 5.0), "prop": ("props", 15000, 0.0, 99.0),
    "env": ("env", 60000, 0.0, 99.0),
}
AO_RAYS = 28
SURFACE_WARN = {"boss": 120, "elite": 90}


class Part:
    """One animated node. Geometry is added in world space unless stated otherwise."""

    def __init__(self, name, pivot, rot, parent, pose=None):
        self.name, self.parent, self.pose = name, parent, pose
        turn = Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
        if pose and any(rot):  # spinners follow the pose; everything else keeps world-aligned axes
            turn = pose.m.to_quaternion().to_matrix().to_4x4() @ turn
        self.matrix = Matrix.Translation(pose(pivot) if pose else pivot) @ turn
        self.geo = Geo()

    def add(self, *geos) -> "Part":
        """Add geometry placed in world space (before the part's pose, if it has one)."""
        new = Geo.join(*geos)
        self.geo = self.geo + (self.pose(new) if self.pose else new)
        return self

    def add_local(self, *geos) -> "Part":
        """Add geometry modelled around this part's own pivot and rotation (fans, reels)."""
        self.geo = self.geo + self.place(Geo.join(*geos))
        return self

    def place(self, geo: Geo) -> Geo:
        """Move part-local geometry to its world position without adding it (static fan shrouds)."""
        return geo.xf(self.matrix)


class Model:
    def __init__(self, id: str, kind: str = "enemy"):
        if kind not in KINDS:
            raise ValueError(f"kind must be one of {sorted(KINDS)}")
        self.id, self.kind = id, kind
        self.parts: dict[str, Part] = {}
        self.markers: dict[str, tuple] = {}
        self.face_art: dict[str, tuple] = {}
        self.objects: dict[str, bpy.types.Object] = {}

    # --- authoring ---
    def part(self, name, pivot=(0, 0, 0), parent=None, rot=(0, 0, 0), pose=None) -> Part:
        """Create an animated node with its origin at the joint. fan*/reel* spin about local Y
        in Blender, which is local Z in Godot, so use rot to tilt them. pose is a k.Pose applied
        to the pivot and to everything passed to add()."""
        if not name.startswith(PREFIXES):
            raise ValueError(f"part '{name}' must start with one of {PREFIXES}")
        if name in self.parts:
            raise ValueError(f"part '{name}' already exists")
        if parent is not None and parent not in self.parts:
            raise ValueError(f"parent '{parent}' of '{name}' does not exist yet")
        self.parts[name] = Part(name, pivot, rot, parent, pose)
        return self.parts[name]

    def marker(self, name, pos):
        """Empty node for effects: fx_cast, fx_hit, fx_status."""
        self.markers[name] = tuple(pos)

    def face(self, part, look, color="screen_amber"):
        """Preview-only phosphor face on a screen part. Godot draws its own."""
        self.face_art[part] = (look, color)

    # --- statistics ---
    @property
    def tris(self):
        return sum(p.geo.tris for p in self.parts.values())

    @property
    def surfaces(self):
        return sum(len({m for q in p.geo.pieces for m in q.mats}) for p in self.parts.values())

    def bounds(self):
        b = [p.geo.bounds() for p in self.parts.values() if p.geo.pieces]
        return np.min([x[0] for x in b], 0), np.max([x[1] for x in b], 0)

    def check(self, draft=False) -> list[str]:
        """Raise on contract breaks, return warnings. draft turns the budget into a warning."""
        _, budget, lo, hi = KINDS[self.kind]
        errors, warns = [], []
        mats = {m for p in self.parts.values() for q in p.geo.pieces for m in q.mats}
        if (bad := mats - materials.NAMES):
            errors.append(f"unknown materials {sorted(bad)}")
        if (empty := [n for n, p in self.parts.items() if not p.geo.pieces]):
            errors.append(f"empty parts {empty}")
        if errors:
            raise ValueError(f"{self.id}: " + "; ".join(errors))
        if "body" not in self.parts:
            errors.append("no 'body' part")
        for n, p in self.parts.items():
            if n.startswith("screen") and not all(q.uv for q in p.geo.pieces):
                errors.append(f"'{n}' needs UVs; use crt/screen_glass(...).only('screen')")
        if self.tris > budget:
            (warns if draft else errors).append(f"{self.tris} triangles, budget {budget}. Heaviest: {self.cost()[:8]}")
        b0, b1 = self.bounds()
        h = b1[2] - b0[2]
        if not lo <= h <= hi:
            warns.append(f"height {h:.2f} m outside {lo}-{hi}")
        if abs(b0[2]) > 0.02:
            warns.append(f"lowest point is at {b0[2]:.3f} m, expected 0")
        if self.surfaces > SURFACE_WARN.get(self.kind, 70):
            warns.append(f"{self.surfaces} surfaces; reuse materials within a part")
        if errors:
            raise ValueError(f"{self.id}: " + "; ".join(errors))
        return warns

    def cost(self):
        c = Counter()
        for n, p in self.parts.items():
            for q in p.geo.pieces:
                c[f"{n}/{q.src}"] += q.tris
        return c.most_common()

    # --- build ---
    def realise(self, ao=True) -> "Model":
        """Create the Blender objects, one per part, parented and with joint origins."""
        col = bpy.context.scene.collection
        for name, part in self.parts.items():
            me = _mesh(name, part.geo.xf(part.matrix.inverted()))
            ob = bpy.data.objects.new(name, me)
            col.objects.link(ob)
            self.objects[name] = ob
        for name, part in self.parts.items():
            ob = self.objects[name]
            if part.parent:
                ob.parent = self.objects[part.parent]
                ob.matrix_basis = self.parts[part.parent].matrix.inverted() @ part.matrix
            else:
                ob.matrix_basis = part.matrix
        for name, pos in self.markers.items():
            ob = bpy.data.objects.new(name, None)
            ob.location = pos
            col.objects.link(ob)
            self.objects[name] = ob
        _harden(list(self.objects.values()))
        bpy.context.view_layer.update()
        if ao:
            _bake_ao([o for o in self.objects.values() if o.type == "MESH"])
        return self

    def dress(self):
        """Swap export materials for studio materials (and faces on screens)."""
        b0, b1 = self.bounds()
        scale = max(b1[2] - b0[2], 0.3) / 1.8
        for name, ob in self.objects.items():
            if ob.type != "MESH":
                continue
            for i, m in enumerate(ob.data.materials):
                ob.data.materials[i] = materials.rich(m.name.split(".")[0], scale)
            if name in self.face_art:
                look, color = self.face_art[name]
                ob.data.materials[0] = materials.screen(color, faces.image(look), f"{color}.{look}.studio")
        return self

    def export(self, out_dir=None) -> Path:
        """Write assets/models/<folder>/<id>.glb. Call after realise() and before dress()."""
        folder = Path(out_dir) if out_dir else ROOT / "assets/models" / KINDS[self.kind][0]
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{self.id}.glb"
        bpy.ops.object.select_all(action="DESELECT")
        for o in self.objects.values():
            o.select_set(True)
        bpy.ops.export_scene.gltf(
            filepath=str(path), export_format="GLB", use_selection=True, export_yup=True,
            export_apply=False, export_animations=False, export_materials="EXPORT",
            export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_normals=True,
            export_texcoords=True, export_cameras=False, export_lights=False)
        return path


def _mesh(name, geo: Geo):
    """Concatenate pieces into one mesh with material slots, UVs, sharp edges and wear colour."""
    cos, faces_, mats, edge, uvs, soft, base = [], [], [], [], [], [], 0
    names = sorted({m for p in geo.pieces for m in p.mats})
    slot = {m: i for i, m in enumerate(names)}
    has_uv = any(p.uv for p in geo.pieces)
    for p in geo.pieces:
        cos.append(p.co)
        faces_ += [tuple(i + base for i in f) for f in p.faces]
        mats += [slot[m] for m in p.mats]
        edge += p.edge
        soft += [p.sharp] * len(p.faces)
        if has_uv:
            uvs += [c for f in (p.uv or [((0, 0),) * len(f) for f in p.faces]) for c in f]
        base += len(p.co)
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.concatenate(cos).tolist(), [], faces_)
    for m in names:
        me.materials.append(materials.flat(m))
    me.polygons.foreach_set("material_index", mats)
    me.polygons.foreach_set("use_smooth", [True] * len(faces_))
    counts = np.array([len(f) for f in faces_])
    layer = me.uv_layers.new(name="UVMap")
    data = np.array(uvs, float) if has_uv else _box_uv(me, counts)
    layer.data.foreach_set("uv", data.ravel())
    att = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    rgba = np.ones((counts.sum(), 4))
    rgba[:, 1] = np.repeat(np.array(edge, float), counts)
    att.data.foreach_set("color", rgba.ravel())
    me.color_attributes.active_color = att
    _mark_sharp(me, counts, np.array(soft))
    return me


def _box_uv(me, counts):
    """Planar UVs per face along its dominant axis; 1 UV unit = 1 metre."""
    n = np.empty(len(counts) * 3)
    me.polygons.foreach_get("normal", n)
    ax = np.repeat(np.abs(n.reshape(-1, 3)).argmax(1), counts)
    vi = np.empty(counts.sum(), int)
    me.loops.foreach_get("vertex_index", vi)
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    c = co.reshape(-1, 3)[vi]
    u = np.where(ax == 0, c[:, 1], c[:, 0])
    v = np.where(ax == 2, c[:, 1], c[:, 2])
    return np.stack([u, v], 1)


def _mark_sharp(me, counts, limits):
    nl = counts.sum()
    ei = np.empty(nl, int)
    me.loops.foreach_get("edge_index", ei)
    n = np.empty(len(counts) * 3)
    me.polygons.foreach_get("normal", n)
    n = n.reshape(-1, 3)
    poly = np.repeat(np.arange(len(counts)), counts)
    order = np.argsort(ei, kind="stable")
    e, p = ei[order], poly[order]
    same = np.flatnonzero(e[1:] == e[:-1])
    a, b = p[same], p[same + 1]
    ang = np.degrees(np.arccos(np.clip((n[a] * n[b]).sum(1), -1, 1)))
    sharp = np.zeros(len(me.edges), bool)
    sharp[e[same]] = ang > np.minimum(limits[a], limits[b])
    att = me.attributes.get("sharp_edge") or me.attributes.new("sharp_edge", "BOOLEAN", "EDGE")
    att.data.foreach_set("value", sharp)


def _harden(objs):
    """Bake face-weighted normals so bevels read as moulded edges."""
    meshes = [o for o in objs if o.type == "MESH"]
    for o in meshes:
        mod = o.modifiers.new("wn", "WEIGHTED_NORMAL")
        mod.keep_sharp, mod.weight = True, 50
    dg = bpy.context.evaluated_depsgraph_get()
    new = [bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
           for o in meshes]
    for o, me in zip(meshes, new):
        old, name = o.data, o.data.name
        o.modifiers.clear()
        o.data = me
        bpy.data.meshes.remove(old)
        me.name = name


def _bake_ao(objs, rays=AO_RAYS):
    """COLOR_0.r = ambient occlusion, .g = worn bevel mask, .b = height 0-1."""
    cos, polys, base = [], [], 0
    for o in objs:
        w = np.array(o.matrix_world)
        co = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", co)
        cos.append(co.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3])
        polys += [tuple(v + base for v in p.vertices) for p in o.data.polygons]
        base += len(o.data.vertices)
    allco = np.concatenate(cos)
    lo, hi = allco.min(0), allco.max(0)
    floor = len(allco)
    ext = 50.0
    ground = [(-ext, -ext, lo[2] - .002), (ext, -ext, lo[2] - .002), (ext, ext, lo[2] - .002), (-ext, ext, lo[2] - .002)]
    tree = BVHTree.FromPolygons([Vector(c) for c in allco] + [Vector(g) for g in ground],
                                polys + [tuple(range(floor, floor + 4))])
    height = max(hi[2] - lo[2], 0.3)
    reach = height * 0.16
    dirs = _hemisphere(rays)
    for o, co in zip(objs, cos):
        rot = o.matrix_world.to_3x3()
        vals = np.empty(len(co))
        for i, v in enumerate(o.data.vertices):
            vals[i] = _occlusion(tree, Vector(co[i]), (rot @ v.normal).normalized(), dirs, reach, height)
        vi = np.empty(len(o.data.loops), int)
        o.data.loops.foreach_get("vertex_index", vi)
        att = o.data.color_attributes["Color"]
        rgba = np.empty(len(vi) * 4)
        att.data.foreach_get("color", rgba)
        rgba = rgba.reshape(-1, 4)
        rgba[:, 0] = vals[vi]
        rgba[:, 2] = np.clip((co[vi, 2] - lo[2]) / height, 0, 1)
        att.data.foreach_set("color", rgba.ravel())


def _hemisphere(n):
    out = []
    for i in range(n):
        u, a = (i + 0.5) / n, i * 2.399963
        r = math.sqrt(u)
        out.append((r * math.cos(a), r * math.sin(a), math.sqrt(1 - u)))
    return out


def _occlusion(tree, p, n, dirs, reach, height):
    t = n.orthogonal().normalized()
    b = n.cross(t)
    o = p + n * (0.002 * height)
    open_ = 0.0
    for x, y, z in dirs:
        hit = tree.ray_cast(o, t * x + b * y + n * z, reach)[3]
        open_ += 1.0 if hit is None else hit / reach
    return open_ / len(dirs)
