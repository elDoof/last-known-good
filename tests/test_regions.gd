extends TestCase
## Region sets: every region can be opened, stays inside its budget and agrees with the Blender side.

const MAX_TRIANGLES := 150_000
const MAX_SHADOW_LIGHTS := 2
const ENVKIT := "res://tools/blender/env/envkit.py"


func _regions() -> Array:
	return (JSON.parse_string(FileAccess.get_file_as_string("res://data/regions.json")) as Dictionary).items.map(func(r: Dictionary) -> String: return r.id)


func _triangles(root: Node) -> int:
	var total := 0
	for node: Node in root.find_children("*", "GeometryInstance3D", true, false):
		if node is MultiMeshInstance3D:
			var multi := (node as MultiMeshInstance3D).multimesh
			total += _faces(multi.mesh) * multi.instance_count
		elif node is MeshInstance3D and not "ext_" in str(node.get_path_to(root)):
			total += _faces((node as MeshInstance3D).mesh)
	return total


func _faces(mesh: Mesh) -> int:
	var total := 0
	for i in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(i)
		var index: Variant = arrays[Mesh.ARRAY_INDEX]
		total += (index.size() if index != null else (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()) / 3
	return total


func test_every_region_has_a_look_and_a_set() -> void:
	for id: String in _regions():
		ok(RegionLooks.LOOKS.has(id), id + " has a look")
		ok(ResourceLoader.exists("res://assets/models/env/%s.glb" % id), id + " has a set")


func test_every_region_builds_inside_its_budget() -> void:
	for id: String in _regions():
		var region := RegionSet.create(id)
		var triangles := _triangles(region)
		ok(triangles <= MAX_TRIANGLES, "%s has %d triangles" % [id, triangles])
		var shadows := region.find_children("*", "Light3D", true, false).filter(func(l: Light3D) -> bool: return l.shadow_enabled).size()
		ok(shadows <= MAX_SHADOW_LIGHTS, "%s has %d shadow lights" % [id, shadows])
		region.free()


func test_unknown_region_falls_back_to_a_neutral_stage() -> void:
	var stage := BattleStage.create("no_such_region")
	ok(stage.camera != null, "camera")
	ok(stage.set_dressing.environment != null, "environment")
	ok(stage.set_dressing.key_light != null, "key light")
	stage.free()


func test_a_look_may_leave_values_out() -> void:
	for id: String in _regions():
		var look := RegionLooks.of(id)
		for key: String in RegionLooks.NEUTRAL:
			ok(look.has(key), "%s has %s" % [id, key])


func test_palette_matches_blender() -> void:
	if not FileAccess.file_exists(ENVKIT):
		return  # Exported builds do not carry the tools.
	var source := FileAccess.get_file_as_string(ENVKIT)
	var body := source.get_slice("PALETTE = (", 1).get_slice(").split()", 0)
	var names := " ".join(Array(body.split("\"")).filter(func(part: String) -> bool: return part.strip_edges() != "")).split(" ", false)
	eq(Array(names), Array(RegionLooks.PALETTE), "palette order")
	ok(names.size() <= 64, "palette fits the shader")


## Every shape of window the game runs in: Steam Deck, ordinary and ultrawide.
func test_the_foreground_never_covers_a_machine() -> void:
	var home := Vector3(1.15, BattleStage.CAMERA_HEIGHT, BattleStage.CAMERA_DISTANCE)
	for id: String in _regions():
		var region := RegionSet.create(id)
		for aspect: float in [1.6, 16.0 / 9.0, 21.0 / 9.0]:
			region.frame_view(home, Vector3(1.15, 1.0, 0), BattleStage.CAMERA_FOV, aspect)
			eq(_covering(region, home, aspect), 0, "%s at %.2f: foreground points in front of the units" % [id, aspect])
		region.free()


## Points of the tall foreground pieces that the camera sees in front of the line of units.
func _covering(region: RegionSet, home: Vector3, aspect: float) -> int:
	var half := home.z * tan(deg_to_rad(BattleStage.CAMERA_FOV) * 0.5) * aspect
	var left := maxf(RegionFrame.UNITS_LEFT, home.x - half) + 0.05
	var right := minf(RegionFrame.UNITS_RIGHT, home.x + half) - 0.05
	var hits := 0
	for piece: MeshInstance3D in region.find_children("near_*", "MeshInstance3D", true, false):
		if str(piece.name).begins_with("near_T"):
			continue
		for v: Vector3 in piece.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
			var at := piece.position + v
			var across := home.x + at.x * home.z / -at.z
			if at.y * RegionFrame.DISTANCE / -at.z > RegionFrame.LOW_LINE + 0.02 and across > left and across < right:
				hits += 1
	return hits


## "Reduce motion" in the settings: fans, reels, cables and floating pieces stand still. Without it they move.
func test_reduced_motion_holds_the_set_still() -> void:
	var before: Variant = Settings.val("reduce_motion")
	for id: String in _regions():
		var region := RegionSet.create(id)
		var parts: Array = (region._spinners + region._swingers + region._floaters).map(func(item: Dictionary) -> Node3D: return item.node)
		if id == "secret":  # Nothing turns in there any more: only the cursor blinks.
			region.free()
			continue
		ok(not parts.is_empty(), "%s has moving parts" % id)
		for calm: bool in [true, false]:
			Settings._values.reduce_motion = calm
			var rest := parts.map(func(node: Node3D) -> Transform3D: return node.transform)
			region._process(0.4)
			var moved := range(parts.size()).filter(func(i: int) -> bool: return not (parts[i] as Node3D).transform.is_equal_approx(rest[i]))
			eq(moved.is_empty(), calm, "%s stands still with reduced motion %s" % [id, calm])
		region.free()
	Settings._values.reduce_motion = before


## The lamps of a set live in its shaders. As lights of the engine they cost about 0.25 ms of graphics time each.
func test_set_lamps_are_not_engine_lights() -> void:
	for id: String in _regions():
		var region := RegionSet.create(id)
		eq(region.find_children("*", "OmniLight3D", true, false).size(), 0, "%s: lamps as engine lights" % id)
		var hung := region.markers("light").size()
		ok(hung <= RegionLamps.LIMIT, "%s has %d lamps, the shader knows %d" % [id, hung, RegionLamps.LIMIT])
		for material: ShaderMaterial in region._materials:
			eq(material.get_shader_parameter("lamp_count"), hung, "%s: every lamp reaches every surface" % id)
		region.free()
