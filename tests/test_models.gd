extends TestCase
## Every machine model: it exists, stands on the floor, has a sensible size, and only its parts move by themselves.

const FOLDERS := {"enemies": "res://assets/models/enemies", "characters": "res://assets/models/characters"}
const HEIGHT := Vector2(0.5, 6.5)  ## Metres, smallest and largest machine.
const SUNK := -0.2  ## Lowest point allowed below the floor.
const HOVER := 0.9  ## Highest a machine may float.


func test_every_enemy_and_character_has_a_model() -> void:
	Content.ensure()
	var missing := {"enemies": [], "characters": []}
	for id: String in Content.enemies:
		if not ResourceLoader.exists("%s/%s.glb" % [FOLDERS.enemies, id]) and not id.begins_with("t_") and Content.enemies[id].region != "":
			missing.enemies.append(id)
	for id: String in Content.characters:
		if not ResourceLoader.exists("%s/%s.glb" % [FOLDERS.characters, id]) and id != "test":
			missing.characters.append(id)
	eq(missing.enemies, [], "%d enemies without a model," % missing.enemies.size())
	eq(missing.characters, [], "%d characters without a model," % missing.characters.size())


func test_models_have_a_usable_size_and_stand_on_the_floor() -> void:
	for spec in _models():
		var rig := ModelRig.create(spec[0], spec[1], false)
		var low := INF
		for mesh in rig._meshes:
			low = minf(low, (rig._relative(mesh, rig) * mesh.get_aabb()).position.y)
		ok(rig.height >= HEIGHT.x and rig.height <= HEIGHT.y, "%s is %.1f m tall" % [spec[1], rig.height])
		ok(low >= SUNK and low <= HOVER, "%s starts %.2f m above the floor" % [spec[1], low])
		ok(rig._parts.any(func(part: Dictionary) -> bool: return part.kind == "body"), "%s has a body" % spec[1])
		rig.free()


func test_idling_never_moves_the_model_as_a_whole() -> void:
	for spec in _models():
		var rig := ModelRig.create(spec[0], spec[1], false)
		var model := rig._root.get_child(0) as Node3D
		var before := model.transform
		for part in rig._parts:
			rig._animate(part, 1.0, 0.5)
		ok(model.transform.is_equal_approx(before), "%s stays where it is" % spec[1])
		rig.free()


func _models() -> Array:
	var out := []
	for kind: String in FOLDERS:
		for file in DirAccess.get_files_at(FOLDERS[kind]):
			if file.ends_with(".glb"):
				out.append([kind, file.get_basename()])
	return out


## Every machine has its own way of moving, but a blow always lands when the rules say so.
func test_every_style_hits_on_time_and_goes_back_to_its_place() -> void:
	var tree := Engine.get_main_loop() as SceneTree
	Content.ensure()
	for id: String in Content.characters.keys() + Content.enemies.keys():
		ok(RigStyle.name_of(id) != "", "%s has a style" % id)
	var heroes := Content.characters.keys().map(func(id: String) -> String: return RigStyle.name_of(id))
	for style: String in heroes:
		eq(heroes.count(style), 1, "no two characters move alike: %s" % style)
	var times := {}
	for style: String in RigStyle.STYLES:
		var rig := ModelRig.create("enemies", "popup", false)
		rig.style = RigStyle.STYLES[style]
		tree.current_scene.add_child(rig)
		var blow_at := rig.attack(1.2)
		times[snappedf(blow_at, 0.001)] = true
		rig._action.custom_step(blow_at)
		ok(rig.mover().position.x < -0.3, "%s has reached the other side" % style)
		rig._action.custom_step(2.0)
		ok(rig.mover().transform.is_equal_approx(Transform3D.IDENTITY) and is_zero_approx(rig._swing) and is_equal_approx(rig.boost, 1.0), "%s is back in its place" % style)
		rig.cast()
		rig._action.custom_step(2.0)
		ok(rig.mover().transform.is_equal_approx(Transform3D.IDENTITY), "%s is back after a cast" % style)
		rig.free()
	eq(times.size(), 1, "all blows take the same time")


## A blow or a cast cuts the arrival short. Nobody may stay half dissolved because of that.
func test_a_machine_hit_while_it_fades_in_is_whole_again() -> void:
	var tree := Engine.get_main_loop() as SceneTree
	for id: String in ["fan_wraith", "popup"]:
		var rig := ModelRig.create("enemies", id, false)
		tree.current_scene.add_child(rig)
		rig.arrive()
		rig._action.custom_step(0.1)
		rig.hit(0.5)
		rig._action.custom_step(3.0)
		ok(rig.mover().position.is_zero_approx(), "%s stands in its place" % id)
		for mesh: MeshInstance3D in rig.find_children("*", "MeshInstance3D", true, false):
			var gone: Variant = mesh.get_instance_shader_parameter("gone")
			ok(gone == null or is_zero_approx(gone), "%s is all there" % id)
		rig.free()


## Hands, needles and barriers do their job. Anything else would spin like a fan.
func test_parts_with_a_job_do_that_job() -> void:
	var south := ModelRig.create("enemies", "southbridge", false)
	ok(_turned(south, "prop_barrier") < 0.06, "the barrier is down")
	south._swing = 1.0
	ok(_turned(south, "prop_barrier") > 0.7, "and goes up for a customer")
	south.free()
	var clock := ModelRig.create("enemies", "cron_job", false)
	clock._time = 15.2
	ok(absf(_turned(clock, "prop_second") - TAU * 0.25) < 0.01, "fifteen seconds are a quarter turn")
	clock.free()
	var redline := ModelRig.create("characters", "redline", true)
	redline.set_heat(0.5)
	var half := _turned(redline, "prop_needle")
	redline.set_heat(1.0)
	ok(absf(half - 0.47 * ModelRig.NEEDLE_SWEEP) < 0.1 and _turned(redline, "prop_needle") < 0.2, "the needle shows the Heat")
	redline.free()


## How far a part has turned away from the way it was built, in radians.
func _turned(rig: ModelRig, part_name: String) -> float:
	for part in rig._parts:
		if str(part.node.name).to_lower().begins_with(part_name):
			rig._animate(part, 1.0, 0.0)
			return ((part.rest as Transform3D).basis.get_rotation_quaternion()).angle_to((part.node as Node3D).transform.basis.get_rotation_quaternion())
	ok(false, "%s is missing" % part_name)
	return -1.0
