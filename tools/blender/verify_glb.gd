extends SceneTree
## Loads GLB files the way the game does and checks them against docs/CONTRACT.md section 12.
## Godot --headless --path <any project> -s <abs path>/verify_glb.gd -- <abs path to glb or folder> ...
## Exits with 1 if anything fails.

const PREFIXES: PackedStringArray = ["body", "head", "jaw", "eye", "arm_L", "arm_R", "leg_", "fan", "reel",
	"tail_", "antenna", "screen", "lamp", "float_", "orbit_", "cable_", "prop_", "fx_"]
const MATERIALS: PackedStringArray = ["putty", "putty_dark", "yellowed", "bone", "graphite", "black_glass", "smoke",
	"clear_tint", "pcb_green", "pcb_navy", "copper", "brass", "gold_pin", "steel", "dark_steel", "rust", "rubber",
	"orange", "oxblood", "teal", "paper", "card_stock", "ribbon", "cloth_dark", "tarp", "frost", "ice", "dust", "fur",
	"keycap", "keycap_dark", "label", "screen_amber", "screen_green", "screen_white", "led_red", "led_amber",
	"led_green", "led_white", "lavender", "sepia", "glass", "toner", "magenta"]
const MAX_TRIS := 60000

var _failures := 0


func _init() -> void:
	var files := PackedStringArray()
	for arg in OS.get_cmdline_user_args():
		_collect(arg, files)
	if files.is_empty():
		printerr("no GLB files given")
		quit(1)
		return
	for file in files:
		_check(file)
	print("VERIFIED %d files, %d problems" % [files.size(), _failures])
	quit(1 if _failures > 0 else 0)


func _collect(path: String, out: PackedStringArray) -> void:
	if path.ends_with(".glb"):
		out.append(path)
		return
	for sub in DirAccess.get_directories_at(path):
		_collect(path.path_join(sub), out)
	for file in DirAccess.get_files_at(path):
		if file.ends_with(".glb"):
			out.append(path.path_join(file))


func _fail(file: String, message: String) -> void:
	_failures += 1
	print("  PROBLEM %s: %s" % [file.get_file(), message])


func _check(file: String) -> void:
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	var err := doc.append_from_file(file, state)
	if err != OK:
		_fail(file, "cannot parse, error %d" % err)
		return
	var scene := doc.generate_scene(state)
	root.add_child(scene)
	var stats := {"tris": 0, "surfaces": 0, "meshes": 0, "names": [], "aabb": AABB(), "first": true, "color": true, "centres": {}}
	_walk(file, scene, scene, Transform3D.IDENTITY, stats)
	var box: AABB = stats.aabb
	print("%s  tris=%d surfaces=%d height=%.2f floor=%.3f size=%s colour=%s" % [file.get_file(), stats.tris, stats.surfaces,
		box.size.y, box.position.y, box.size.snapped(Vector3.ONE * 0.01), stats.color])
	print("  nodes: ", " ".join(PackedStringArray(stats.names)))
	if absf(box.position.y) > 0.03:
		_fail(file, "origin is not at floor level (%.3f)" % box.position.y)
	if stats.tris > MAX_TRIS:
		_fail(file, "too many triangles: %d" % stats.tris)
	_check_facing(file, stats.centres)
	scene.free()


func _walk(file: String, scene: Node, node: Node, parent: Transform3D, stats: Dictionary) -> void:
	var here := parent
	if node is Node3D:
		here = parent * (node as Node3D).transform
	if node != scene:
		stats.names.append(str(node.name))
		var known := false
		for prefix in PREFIXES:
			known = known or str(node.name).begins_with(prefix)
		if not known:
			_fail(file, "node '%s' has no contract prefix" % node.name)
		var spins := str(node.name).begins_with("fan") or str(node.name).begins_with("reel") or str(node.name) == "prop_needle"
		if not spins and not (node as Node3D).transform.basis.is_equal_approx(Basis.IDENTITY):
			_fail(file, "'%s' has a rest rotation or scale" % node.name)
	if node is MeshInstance3D:
		_measure(file, node as MeshInstance3D, here, stats)
	for child in node.get_children():
		_walk(file, scene, child, here, stats)


func _measure(file: String, node: MeshInstance3D, xf: Transform3D, stats: Dictionary) -> void:
	for i in node.mesh.get_surface_count():
		var arrays := node.mesh.surface_get_arrays(i)
		var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		stats.tris += index.size() / 3
		stats.surfaces += 1
		stats.color = stats.color and arrays[Mesh.ARRAY_COLOR] != null
		var mat := node.mesh.surface_get_material(i)
		if mat == null or mat.resource_name not in MATERIALS:
			_fail(file, "'%s' surface %d has material '%s'" % [node.name, i, mat.resource_name if mat else "none"])
		if str(node.name).begins_with("screen"):
			_check_screen_uv(file, node, arrays)
	var box := xf * node.mesh.get_aabb()
	stats.centres[str(node.name)] = box.get_center()
	stats.aabb = box if stats.first else (stats.aabb as AABB).merge(box)
	stats.first = false


func _check_screen_uv(file: String, node: MeshInstance3D, arrays: Array) -> void:
	var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var low := Vector2.INF
	var high := -Vector2.INF
	var top := 0
	var bottom := 0
	for i in uvs.size():
		low = low.min(uvs[i])
		high = high.max(uvs[i])
		top = i if verts[i].y > verts[top].y else top
		bottom = i if verts[i].y < verts[bottom].y else bottom
	if not (low.is_equal_approx(Vector2.ZERO) and high.is_equal_approx(Vector2.ONE)):
		_fail(file, "'%s' UVs run %s to %s, expected 0-1" % [node.name, low, high])
	if uvs[top].y > uvs[bottom].y:
		_fail(file, "'%s' is upside down: V must grow downwards" % node.name)


func _check_facing(file: String, centres: Dictionary) -> void:
	# At least one face part (screen, eye or jaw) must sit in front of the body centre along +Z.
	var seen := 0
	for part: String in centres:
		if not (part.begins_with("screen") or part.begins_with("eye") or part.begins_with("jaw")):
			continue
		seen += 1
		if not centres.has("body") or (centres[part] as Vector3).z > (centres["body"] as Vector3).z:
			return
	if seen > 0:
		_fail(file, "every face part is behind the body, model may face -Z")
