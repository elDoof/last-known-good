"""Immutable geometry container used by every kit function.

A Geo is a tuple of Pieces (plain numpy data, no bpy objects). Every method returns a new Geo,
so parts can be stored in variables, copied, mirrored and scattered freely.

Axes are Blender's: Z up, creature front is -Y, creature's own left is +X. The exporter turns
that into glTF Y up, facing +Z.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

import bmesh
import numpy as np
from mathutils import Matrix, Vector

SHARP_DEG = 50.0
FACING = {"front": (0, 0, 0), "back": (0, 0, 180), "left": (0, 0, 90), "right": (0, 0, -90),
          "top": (-90, 0, 0), "bottom": (90, 0, 0)}
STANDING = {"top": (0, 0, 0), "bottom": (180, 0, 0), "front": (90, 0, 0), "back": (-90, 0, 0),
            "left": (0, 90, 0), "right": (0, -90, 0)}


@dataclass(frozen=True)
class Piece:
    co: np.ndarray            # (N,3) vertex positions
    faces: tuple              # tuple of vertex index tuples
    mats: tuple               # material name per face
    edge: tuple               # per face: True when the face is a bevel (receives edge wear)
    uv: tuple | None = None   # per face tuple of (u,v), only for screens and prints
    src: str = ""             # constructor name, used by the triangle report
    tag: str = ""             # selection tag, see Geo.only
    sharp: float = SHARP_DEG  # dihedral angle above which an edge is shaded hard

    @property
    def tris(self) -> int:
        return sum(len(f) - 2 for f in self.faces)


def _euler(rx: float, ry: float, rz: float) -> Matrix:
    return (Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Rotation(math.radians(ry), 4, "Y")
            @ Matrix.Rotation(math.radians(rx), 4, "X"))


def _transform(piece: Piece, m: Matrix) -> Piece:
    a = np.array(m)
    co = piece.co @ a[:3, :3].T + a[:3, 3]
    if np.linalg.det(a[:3, :3]) >= 0:
        return replace(piece, co=co)
    uv = None if piece.uv is None else tuple(tuple(reversed(u)) for u in piece.uv)
    return replace(piece, co=co, faces=tuple(tuple(reversed(f)) for f in piece.faces), uv=uv)


class Geo:
    """An immutable bag of mesh pieces. Combine with +, sum() or Geo.join."""

    __slots__ = ("pieces",)

    def __init__(self, pieces=()):
        object.__setattr__(self, "pieces", tuple(pieces))

    def __setattr__(self, *_):
        raise AttributeError("Geo is immutable; use the returned copy")

    def __add__(self, other: "Geo") -> "Geo":
        return Geo(self.pieces + other.pieces)

    def __radd__(self, other):
        return self if other == 0 else NotImplemented

    @staticmethod
    def join(*geos) -> "Geo":
        out = []
        for g in geos:
            if g is None:
                continue
            if isinstance(g, Geo):
                out.extend(g.pieces)
            else:
                out.extend(Geo.join(*g).pieces)
        return Geo(out)

    # --- transforms (degrees, applied about the world origin) ---
    def xf(self, m: Matrix) -> "Geo":
        return Geo(_transform(p, m) for p in self.pieces)

    def at(self, x=0.0, y=0.0, z=0.0) -> "Geo":
        if hasattr(x, "__len__"):
            x, y, z = x
        return self.xf(Matrix.Translation((x, y, z)))

    def rot(self, x=0.0, y=0.0, z=0.0, about=None) -> "Geo":
        r = _euler(x, y, z)
        if about is not None:
            r = Matrix.Translation(about) @ r @ Matrix.Translation(-Vector(about))
        return self.xf(r)

    def rx(self, d) -> "Geo":
        return self.rot(x=d)

    def ry(self, d) -> "Geo":
        return self.rot(y=d)

    def rz(self, d) -> "Geo":
        return self.rot(z=d)

    def scale(self, x=1.0, y=None, z=None) -> "Geo":
        y = x if y is None else y
        z = x if z is None else z
        return self.xf(Matrix.Diagonal((x, y, z, 1.0)))

    def mirror(self, axis="x") -> "Geo":
        return self.scale(*[-1.0 if a == axis else 1.0 for a in "xyz"])

    def both(self, axis="x") -> "Geo":
        """This geometry plus its mirror image."""
        return self + self.mirror(axis)

    def face(self, side: str) -> "Geo":
        """Turn a mountable part (modelled facing -Y, wall at y=0) towards another side."""
        return self.rot(*FACING[side])

    def stand(self, side: str) -> "Geo":
        """Turn a standing part (modelled on z=0, growing up) so it grows out of another side."""
        return self.rot(*STANDING[side])

    def aim(self, direction, roll=0.0) -> "Geo":
        """Turn a standing part so its +Z points along direction."""
        q = Vector(direction).normalized().to_track_quat("Z", "Y")
        return self.xf(q.to_matrix().to_4x4() @ Matrix.Rotation(math.radians(roll), 4, "Z"))

    def ground(self) -> "Geo":
        return self.at(0, 0, -self.bounds()[0][2])

    def centre(self) -> "Geo":
        lo, hi = self.bounds()
        return self.at(*(-(lo + hi) / 2))

    # --- edits ---
    def mat(self, new: str, old: str | None = None) -> "Geo":
        """Repaint every face, or only faces using material old."""
        return Geo(replace(p, mats=tuple(new if old in (None, m) else m for m in p.mats))
                   for p in self.pieces)

    def tag(self, name: str) -> "Geo":
        return Geo(replace(p, tag=name) for p in self.pieces)

    def only(self, name: str) -> "Geo":
        return Geo(p for p in self.pieces if p.tag == name)

    def without(self, name: str) -> "Geo":
        return Geo(p for p in self.pieces if p.tag != name)

    def warp(self, fn) -> "Geo":
        """Move every vertex with fn((N,3) array) -> (N,3) array. Subdivide first if needed."""
        return Geo(replace(p, co=np.asarray(fn(p.co.copy()), dtype=float)) for p in self.pieces)

    def bend(self, degrees: float, length: float) -> "Geo":
        """Bend geometry growing along +Z over `length` forwards (towards -Y)."""
        rad = length / math.radians(degrees)

        def fn(c):
            t = np.clip(c[:, 2], 0, length) / rad
            over = c[:, 2] - np.clip(c[:, 2], 0, length)
            y = c[:, 1]
            ny = -(rad - (rad + y) * np.cos(t)) - over * np.sin(t)
            nz = (rad + y) * np.sin(t) + over * np.cos(t)
            return np.stack([c[:, 0], ny, nz], 1)
        return self.warp(fn)

    def subdivide(self, cuts=2) -> "Geo":
        def one(p):
            bm = to_bmesh(p)
            bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
            return from_bmesh(bm, p.mats[0], p.src, tag=p.tag, sharp=p.sharp)
        return Geo(one(p) for p in self.pieces)

    # --- queries ---
    def bounds(self):
        co = np.concatenate([p.co for p in self.pieces])
        return co.min(0), co.max(0)

    @property
    def size(self):
        lo, hi = self.bounds()
        return hi - lo

    @property
    def tris(self) -> int:
        return sum(p.tris for p in self.pieces)


class Pose:
    """A lean, twist or step applied to upright work. Call it with a Geo or a point."""

    def __init__(self, x=0.0, y=0.0, z=0.0, about=(0, 0, 0), move=(0, 0, 0), scale=1.0):
        a = Vector(about)
        self.m = (Matrix.Translation(a + Vector(move)) @ _euler(x, y, z) @ Matrix.Scale(scale, 4)
                  @ Matrix.Translation(-a))

    def __call__(self, thing):
        return thing.xf(self.m) if isinstance(thing, Geo) else tuple(self.m @ Vector(thing))


# --- repetition helpers ---
def row(geo: Geo, n: int, step) -> Geo:
    """n copies spaced by step (x,y,z), centred on the origin."""
    s = np.array(step, dtype=float)
    return Geo.join(geo.at(*(s * (i - (n - 1) / 2))) for i in range(n))


def grid(geo: Geo, nx: int, ny: int, step_x, step_y) -> Geo:
    """nx by ny copies, centred on the origin."""
    return row(row(geo, nx, step_x), ny, step_y)


def ring(geo: Geo, n: int, axis="z", start=0.0, arc=360.0) -> Geo:
    """n copies turned about an axis. Offset the geometry from the axis first."""
    step = arc / n if abs(arc) >= 360 else arc / max(n - 1, 1)
    return Geo.join(geo.rot(**{axis: start + step * i}) for i in range(n))


# --- bmesh bridge ---
def to_bmesh(p: Piece) -> bmesh.types.BMesh:
    bm = bmesh.new()
    vs = [bm.verts.new(c) for c in p.co]
    names = sorted(set(p.mats))
    lay = bm.faces.layers.int.new("edge")
    for f, m, e in zip(p.faces, p.mats, p.edge):
        try:
            bf = bm.faces.new([vs[i] for i in f])
        except ValueError:
            continue
        bf.material_index = names.index(m)
        bf[lay] = int(e)
    bm.normal_update()
    return bm


def from_bmesh(bm, mats, src="", edge_faces=(), tag="", sharp=SHARP_DEG) -> Piece:
    """Read a bmesh into a Piece and free it. mats: one name, or a list indexed by material_index."""
    bm.verts.index_update()
    lay = bm.faces.layers.int.get("edge")
    marked = set(edge_faces)
    co = np.array([v.co[:] for v in bm.verts], dtype=float)
    faces, fm, fe = [], [], []
    for f in bm.faces:
        faces.append(tuple(v.index for v in f.verts))
        fm.append(mats if isinstance(mats, str) else mats[min(f.material_index, len(mats) - 1)])
        fe.append(f in marked or bool(lay and f[lay]))
    bm.free()
    return Piece(co, tuple(faces), tuple(fm), tuple(fe), None, src, tag, sharp)


def bevel(geo: Geo, width=0.006, seg=2, angle=30.0) -> Geo:
    """Bevel all edges sharper than angle. For hulls and boolean results."""
    def one(p):
        bm = to_bmesh(p)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        lim = math.radians(angle)
        es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > lim]
        res = bmesh.ops.bevel(bm, geom=es, offset=width, segments=seg, profile=0.5,
                              affect="EDGES", clamp_overlap=True, material=-1)
        return from_bmesh(bm, sorted(set(p.mats)), p.src, res["faces"], p.tag, p.sharp)
    return Geo(one(p) for p in geo.pieces)
