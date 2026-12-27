class_name MeshKit
extends RefCounted
## Moulded shapes for the desk scene. Everything is a stack of rounded rectangles joined along Z, so
## bevels, tapers, frames and round things all come from one function with exact normals.

const CORNER := 5
const BEVEL_STEPS := 4


## `loops`: [{w, h, r, z, tilt}]. `tilt` turns the normal from outward (0) to forward (PI/2) or back (-PI/2).
static func loft(loops: Array, cap_front := true, cap_back := true) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var count := 4 * (CORNER + 1)
	for loop: Dictionary in loops:
		for i in count:
			var out := _point(loop, i)
			tool.set_normal(Vector3(out[1].x * cos(loop.tilt), out[1].y * cos(loop.tilt), sin(loop.tilt)))
			tool.set_uv(Vector2(out[0].x / loops[0].w + 0.5, 0.5 - out[0].y / loops[0].h))
			tool.add_vertex(Vector3(out[0].x, out[0].y, loop.z))
	for l in loops.size() - 1:
		for i in count:
			var a := l * count + i
			var b := l * count + (i + 1) % count
			var c := a + count
			var d := b + count
			for index: int in [a, c, b, b, c, d]:
				tool.add_index(index)
	var next := loops.size() * count
	if cap_back:
		next = _cap(tool, loops[0], next, false)
	if cap_front:
		_cap(tool, loops[-1], next, true)
	tool.generate_tangents()
	return tool.commit()


## Position and outward direction of point `i` around a rounded rectangle.
static func _point(loop: Dictionary, i: int) -> Array:
	var corner := i / (CORNER + 1)
	var angle := (corner + float(i % (CORNER + 1)) / CORNER) * PI * 0.5
	var dir := Vector2(cos(angle), sin(angle))
	var r := minf(loop.r, minf(loop.w, loop.h) * 0.5)
	var side: Vector2 = [Vector2(1, 1), Vector2(-1, 1), Vector2(-1, -1), Vector2(1, -1)][corner]
	return [Vector2(side.x * (loop.w * 0.5 - r), side.y * (loop.h * 0.5 - r)) + dir * r, dir]


static func _cap(tool: SurfaceTool, loop: Dictionary, first: int, front: bool) -> int:
	var count := 4 * (CORNER + 1)
	var facing := Vector3(0, 0, 1 if front else -1)
	for i in count + 1:
		var at: Vector2 = Vector2.ZERO if i == count else _point(loop, i)[0]
		tool.set_normal(facing)
		tool.set_uv(Vector2(at.x / loop.w + 0.5, 0.5 - at.y / loop.h))
		tool.add_vertex(Vector3(at.x, at.y, loop.z))
	for i in count:
		var pair := [i, (i + 1) % count] if not front else [(i + 1) % count, i]
		for index: int in [pair[0], pair[1], count]:
			tool.add_index(first + index)
	return first + count + 1


## A quarter-round edge. `from` and `to` are tilts; the edge grows from the full outline to one smaller by `b`.
static func _bevel(w: float, h: float, r: float, z: float, b: float, front: bool) -> Array:
	var out := []
	for i in BEVEL_STEPS + 1:
		var t := float(i) / BEVEL_STEPS * PI * 0.5
		var inset := b * (1.0 - cos(t))
		var along := b - b * sin(t)
		out.append({"w": w - inset * 2.0, "h": h - inset * 2.0, "r": maxf(0.001, r - inset), "z": z - along if front else z + along, "tilt": t if front else -t})
	if not front:
		out.reverse()
	return out


## A block with rounded sides and edges. Depth runs along Z, centred.
static func box(size: Vector3, r := 0.08, b := 0.04) -> ArrayMesh:
	return loft(_bevel(size.x, size.y, r, -size.z * 0.5, b, false) + _bevel(size.x, size.y, r, size.z * 0.5, b, true))


## A block whose front is smaller than its back.
static func taper(back: Vector2, front: Vector2, depth: float, r := 0.08, b := 0.03) -> ArrayMesh:
	return loft(_bevel(back.x, back.y, r, -depth * 0.5, b, false) + _bevel(front.x, front.y, minf(r, minf(front.x, front.y) * 0.4), depth * 0.5, b, true))


## A frame with a sloped inner lip: outer size, opening, and how deep the opening goes.
static func frame(outer: Vector2, hole: Vector2, depth: float, sink: float, r := 0.1, b := 0.05) -> ArrayMesh:
	var z := depth * 0.5
	var loops := _bevel(outer.x, outer.y, r, -z, b, false) + _bevel(outer.x, outer.y, r, z, b, true)
	loops.append({"w": hole.x + 0.10, "h": hole.y + 0.10, "r": 0.12, "z": z, "tilt": PI * 0.5})
	loops.append({"w": hole.x + 0.10, "h": hole.y + 0.10, "r": 0.12, "z": z, "tilt": PI * 0.75})
	loops.append({"w": hole.x, "h": hole.y, "r": 0.09, "z": z - sink, "tilt": PI * 0.75})
	return loft(loops, false, true)


## Something turned on a lathe. `profile` is [[radius, height, tilt], ...] from the bottom up; the result stands on Y.
static func lathe(profile: Array, cap_top := true) -> ArrayMesh:
	var loops := profile.map(func(p: Array) -> Dictionary: return {"w": p[0] * 2.0, "h": p[0] * 2.0, "r": p[0], "z": p[1], "tilt": p[2]})
	return loft(loops, cap_top, true)


## A slightly bulging sheet with plain UVs, for the picture tube.
static func tube_face(size: Vector2, bulge: float) -> ArrayMesh:
	const STEPS := 14
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for y in STEPS + 1:
		for x in STEPS + 1:
			var uv := Vector2(x, y) / STEPS
			var p := uv * 2.0 - Vector2.ONE
			tool.set_uv(uv)
			tool.set_normal(Vector3(p.x * bulge * 2.0 / size.x, -p.y * bulge * 2.0 / size.y, 1.0).normalized())
			tool.add_vertex(Vector3(p.x * size.x * 0.5, -p.y * size.y * 0.5, bulge * (1.0 - p.length_squared() * 0.5)))
	for y in STEPS:
		for x in STEPS:
			var a := y * (STEPS + 1) + x
			for index: int in [a, a + 1, a + STEPS + 1, a + 1, a + STEPS + 2, a + STEPS + 1]:
				tool.add_index(index)
	tool.generate_tangents()
	return tool.commit()


## A mesh with one of the shared stage materials.
static func node(mesh: Mesh, material: String, at := Vector3.ZERO, turn := Vector3.ZERO) -> MeshInstance3D:
	var out := MeshInstance3D.new()
	out.mesh = mesh
	out.material_override = StageMaterials.named(material, false)
	out.position = at
	out.rotation_degrees = turn
	return out
