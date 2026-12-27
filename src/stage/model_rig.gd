class_name ModelRig
extends Node3D
## Loads a device model and brings it to life by the names of its parts (CONTRACT section 12).
## There are no baked animations: idling, attacking, flinching and breaking are all procedural. RigStyle knows who moves how.

## Parts that move by themselves, by the first word of their name.
const MOVING := ["body", "head", "jaw", "eye", "arm", "leg", "fan", "reel", "tail", "antenna", "lamp", "float", "orbit", "cable", "prop"]
## Parts with a job of their own go by their first two words. Any other `prop_` part turns like a fan, only slower.
const JOBS := ["prop_needle", "prop_barrier", "prop_second", "prop_minute", "prop_key"]
const NEEDLE_SWEEP := deg_to_rad(260.0)  ## From the empty end of a gauge to the full end.
const NEEDLE_BUILT_AT := 0.97            ## Where the needle stands in the model file.
## Seconds of [run-up, strike] for the player, for an enemy, and for the further hits of the same move.
const PLAYER_BLOW := [0.15, 0.07]
const ENEMY_BLOW := [0.25, 0.08]
const NEXT_BLOW := [0.08, 0.06]
## Whoever is hit stays bent for this long before springing back: [scratch, heaviest blow].
const HIT_STOP := [0.03, 0.11]
const FACE_BLINK := Vector2(2.2, 6.0)

var height := 1.8
var width := 1.4
var is_dead := false
var facing := 1.0  ## 1 faces right, -1 faces left.
var style := RigStyle.of("")
var boost := 1.0  ## Extra speed for everything that turns, during a run-up.
var _root: Node3D  ## Everything visible hangs here; actions move it.
var _sway: Node3D  ## Between the two: idling moves this and the parts.
var _parts: Array[Dictionary] = []
var _meshes: Array[GeometryInstance3D] = []
var _screens: Array[MeshInstance3D] = []
var _time := randf() * 20.0
var _pace := randf_range(0.85, 1.15)
var _swing := 0.0  ## Arms and jaw during actions, -1 to 1.
var _spin := 1.0
var _gauge := NEEDLE_BUILT_AT
var _blink_in := 2.0
var _mood_hold := 0.0
var _rest_mood := 0.0
var _action: Tween


static func create(kind: String, id: String, face_right: bool) -> ModelRig:
	var rig := ModelRig.new()
	rig.facing = 1.0 if face_right else -1.0
	rig.style = RigStyle.of(id)
	rig._load("res://assets/models/%s/%s.glb" % [kind, id])
	return rig


func _load(path: String) -> void:
	_root = Node3D.new()
	add_child(_root)
	_sway = Node3D.new()
	_root.add_child(_sway)
	var model: Node3D
	if ResourceLoader.exists(path):
		model = (load(path) as PackedScene).instantiate()
		StageMaterials.dress(model)
	else:
		model = _stand_in()
	model.rotation.y = deg_to_rad(62.0) * facing
	_sway.add_child(model)
	_collect(model)
	_measure(model)


## Used only while a model is missing: a plain monitor on a foot.
func _stand_in() -> Node3D:
	var out := Node3D.new()
	for spec: Array in [["body", Vector3(1.1, 0.95, 0.9), Vector3(0, 1.0, 0), "putty"], ["foot", Vector3(0.7, 0.5, 0.6), Vector3(0, 0.25, 0), "graphite"],
			["screen_face", Vector3(0.86, 0.66, 0.05), Vector3(0, 1.02, 0.45), "screen_amber"]]:
		var node := MeshInstance3D.new()
		node.name = spec[0]
		var box := BoxMesh.new()
		box.size = spec[1]
		if spec[0] == "screen_face":
			var quad := QuadMesh.new()
			quad.size = Vector2(0.86, 0.66)
			node.mesh = quad
		else:
			node.mesh = box
		node.position = spec[2]
		node.material_override = StageMaterials.named(spec[3], false)
		out.add_child(node)
	return out


func _collect(model: Node3D) -> void:
	var nodes: Array[Node] = [model]
	nodes.append_array(model.find_children("*", "Node3D", true, false))
	for node: Node3D in nodes:
		var key := str(node.name).to_lower().split("_")[0]
		if node != model and key in MOVING:  # The model itself is named after its file, "fan_wraith" for example.
			var job := "_".join(str(node.name).to_lower().split("_").slice(0, 2))
			_parts.append({"node": node, "kind": job if job in JOBS else key, "rest": node.transform, "phase": randf() * TAU, "side": -1.0 if str(node.name).ends_with("_R") else 1.0})
		if node is GeometryInstance3D:
			_meshes.append(node)
			if str(node.name).begins_with("screen") and node is MeshInstance3D:
				_screens.append(node)
	var has_face := _screens.any(func(s: MeshInstance3D) -> bool: return "face" in s.name)
	for screen in _screens:
		var is_face := "face" in screen.name or (not has_face and screen == _screens[0])
		screen.set_instance_shader_parameter("kind", 0.0 if is_face else 1.0)
		screen.set_instance_shader_parameter("seed", randf() * 10.0)


func _measure(model: Node3D) -> void:
	var box := AABB()
	for mesh in _meshes:
		var local := _relative(mesh, model) * mesh.get_aabb()
		box = local if box.size == Vector3.ZERO else box.merge(local)
	height = maxf(0.6, box.end.y)
	width = maxf(0.6, maxf(box.size.x, box.size.z) * 0.9)


func _relative(node: Node3D, top: Node3D) -> Transform3D:
	var out := Transform3D.IDENTITY
	var at: Node = node
	while at != null and at != top:
		out = (at as Node3D).transform * out
		at = at.get_parent()
	return out


## World position of a point on the model: 0 at the feet, 1 at the top.
func point(up := 0.55) -> Vector3:
	return global_position + Vector3(0, height * up, 0)


# --- Idle -------------------------------------------------------------------------------------------

func _process(delta: float) -> void:
	var calm := 0.35 if Settings.val("reduce_motion") else 1.0
	_time += delta * _pace
	RigStyle.idle(style, _sway, _time, calm, _gauge)
	for part in _parts:
		_animate(part, calm, delta * boost)
	_blink_in -= delta
	if _blink_in < 0.0:
		_blink_in = randf_range(FACE_BLINK.x, FACE_BLINK.y)
		_set_faces("blink", 1.0)
		var tween := create_tween()
		tween.tween_interval(0.09)
		tween.tween_callback(_set_faces.bind("blink", 0.0))
	if _mood_hold > 0.0:
		_mood_hold -= delta
		if _mood_hold <= 0.0:
			_set_faces("mood", _rest_mood)


func _animate(part: Dictionary, calm: float, delta: float) -> void:
	var node: Node3D = part.node
	var rest: Transform3D = part.rest
	var wave := sin(_time * 1.7 + part.phase) * calm
	var slow := sin(_time * 1.7) * calm
	match str(part.kind):
		"body":
			node.transform = rest.translated_local(Vector3(0, slow * 0.012 * height, 0)).rotated_local(Vector3.BACK, slow * 0.008)
		"head": node.transform = rest.rotated_local(Vector3.RIGHT, sin(_time * 1.7 - 0.7) * 0.035 * calm).rotated_local(Vector3.UP, sin(_time * 0.6) * 0.09 * calm)
		"jaw": node.transform = rest.rotated_local(Vector3.RIGHT, maxf(0.0, _swing) * 0.6 + (wave + 1.0) * 0.02)
		"eye": node.transform = rest.rotated_local(Vector3.UP, sin(_time * 0.7) * 0.18 * calm)
		"arm": node.transform = rest.rotated_local(Vector3.RIGHT, sin(_time * 1.7 + part.side) * 0.06 * calm - _swing * 1.1)
		"tail", "cable": node.transform = rest.rotated_local(Vector3.UP, wave * 0.14).rotated_local(Vector3.RIGHT, slow * 0.04)
		"antenna": node.transform = rest.rotated_local(Vector3.BACK, wave * 0.05 + _swing * 0.25)
		"lamp": node.transform = rest.rotated_local(Vector3.RIGHT, wave * 0.05)
		"float": node.transform = rest.translated(Vector3(0, wave * 0.05, 0)).rotated_local(Vector3.UP, wave * 0.08)
		"orbit": node.rotate_object_local(Vector3.UP, delta * 0.8 * _spin)
		"fan": node.rotate_object_local(Vector3.BACK, delta * 9.0 * _spin)
		"reel": node.rotate_object_local(Vector3.BACK, delta * 1.6 * _spin)
		"prop": node.rotate_object_local(Vector3.BACK, delta * 2.4 * _spin)
		"prop_needle": node.transform = rest.rotated_local(Vector3.BACK, (NEEDLE_BUILT_AT - _gauge) * NEEDLE_SWEEP + wave * 0.03)
		"prop_barrier": node.transform = rest.rotated_local(Vector3.BACK, -maxf(0.0, _swing) * 1.15 - (wave + 1.0) * 0.012)
		"prop_second": node.transform = rest.rotated_local(Vector3.BACK, -floorf(_time) * TAU / 60.0)
		"prop_minute": node.transform = rest.rotated_local(Vector3.BACK, -_time * TAU / 60.0)
		"prop_key": node.rotate_object_local(Vector3.BACK, -delta * 0.9 * _spin)


func _set_faces(key: String, value: Variant) -> void:
	for screen in _screens:
		screen.set_instance_shader_parameter(key, value)


## 0 calm, 1 angry, 2 hurt, 3 pleased, 4 dead signal.
func mood(value: float, hold := 0.6) -> void:
	_set_faces("mood", value)
	_mood_hold = hold


func set_rest_mood(value: float) -> void:
	_rest_mood = value
	if _mood_hold <= 0.0:
		_set_faces("mood", value)


## How fast fans and reels turn. Heat and Overclock drive this for the player.
func set_spin(value: float) -> void:
	_spin = value


## What a gauge on the model shows, from 0 to 1. REDLINE wears one for Heat.
func set_heat(ratio: float) -> void:
	_gauge = clampf(ratio, 0.0, 1.05)


func set_chill(value: float) -> void:
	for mesh in _meshes:
		mesh.set_instance_shader_parameter("chill", value)


# --- Actions ----------------------------------------------------------------------------------------

## What actions move. The model itself stays free for idling.
func mover() -> Node3D:
	return _root


## 0 is all there, 1 has dissolved.
func set_gone(value: float) -> void:
	_instance("gone", value)


func _restart() -> Tween:
	if _action != null:
		_action.kill()
	_root.rotation = Vector3.ZERO
	_root.scale = Vector3.ONE
	boost = 1.0
	if style.has("vanish") or style.has("fades_in"):
		set_gone(0.0)
	_action = create_tween()
	return _action


## Goes for the other side and returns the seconds until the blow lands. `again` is for the further hits of the same move.
func attack(reach := 0.9, again := false) -> float:
	var beat: Array = NEXT_BLOW if again else (PLAYER_BLOW if facing > 0.0 else ENEMY_BLOW)
	var wind := Settings.time(beat[0])
	var strike := Settings.time(beat[1])
	mood(1.0, 0.7)
	RigStyle.attack(self, _restart(), reach, wind, strike)
	return wind + strike


## Buffs, blocks and other things done in place.
func cast() -> float:
	var up := Settings.time(0.12)
	RigStyle.cast(self, _restart(), up)
	return up


## `force` 0-1 scales with how much of its Integrity the hit took.
func hit(force := 0.4) -> void:
	if is_dead:
		return
	flash(Color(1.0, 0.86, 0.7, 0.42), 0.14)
	mood(2.0, 0.45)
	var weight := clampf(force, 0.0, 1.0)
	var push := lerpf(0.14, 0.75, weight)
	var tween := _restart()
	tween.tween_property(_root, "position", Vector3(-push * facing, 0, 0), Settings.time(0.04))
	tween.parallel().tween_property(_root, "rotation:z", push * 0.45 * facing, Settings.time(0.04))
	tween.tween_interval(Settings.time(lerpf(HIT_STOP[0], HIT_STOP[1], weight)))
	tween.tween_property(_root, "position", Vector3.ZERO, Settings.time(0.32)).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
	tween.parallel().tween_property(_root, "rotation:z", 0.0, Settings.time(0.32)).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)


func flash(color: Color, seconds := 0.15) -> void:
	if Settings.val("reduce_flashing"):
		color.a *= 0.35
	var tween := create_tween()
	tween.tween_method(func(a: float) -> void: _instance("flash", Color(color, a)), color.a, 0.0, Settings.time(seconds))


func _instance(key: String, value: Variant) -> void:
	for mesh in _meshes:
		mesh.set_instance_shader_parameter(key, value)


## Dropped in from above, the way equipment gets delivered. What has no feet simply turns out to be there.
func arrive(delay := 0.0) -> void:
	if style.has("fades_in"):
		var fade := _restart()
		_root.position = Vector3.ZERO
		set_gone(1.0)
		fade.tween_interval(maxf(0.001, Settings.time(delay)))
		fade.tween_method(set_gone, 1.0, 0.0, Settings.time(0.45))
		return
	_root.position = Vector3(0, 5.5, 0)
	var tween := _restart()
	tween.tween_interval(maxf(0.001, Settings.time(delay)))
	tween.tween_property(_root, "position", Vector3.ZERO, Settings.time(0.34)).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tween.tween_property(_root, "scale", Vector3(1.06, 0.90, 1.06), Settings.time(0.05))
	tween.tween_property(_root, "scale", Vector3.ONE, Settings.time(0.16)).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## Tips over and comes apart. Returns how long it takes.
func die() -> float:
	is_dead = true
	_set_faces("mood", 4.0)
	_mood_hold = 0.0
	_spin = 0.15
	var tween := _restart()
	tween.tween_property(_root, "rotation:z", 0.34 * facing, Settings.time(0.22)).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tween.parallel().tween_property(_root, "position", Vector3(-0.35 * facing, -0.05, 0), Settings.time(0.22))
	tween.tween_method(set_gone, 0.0, 1.0, Settings.time(0.5))
	tween.tween_callback(hide)
	return Settings.time(0.4)


func free_when_still() -> void:
	if _action != null and _action.is_running():
		_action.finished.connect(queue_free)
	else:
		queue_free()


## Leaves the fight on its own feet.
func flee() -> float:
	var tween := _restart()
	tween.tween_property(_root, "position", Vector3(-9.0 * facing, 0, 0), Settings.time(0.55)).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
	tween.tween_callback(hide)
	return Settings.time(0.5)
