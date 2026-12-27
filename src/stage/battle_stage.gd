class_name BattleStage
extends Node3D
## The 3D side of a fight: region, camera and one rig per unit. The UI asks it where things are on screen.

const PLAYER_X := -2.9
const ENEMY_LEFT := 0.7
const ENEMY_RIGHT := 5.6
const CAMERA_HEIGHT := 1.6  ## Low, so fighters stand against the skyline and not against the floor.
const CAMERA_DISTANCE := 10.6
const CAMERA_FOV := 32.0
const FEET_LINE := 0.185  ## Where feet stand below the middle, as a share of half the picture. The cards start lower.
const FOCUS_DEPTH := 2.6  ## Metres behind the fighters that stay sharp.
const SHAKE_DECAY := 7.0
const PUNCH_DEGREES := 2.2  ## How far the lens closes in on the heaviest blow.
const PUNCH_DECAY := 9.0

var set_dressing: RegionSet
var camera: Camera3D
var rigs := {}  ## Unit uid: ModelRig. The player is 0.
var player_kind := ""
var _home := Vector3.ZERO
var _aim := Vector3.ZERO
var _shake := 0.0
var _punch := 0.0
var _drift := 0.0
var _focus: Tween


static func create(region: String) -> BattleStage:
	var out := BattleStage.new()
	out.set_dressing = RegionSet.create(region)
	out.add_child(out.set_dressing)
	out.set_dressing.set_apart()
	out.camera = Camera3D.new()
	out.camera.fov = CAMERA_FOV
	out.camera.current = true
	var lens := CameraAttributesPractical.new()
	lens.dof_blur_far_enabled = Settings.val("depth_of_field")
	lens.dof_blur_far_transition = 16.0
	lens.dof_blur_near_enabled = lens.dof_blur_far_enabled
	lens.dof_blur_near_distance = RegionFrame.DISTANCE + 2.0
	lens.dof_blur_near_transition = 2.0
	lens.dof_blur_amount = 0.07
	out.camera.attributes = lens
	RenderingServer.camera_attributes_set_dof_blur_quality(RenderingServer.DOF_BLUR_QUALITY_LOW, false)
	RenderingServer.camera_attributes_set_dof_blur_bokeh_shape(RenderingServer.DOF_BOKEH_BOX)
	Settings.changed.connect(out._on_setting)
	out.add_child(out.camera)
	out._frame(2.0, true)
	return out


func _on_setting(key: String) -> void:
	if key == "depth_of_field":
		var lens := camera.attributes as CameraAttributesPractical
		lens.dof_blur_far_enabled = Settings.val(key)
		lens.dof_blur_near_enabled = lens.dof_blur_far_enabled


func _ready() -> void:
	get_viewport().size_changed.connect(_hang_frame)
	_hang_frame()


func _hang_frame() -> void:
	if is_inside_tree():
		var view := get_viewport().get_visible_rect().size
		set_dressing.frame_view(_home, _aim, CAMERA_FOV, view.x / maxf(1.0, view.y))


func add_player(character: String) -> void:
	player_kind = character
	var rig := ModelRig.create("characters", character, true)
	rigs[0] = rig
	add_child(rig)
	rig.position = Vector3(PLAYER_X, 0, 0)


func add_enemy(uid: int, id: String, delay := 0.0) -> void:
	var rig := ModelRig.create("enemies", id, false)
	rigs[uid] = rig
	add_child(rig)
	arrange(true)
	rig.arrive(delay)


## The others can move up already while the machine is still falling apart.
func remove(uid: int) -> void:
	if rigs.has(uid):
		(rigs[uid] as ModelRig).free_when_still()
		rigs.erase(uid)


## Spreads the living enemies across the right side, wider devices getting more room.
func arrange(instant := false) -> void:
	var line: Array[ModelRig] = []
	for uid: int in rigs:
		if uid != 0 and not (rigs[uid] as ModelRig).is_dead:
			line.append(rigs[uid])
	if line.is_empty():
		return
	var total := 0.0
	var tallest := 0.0
	for rig in line:
		total += rig.width
		tallest = maxf(tallest, rig.height)
	var room := ENEMY_RIGHT - ENEMY_LEFT
	var gap := clampf((room - total) / maxf(1.0, line.size()), 0.0, 1.0)
	var squeeze := minf(1.0, room / maxf(0.1, total))
	var x := (ENEMY_LEFT + ENEMY_RIGHT - (total * squeeze + gap * (line.size() - 1))) * 0.5
	for i in line.size():
		var rig := line[i]
		var goal := Vector3(x + rig.width * squeeze * 0.5, 0, -0.5 if i % 2 == 1 else 0.15)
		x += rig.width * squeeze + gap
		if instant and rig.position == Vector3.ZERO:
			rig.position = goal
		else:
			create_tween().tween_property(rig, "position", goal, Settings.time(0.3)).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_frame(maxf(tallest, 1.9), false)


## Pulls back for tall enemies while the feet stay on the same line of the picture, clear of the hand of cards.
func _frame(tallest: float, instant: bool) -> void:
	var extra := maxf(0.0, tallest - 2.2)
	var height := CAMERA_HEIGHT + extra * 0.18
	var distance := CAMERA_DISTANCE + extra * 3.0
	var pitch := atan(height / distance) - atan(FEET_LINE * tan(deg_to_rad(CAMERA_FOV) * 0.5))
	_home = Vector3(1.15, height, distance)
	_aim = Vector3(1.15, height - distance * tan(pitch), 0)
	(camera.attributes as CameraAttributesPractical).dof_blur_far_distance = distance + FOCUS_DEPTH
	_hang_frame()
	if instant:
		camera.position = _home
		camera.look_at_from_position(_home, _aim)


func _process(delta: float) -> void:
	if _focus != null and _focus.is_running():
		return
	_drift += delta
	var sway := Vector3(sin(_drift * 0.21) * 0.10, sin(_drift * 0.31) * 0.05, 0) if not Settings.val("reduce_motion") else Vector3.ZERO
	_shake = maxf(0.0, _shake - SHAKE_DECAY * _shake * delta)
	var jolt := Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * _shake * 0.11
	var at := camera.position.lerp(_home + sway, 1.0 - exp(-4.0 * delta))
	camera.look_at_from_position(at, _aim + sway * 0.4)
	camera.h_offset = jolt.x
	camera.v_offset = jolt.y
	_punch *= exp(-PUNCH_DECAY * delta)
	camera.fov = CAMERA_FOV - PUNCH_DEGREES * _punch


func shake(amount: float) -> void:
	_shake = minf(1.4, _shake + amount * Settings.shake())


## The picture jumps closer for a moment. Follows the setting for screen shake.
func punch(amount: float) -> void:
	_punch = clampf(_punch + amount * Settings.shake(), 0.0, 1.0)


## Boss introduction: starts close and low, then pulls out to the fighting view.
func introduce(uid: int, seconds: float) -> void:
	if not rigs.has(uid) or Settings.val("reduce_motion"):
		return
	var rig: ModelRig = rigs[uid]
	var face := rig.position + Vector3(0, rig.height * 0.72, 0)
	var near := face + Vector3(-2.4, -rig.height * 0.30, 4.6 + rig.height * 0.4)
	_focus = create_tween()
	_focus.tween_method(func(t: float) -> void:
		camera.look_at_from_position(near + Vector3(t * 0.7, t * 0.25, 0), face), 0.0, 1.0, seconds)
	_focus.tween_method(func(t: float) -> void:
		var ease_t := smoothstep(0.0, 1.0, t)
		camera.look_at_from_position((near + Vector3(0.7, 0.25, 0)).lerp(_home, ease_t), face.lerp(_aim, ease_t)), 0.0, 1.0, 0.7)


func skip_introduction() -> void:
	if _focus != null:
		_focus.kill()
		_focus = null


## Pixel position of a point on a unit, in the UI's coordinates.
func screen_point(uid: int, up: float, ui: Control) -> Vector2:
	if not rigs.has(uid):
		return ui.get_viewport_rect().size * 0.5
	var world: Vector3 = (rigs[uid] as ModelRig).point(up)
	if camera.is_position_behind(world):
		return Vector2(-999, -999)
	return camera.unproject_position(world)


## Pixels covered by a unit, used for hovering and targeting.
func screen_rect(uid: int, ui: Control) -> Rect2:
	var rig: ModelRig = rigs.get(uid)
	if rig == null:
		return Rect2()
	var top := screen_point(uid, 1.0, ui)
	var foot := screen_point(uid, 0.0, ui)
	var tall := absf(foot.y - top.y)
	var wide := tall * rig.width / rig.height
	return Rect2(foot.x - wide * 0.5, top.y, wide, tall)


func color_of_player() -> Color:
	return Color(Vfx.STYLES.get(player_kind, Vfx.STYLES.redline)[0])
