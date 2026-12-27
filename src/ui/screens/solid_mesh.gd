class_name SolidMesh
extends RefCounted
## The two shapes the dioramas are mostly made of that Godot has no ready-made mesh for.

static var _meshes := {}


## A box with rounded edges. Boxes of the same size share one mesh.
static func rounded(size: Vector3, radius: float) -> ArrayMesh:
	var r := minf(radius, minf(size.x, minf(size.y, size.z)) * 0.49)
	var key := "%.3f,%.3f,%.3f,%.3f" % [size.x, size.y, size.z, r]
	if _meshes.has(key):
		return _meshes[key]
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for axis in 3:
		for side: float in [-1.0, 1.0]:
			_face(tool, size * 0.5, r, axis, side)
	_meshes[key] = tool.commit()
	return _meshes[key]


static func _face(tool: SurfaceTool, half: Vector3, r: float, axis: int, side: float) -> void:
	var u := (axis + 1) % 3
	var v := (axis + 2) % 3
	var us := [-half[u], -half[u] + r * 0.35, -half[u] + r, half[u] - r, half[u] - r * 0.35, half[u]]
	var vs := [-half[v], -half[v] + r * 0.35, -half[v] + r, half[v] - r, half[v] - r * 0.35, half[v]]
	for i in 5:
		for j in 5:
			var corners := [[i, j], [i + 1, j + 1], [i + 1, j], [i, j], [i, j + 1], [i + 1, j + 1]]
			if side < 0.0:
				corners.reverse()
			for c: Array in corners:
				var p := Vector3.ZERO
				p[axis] = half[axis] * side
				p[u] = us[c[0]]
				p[v] = vs[c[1]]
				var core := p.clamp(-(half - Vector3.ONE * r), half - Vector3.ONE * r)
				var normal := (p - core).normalized()
				tool.set_normal(normal)
				tool.set_uv(Vector2(p[u] / half[u], p[v] / half[v]) * 0.5 + Vector2(0.5, 0.5))
				tool.add_vertex(core + normal * r)


## A hose of even thickness along a curve.
static func tube(curve: Curve3D, radius: float) -> ArrayMesh:
	const SIDES := 10
	var length := curve.get_baked_length()
	var count := clampi(int(length * 9.0), 6, 90)
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in count + 1:
		var frame := curve.sample_baked_with_rotation(length * i / count, true, true)
		for s in SIDES:
			var angle := TAU * s / SIDES
			var normal := frame.basis.x * cos(angle) + frame.basis.y * sin(angle)
			tool.set_normal(normal)
			tool.add_vertex(frame.origin + normal * radius)
	for i in count:
		for s in SIDES:
			var a := i * SIDES + s
			var b := i * SIDES + (s + 1) % SIDES
			for index: int in [a, b, a + SIDES, b, b + SIDES, a + SIDES]:
				tool.add_index(index)
	return tool.commit()
