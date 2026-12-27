"""2D outlines and bevelled solid primitives. All sizes in metres, angles in degrees."""
from __future__ import annotations

import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise
from mathutils.geometry import tessellate_polygon

from .geo import Geo, Piece, bevel, from_bmesh, to_bmesh

FONT_DIR = "datafiles/fonts"
FONTS = {"sans": "Inter.woff2", "mono": "DejaVuSansMono.woff2"}


# ---------------------------------------------------------------- outlines (lists of (x, z), CCW)
def rect2(w, h, r=0.0, n=3, cx=0.0, cz=0.0):
    """Rounded rectangle. r may be one radius or four (bl, br, tr, tl)."""
    rs = r if hasattr(r, "__len__") else (r,) * 4
    pts = []
    corners = ((-1, -1, 180), (1, -1, 270), (1, 1, 0), (-1, 1, 90))
    for (sx, sz, a0), rad in zip(corners, rs):
        x, z = cx + sx * (w / 2 - rad), cz + sz * (h / 2 - rad)
        if rad <= 0:
            pts.append((x, z))
            continue
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((x + rad * math.cos(a), z + rad * math.sin(a)))
    return pts


def circle2(r, n=20, cx=0.0, cz=0.0, start=0.0):
    """Circle or regular polygon with n points."""
    return [(cx + r * math.cos(math.radians(start) + math.tau * i / n),
             cz + r * math.sin(math.radians(start) + math.tau * i / n)) for i in range(n)]


def gear2(r, teeth=12, depth=0.15):
    """Gear outline; depth is the tooth height as a fraction of r."""
    pts = []
    for i in range(teeth):
        for f, k in ((0.0, 1 - depth), (0.25, 1 - depth), (0.35, 1.0), (0.65, 1.0), (0.75, 1 - depth)):
            a = math.tau * (i + f) / teeth
            pts.append((r * k * math.cos(a), r * k * math.sin(a)))
    return pts


def dshape2(w, h, r=0.008, slant=0.12, n=3):
    """D-sub shell outline: rounded trapezoid, wide edge up."""
    k = h * slant * 2
    return round2([(-w / 2 + k, -h / 2), (w / 2 - k, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], r, n)


def round2(pts, r, n=3):
    """Round every corner of a polygon with radius r."""
    out, m = [], len(pts)
    for i in range(m):
        p, a, b = Vector(pts[i]), Vector(pts[i - 1]), Vector(pts[(i + 1) % m])
        u, v = (a - p), (b - p)
        lim = min(u.length, v.length) * 0.49
        u.normalize(), v.normalize()
        half = max(math.acos(max(-1, min(1, u.dot(v)))) / 2, 0.05)
        d = min(r / math.tan(half), lim)
        p0, p1 = p + u * d, p + v * d
        for k in range(n + 1):
            t = k / n
            q = p0 * (1 - t) ** 2 + p * 2 * t * (1 - t) + p1 * t * t
            out.append((q.x, q.y))
    return out


def _area(pts):
    return 0.5 * sum(pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1] for i in range(len(pts)))


def inset2(pts, d):
    """Offset a CCW polygon inwards by d (negative grows it)."""
    n, out = len(pts), []
    for i in range(n):
        a, p, b = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n])
        e0, e1 = (p - a), (b - p)
        if e0.length < 1e-9 or e1.length < 1e-9:
            out.append(tuple(p))
            continue
        n0, n1 = Vector((-e0.y, e0.x)).normalized(), Vector((-e1.y, e1.x)).normalized()
        m = n0 + n1
        k = max(m.length_squared / 2, 0.35)
        q = p + m * (d / k)
        out.append((q.x, q.y))
    return out


# ---------------------------------------------------------------- solids
def box(w, d, h, r=0.008, seg=None, mat="putty", taper=(1.0, 1.0), shift=(0.0, 0.0)):
    """Rounded box centred on the origin. taper scales the top face in x,y; shift slides it.

    seg None: one bevel segment for small radii, two from 9 mm up."""
    seg = seg or (2 if r >= 0.009 else 1)
    bm = bmesh.new()
    vs = []
    for z in (-1, 1):
        tx, ty = taper if z > 0 else (1, 1)
        sx, sy = shift if z > 0 else (0, 0)
        for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            vs.append(bm.verts.new((x * w / 2 * tx + sx, y * d / 2 * ty + sy, z * h / 2)))
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([vs[i] for i in f])
    marked = ()
    r = min(r, 0.49 * min(w * min(1, taper[0]), d * min(1, taper[1]), h))
    if r > 0:
        res = bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=seg, profile=0.5,
                              affect="EDGES", clamp_overlap=True)
        marked = res["faces"]
    return Geo([from_bmesh(bm, mat, "box", marked)])


def slab(outline, depth, r=0.004, holes=(), seg=2, mat="putty", back=True, face_mat=None):
    """Extrude a 2D outline with bevelled rims and optional holes.

    Mountable: back sits on y=0, front at y=-depth. back=False omits the hidden rear face.
    """
    loops = [list(outline) if _area(outline) > 0 else list(reversed(outline))]
    loops += [list(reversed(h)) if _area(h) > 0 else list(h) for h in holes]
    r = min(r, depth * 0.49 if back else depth * 0.95)
    rings = []  # (inset, y)
    if back and r > 0:
        rings += [(r * (1 - math.sin(a)), -r * (1 - math.cos(a))) for a in _arc(seg)]
    else:
        rings.append((0.0, 0.0))
    rings += [(r * (1 - math.cos(a)), -depth + r * (1 - math.sin(a))) for a in _arc(seg)] if r > 0 \
        else [(0.0, -depth)]
    co, faces, edge, mats = [], [], [], []
    starts = []
    n_wall = seg if back and r > 0 else 0
    for loop in loops:
        base, n = len(co), len(loop)
        starts.append((base, n))
        for ins, y in rings:
            co += [(x, y, z) for x, z in (inset2(loop, ins) if ins else loop)]
        for k in range(len(rings) - 1):
            for i in range(n):
                a, b = base + k * n + i, base + k * n + (i + 1) % n
                faces.append((a, b, b + n, a + n))
                edge.append(k != n_wall)
                mats.append(mat)
    for ring_i, flip, use in ((len(rings) - 1, False, face_mat or mat), (0, True, mat)):
        if flip and not back:
            continue
        idx = [[b + ring_i * n + i for i in range(n)] for b, n in starts]
        caps = [tuple(idx[0])] if len(idx) == 1 else _tess(co, idx)
        faces += [tuple(reversed(c)) if flip else c for c in caps]
        edge += [False] * len(caps)
        mats += [use] * len(caps)
    return Geo([Piece(np.array(co), tuple(faces), tuple(mats), tuple(edge), None, "slab")])


def _arc(seg):
    return [math.pi / 2 * i / seg for i in range(seg + 1)]


def _tess(co, idx):
    flat = [i for loop in idx for i in loop]
    tris = tessellate_polygon([[Vector((co[i][0], co[i][2], 0)) for i in loop] for loop in idx])
    out = []
    for t in tris:
        a, b, c = (flat[i] for i in t)
        cross = ((co[b][0] - co[a][0]) * (co[c][2] - co[a][2])
                 - (co[c][0] - co[a][0]) * (co[b][2] - co[a][2]))
        if abs(cross) > 1e-14:
            out.append((a, b, c) if cross > 0 else (a, c, b))
    return out


def lathe(profile, seg=24, mat="putty", arc=360.0, edge=(), sharp=50.0):
    """Spin a profile [(radius, z), ...] about Z. List it bottom to top along the outside.

    mat may be a list with one name per profile segment. edge lists segment indices that wear.
    End points with radius > 0 are capped flat; radius 0 makes a cone tip.
    """
    full = abs(arc) >= 360
    cols = seg if full else seg + 1
    co, ringidx = [], []
    for r, z in profile:
        if r <= 1e-9:
            ringidx.append([len(co)])
            co.append((0, 0, z))
            continue
        ringidx.append(list(range(len(co), len(co) + cols)))
        for i in range(cols):
            a = math.radians(arc) * i / seg
            co.append((r * math.cos(a), r * math.sin(a), z))
    nseg = len(profile) - 1
    names = list(mat) if not isinstance(mat, str) else [mat] * nseg
    faces, mats, edges = [], [], []

    def put(f, k, cap=False):
        faces.append(f), mats.append(names[min(k, nseg - 1)]), edges.append(k in edge and not cap)
    for k in range(nseg):
        a, b = ringidx[k], ringidx[k + 1]
        for i in range(seg):
            j = (i + 1) % cols
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                put((a[0], b[j], b[i]), k)
            elif len(b) == 1:
                put((a[i], a[j], b[0]), k)
            else:
                put((a[i], a[j], b[j], b[i]), k)
    if full and len(ringidx[0]) > 1:
        put(tuple(reversed(ringidx[0])), 0, True)
    if full and len(ringidx[-1]) > 1:
        put(tuple(ringidx[-1]), nseg - 1, True)
    return Geo([Piece(np.array(co, float), tuple(faces), tuple(mats), tuple(edges), None, "lathe",
                      "", sharp)])


def cyl(r, h, bev=0.004, seg=24, mat="steel", r2=None, cap_mat=None):
    """Bevelled cylinder (or cone, with r2 the top radius) standing on z=0."""
    r2 = r if r2 is None else r2
    b = min(bev, h * 0.49, r * 0.9, max(r2, 1e-4) * 0.9)
    prof = [(r - b, 0), (r, b), (r2, h - b), (max(r2 - b, 0), h)]
    g = lathe(prof, seg, mat, edge=(0, 2))
    if cap_mat:
        p = g.pieces[0]
        g = Geo([Piece(p.co, p.faces, p.mats[:-1] + (cap_mat,), p.edge, None, "cyl")])
    return g


def ringcyl(r, r_in, h, bev=0.004, seg=24, mat="steel", mounted=False):
    """Bevelled hollow cylinder standing on z=0. mounted=True drops the hidden underside (half the cost)."""
    if mounted:
        b = min(bev, h * 0.45, (r - r_in) * 0.45)
        return _open_lathe([(r, 0), (r, h - b), (r - b, h), (r_in, h), (r_in, 0)], seg, mat, (1,))
    b = min(bev, h * 0.45, (r - r_in) * 0.45)
    prof = [(r_in, h - b), (r_in, b), (r_in + b, 0), (r - b, 0), (r, b), (r, h - b), (r - b, h),
            (r_in + b, h), (r_in, h - b)]
    return _open_lathe(prof, seg, mat, (1, 3, 5, 7))


def _open_lathe(prof, seg, mat, edge):
    p = lathe(prof, seg, mat, edge=edge).pieces[0]
    n = len(p.faces) - 2  # drop the two flat caps
    return Geo([Piece(p.co, p.faces[:n], p.mats[:n], p.edge[:n], None, "ringcyl")])


def sphere(r, seg=20, rings=12, mat="putty", squash=1.0):
    """Ball centred on the origin; squash scales its height."""
    prof = [(r * math.sin(math.pi * i / rings), -r * squash * math.cos(math.pi * i / rings))
            for i in range(rings + 1)]
    prof[0], prof[-1] = (0, prof[0][1]), (0, prof[-1][1])
    return lathe(prof, seg, mat, sharp=80)


def dome(r, h, seg=20, rings=5, mat="glass", base=True):
    """Spherical cap: radius r at z=0, height h."""
    prof = [(r * math.cos(math.pi / 2 * i / rings), h * math.sin(math.pi / 2 * i / rings))
            for i in range(rings)] + [(0, h)]
    if not base:
        g = lathe(prof, seg, mat, sharp=80).pieces[0]
        return Geo([Piece(g.co, g.faces[:-1], g.mats[:-1], g.edge[:-1], None, "dome", "", 80)])
    return lathe(prof, seg, mat, sharp=60)


def capsule(r, h, seg=16, rings=4, mat="rubber"):
    """Pill of total height h standing on z=0."""
    lo = [(r * math.sin(math.pi / 2 * i / rings), r - r * math.cos(math.pi / 2 * i / rings))
          for i in range(rings + 1)]
    hi = [(x, h - z) for x, z in reversed(lo)]
    lo[0], hi[-1] = (0, 0), (0, h)
    return lathe(lo + hi, seg, mat, sharp=80)


def torus(R, r, seg=24, tseg=8, mat="rubber", arc=360.0):
    """Ring of radius R and thickness r lying flat; arc below 360 makes a hook."""
    pts = [(R * math.cos(math.radians(arc) * i / seg), R * math.sin(math.radians(arc) * i / seg), 0)
           for i in range(seg if arc >= 360 else seg + 1)]
    return sweep(circle2(r, tseg), pts, mat=mat, closed=arc >= 360, up=(0, 0, 1))


# ---------------------------------------------------------------- sweeps
def curve_pts(pts, sub=6, closed=False):
    """Catmull-Rom resample through the given points."""
    p = [Vector(q) for q in pts]
    n = len(p)
    if n < 3 and not closed:
        return [p[0].lerp(p[-1], i / sub) for i in range(sub + 1)]
    out = []
    for i in range(n if closed else n - 1):
        p1, p2 = p[i], p[(i + 1) % n]
        p0 = p[i - 1] if (i or closed) else p1 * 2 - p2
        p3 = p[(i + 2) % n] if (i + 2 < n or closed) else p2 * 2 - p1
        for k in range(sub):
            t = k / sub
            out.append(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    return out if closed else out + [p[-1]]


def bezier_pts(a, b, a_dir, b_dir, n=12):
    """Points of a cubic from a to b; a_dir/b_dir are the outgoing handles at each end."""
    a, b = Vector(a), Vector(b)
    h0, h1 = a + Vector(a_dir), b + Vector(b_dir)
    return [a * (1 - t) ** 3 + h0 * 3 * t * (1 - t) ** 2 + h1 * 3 * t * t * (1 - t) + b * t ** 3
            for t in (i / n for i in range(n + 1))]


def sweep(profile, path, mat="rubber", closed=False, caps=True, up=None, size=None, twist=0.0,
          src="sweep", sharp=70.0):
    """Sweep a 2D profile along a path with parallel-transport frames.

    size: None, or fn(t 0..1) -> scale or (sx, sz). up fixes the profile's z axis (ribbons).
    """
    path = [Vector(p) for p in path]
    n, m = len(path), len(profile)
    tang = [(path[(i + 1) % n] - path[i - 1]) if closed or 0 < i < n - 1 else
            (path[1] - path[0] if i == 0 else path[-1] - path[-2]) for i in range(n)]
    tang = [t.normalized() if t.length > 1e-9 else Vector((0, 0, 1)) for t in tang]
    ref = Vector(up) if up else (Vector((0, 0, 1)) if abs(tang[0].z) < 0.9 else Vector((0, 1, 0)))
    co, faces = [], []
    nrm = (ref - tang[0] * ref.dot(tang[0])).normalized()
    for i, (p, t) in enumerate(zip(path, tang)):
        base = Vector(up) if up else nrm
        nrm = base - t * base.dot(t)
        nrm = nrm.normalized() if nrm.length > 1e-6 else t.orthogonal().normalized()
        side = nrm.cross(t)
        f = i / max(n - 1, 1)
        s = size(f) if size else 1.0
        sx, sz = s if hasattr(s, "__len__") else (s, s)
        a = math.radians(twist) * f
        ca, sa = math.cos(a), math.sin(a)
        for x, z in profile:
            u, v = (x * ca - z * sa) * sx, (x * sa + z * ca) * sz
            co.append(tuple(p + side * u + nrm * v))
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for k in range(m):
            q = (k + 1) % m
            faces.append((i * m + k, j * m + k, j * m + q, i * m + q))
    if caps and not closed:
        faces.append(tuple(range(m)))
        faces.append(tuple(reversed(range((n - 1) * m, n * m))))
    g = Piece(np.array(co), tuple(faces), (mat,) * len(faces), (False,) * len(faces), None, src,
              "", sharp)
    return Geo([_outward(g)])


def _outward(p: Piece) -> Piece:
    """Flip all faces when the closed surface is inside out (signed volume test)."""
    vol = 0.0
    for f in p.faces:
        a = p.co[f[0]]
        for i in range(1, len(f) - 1):
            vol += float(np.dot(a, np.cross(p.co[f[i]], p.co[f[i + 1]])))
    if vol >= 0:
        return p
    return Piece(p.co, tuple(tuple(reversed(f)) for f in p.faces), p.mats, p.edge, p.uv, p.src,
                 p.tag, p.sharp)


def tube(pts, r, seg=8, mat="rubber", sub=6, closed=False, caps=True, size=None):
    """Round tube through points (smoothed). sub=0 keeps the points as given."""
    path = curve_pts(pts, sub, closed) if sub else pts
    return sweep(circle2(r, seg), path, mat, closed, caps, size=size, src="tube")


def loft(sections, mat="putty", caps=True, sharp=50.0):
    """Skin through sections [(outline, (x,y,z)), ...]; outlines lie in XY, equal point counts."""
    co, faces, m = [], [], len(sections[0][0])
    for outline, pos in sections:
        x0, y0, z0 = pos if hasattr(pos, "__len__") else (0, 0, pos)
        co += [(x + x0, y + y0, z0) for x, y in outline]
    for i in range(len(sections) - 1):
        for k in range(m):
            q = (k + 1) % m
            faces.append((i * m + k, i * m + q, (i + 1) * m + q, (i + 1) * m + k))
    if caps:
        faces += [tuple(reversed(range(m))), tuple(range((len(sections) - 1) * m, len(sections) * m))]
    p = Piece(np.array(co, float), tuple(faces), (mat,) * len(faces), (False,) * len(faces), None,
              "loft", "", sharp)
    return Geo([_outward(p)])


def hull(points, r=0.01, seg=2, mat="putty"):
    """Bevelled convex hull. The quickest route to fists, skulls and chunky plates."""
    bm = bmesh.new()
    for p in points:
        bm.verts.new(p)
    res = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    junk = [v for v in res["geom_interior"] + res["geom_unused"] if isinstance(v, bmesh.types.BMVert)]
    if junk:
        bmesh.ops.delete(bm, geom=list(set(junk)), context="VERTS")
    bmesh.ops.dissolve_limit(bm, angle_limit=0.02, verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    marked = ()
    if r > 0:
        marked = bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=seg, profile=0.5,
                                 affect="EDGES", clamp_overlap=True)["faces"]
    return Geo([from_bmesh(bm, mat, "hull", marked)])


# ---------------------------------------------------------------- text, booleans, noise
def text(s, size=0.1, depth=0.004, mat="graphite", font="sans", align="CENTER", res=2):
    """Extruded text. Mountable: back on y=0, reads from the front, vertically centred."""
    cu = bpy.data.curves.new("kit_text", "FONT")
    path = bpy.utils.system_resource("DATAFILES", path="fonts")
    file = FONTS.get(font, font)
    cu.font = bpy.data.fonts.load(file if "/" in file else f"{path}/{file}", check_existing=True)
    cu.body, cu.size, cu.extrude = s, size, depth / 2
    cu.align_x, cu.align_y, cu.resolution_u = align, "CENTER", res
    ob = bpy.data.objects.new("kit_text", cu)
    me = bpy.data.meshes.new_from_object(ob)
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.objects.remove(ob), bpy.data.curves.remove(cu), bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=size * 0.002)
    return Geo([from_bmesh(bm, mat, "text")]).rot(90).at(0, -depth / 2, 0)


def cut(geo: Geo, *cutters: Geo, rim=0.0, seg=1) -> Geo:
    """Boolean difference. Cut walls take the cutter's material. rim bevels the hard edges."""
    out = []
    for p in geo.pieces:
        names = sorted({*p.mats, *(m for c in cutters for q in c.pieces for m in q.mats)})
        target = _temp_object(p, names)
        tools = [_temp_object(q, names) for c in cutters for q in c.pieces]
        for t in tools:
            mod = target.modifiers.new("cut", "BOOLEAN")
            mod.operation, mod.object, mod.solver = "DIFFERENCE", t, "EXACT"
            mod.material_mode = "TRANSFER"
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(target.evaluated_get(dg), depsgraph=dg)
        used = [m.name for m in me.materials if m] or names
        bm = bmesh.new()
        bm.from_mesh(me)
        for o in (target, *tools):
            data = o.data
            bpy.data.objects.remove(o), bpy.data.meshes.remove(data)
        bpy.data.meshes.remove(me)
        used = [u.removeprefix("cut_") for u in used]
        out.append(from_bmesh(bm, used, "cut", tag=p.tag, sharp=p.sharp))
    g = Geo(out)
    return bevel(g, rim, seg, 40) if rim else g


def _temp_object(p: Piece, names):
    bm = to_bmesh(p)
    order = sorted(set(p.mats))
    for f in bm.faces:
        f.material_index = names.index(order[f.material_index])
    me = bpy.data.meshes.new("kit_cut")
    bm.to_mesh(me)
    bm.free()
    for n in names:
        me.materials.append(bpy.data.materials.get("cut_" + n) or bpy.data.materials.new("cut_" + n))
    ob = bpy.data.objects.new("kit_cut", me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def lumpy(geo: Geo, amp=0.02, scale=4.0, seed=0) -> Geo:
    """Push vertices along a smooth noise field. Good for melted, swollen or fluffy things."""
    def fn(c):
        off = Vector((seed * 7.3, seed * 3.1, seed * 5.7))
        return np.array([Vector(p) + noise.noise_vector(Vector(p) * scale + off) * amp for p in c])
    return geo.warp(fn)


def blob(balls, res=0.03, mat="fur", smooth=2) -> Geo:
    """Melt spheres [((x,y,z), r), ...] into one skin with a voxel remesh of about res metres."""
    bm = bmesh.new()
    for c, r in balls:
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r, matrix=Matrix.Translation(c))
    me = bpy.data.meshes.new("kit_blob")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("kit_blob", me)
    bpy.context.scene.collection.objects.link(ob)
    rem = ob.modifiers.new("r", "REMESH")
    rem.mode, rem.voxel_size = "VOXEL", res
    if smooth:
        sm = ob.modifiers.new("s", "SMOOTH")
        sm.iterations, sm.factor = smooth, 0.6
    dg = bpy.context.evaluated_depsgraph_get()
    out = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    bm = bmesh.new()
    bm.from_mesh(out)
    bpy.data.objects.remove(ob), bpy.data.meshes.remove(me), bpy.data.meshes.remove(out)
    return Geo([from_bmesh(bm, mat, "blob", sharp=90)])
