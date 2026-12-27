class_name MachineStudio
extends Diorama
## A product photographer's corner: seamless paper on a roll, a turntable and two lamps. The machine of the day
## stands on it. Big on the select screen, small in the contact strip, after hours on the report.

const FRONT := -34.0        ## Degrees that turn a rig from its fighting pose to three quarters towards the camera.
const TURN_SPEED := 0.26    ## Radians per second once the table has started.
const HOLD := 3.2           ## Seconds a machine faces the camera before the table starts.
const TABLE_TOP := 0.18
const WALL := -2.6
const PAPER_SIZE := Vector2(5.6, 4.55)
const LETTER_PX := 256
const EYE := Vector3(0, 1.80, 7.15)
const AIM := Vector3(0, 1.22, 0)
const FOV := 28.0
const WALL_LIGHT := 4.5

const DAY := {"sky": "#15120F", "ambient": ["#D8C8AC", 0.42], "key": ["#FFE6C6", 1.75, Vector3(-42, 36, 0)],
	"rim": ["#A8CBDA", 1.8, Vector3(-22, 205, 0)], "fog": ["#1A1613", 0.0], "env": "motherboard", "exposure": 1.05}
## After hours: one cold tube overhead.
const NIGHT := {"sky": "#0D0C0B", "ambient": ["#8FA0A4", 0.20], "key": ["#BFD2D6", 0.75, Vector3(-74, 12, 0)],
	"rim": ["#E8632B", 0.55, Vector3(-14, 200, 0)], "fog": ["#141414", 0.0], "env": "mainframe", "exposure": 1.0, "wall": ["#A9BCC0", 0.30], "ceiling": 0.15}

var table: Node3D
var rig: ModelRig
var is_shadow := false
var turns := true            ## Whether the table starts to turn by itself.
var _paper: StandardMaterial3D
var _wall_light: SpotLight3D
var _letters: Node3D
var _look := {}
var _hold := HOLD
var _speed := 0.0
var _strobe: Tween


static func open(look := DAY) -> MachineStudio:
	var out := MachineStudio.new()
	out.parallax = false
	out._look = look
	out.light(look)
	out.environment.glow_bloom = 0.0  # Print does not glow.
	out.environment.glow_intensity = 0.3
	out._build_paper()
	out._build_clutter()
	out._build_table()
	out._wall_light = out.beam(Vector3(0, 0.35, -0.9), Vector3(0, 2.1, WALL), str(out._wall()[0]), WALL_LIGHT * float(out._wall()[1]), 62.0, 7.0)
	out._wall_light.shadow_enabled = false
	out._letters = out.group(Vector3(0, 0, WALL + 0.02))
	out.look_from(EYE, AIM, FOV)
	return out


## The backdrop colour of a character: its own colour as thick studio paper, deep enough to stand out from it.
static func backdrop(id: String) -> Color:
	return Color(Content.character(id).get("color", "#A69B82")).lerp(UI.PUTTY_DARK, 0.18).darkened(0.34)


# --- The room ---------------------------------------------------------------------------------------

func _build_paper() -> void:
	_paper = StandardMaterial3D.new()
	_paper.albedo_texture = load("res://assets/textures/paper_albedo.webp")
	_paper.normal_enabled = true
	_paper.normal_texture = load("res://assets/textures/paper_normal.webp")
	_paper.normal_scale = 0.35
	_paper.roughness = 0.94
	_paper.uv1_scale = Vector3(3, 5, 1)
	_paper.cull_mode = BaseMaterial3D.CULL_DISABLED
	_put(_sweep(PAPER_SIZE), Vector3.ZERO, _paper, Vector3.ZERO, null)
	# What the catalogue would have cropped: the roll, its stands, the floor.
	var boards := StandardMaterial3D.new()
	boards.albedo_color = Color("#2E2A25")
	boards.roughness = 1.0
	boards.metallic_specular = 0.0
	plane(Vector2(60, 40), Vector3(0, -0.02, 0), boards, Vector3(-90, 0, 0))
	cyl(0.11, PAPER_SIZE.x + 0.3, Vector3(0, PAPER_SIZE.y + 0.04, WALL - 0.10), "card_stock", Vector3(0, 0, 90))
	for side: float in [-1.0, 1.0]:
		var x := side * (PAPER_SIZE.x * 0.5 + 0.28)
		cyl(0.03, 5.2, Vector3(x, 2.6, WALL - 0.1), "dark_steel")
		cyl(0.36, 0.05, Vector3(x, 0.02, WALL - 0.1), "rubber")
		box(Vector3(0.14, 0.20, 0.14), Vector3(x, PAPER_SIZE.y + 0.03, WALL - 0.1), "graphite")
		box(Vector3(0.34, 0.012, 0.09), Vector3(side * (PAPER_SIZE.x * 0.5 - 0.1), 0.012, 1.5), "ribbon", Vector3(0, side * 20, 0), null, 0.004)


## Things left standing just outside the picture. Only a very wide window shows them.
func _build_clutter() -> void:
	var edge := PAPER_SIZE.x * 0.5
	prop("cardboard_box", Vector3(-edge - 0.95, 0, -0.9), 2.6, 24)
	prop("plastic_crate", Vector3(edge + 1.0, 0, -1.2), 2.6, -18)
	prop("boombox", Vector3(edge + 1.0, 0.78, -1.2), 1.5, -152)
	for side: float in [-1.0, 1.0]:
		var foot := Vector3(side * (edge + 0.75), 0, 0.9)
		cyl(0.30, 0.04, foot + Vector3(0, 0.02, 0), "rubber")
		for part: MeshInstance3D in [cyl(0.03, 2.5, foot + Vector3(0, 1.25, 0), "dark_steel"),
				box(Vector3(0.10, 0.62, 0.62), foot + Vector3(0, 2.6, 0), "graphite", Vector3(0, side * 30, side * -14))]:
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	lamp(Vector3(0, 3.6, 1.0), "#FFD9A6", 1.2 * float(_look.get("ceiling", 1.0)), 9.0)


## Paper that hangs from the roll and curves forward onto the floor.
static func _sweep(size: Vector2) -> ArrayMesh:
	const BEND := 1.3
	const STEPS := 14
	var profile: Array[Vector2] = [Vector2(4.2, 0.0), Vector2(WALL + BEND, 0.0)]
	for i in range(1, STEPS):
		var angle := PI * 0.5 * i / STEPS
		profile.append(Vector2(WALL + BEND - sin(angle) * BEND, BEND - cos(angle) * BEND))
	profile.append(Vector2(WALL, BEND))
	profile.append(Vector2(WALL, size.y))
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var along := 0.0
	for i in profile.size():
		if i > 0:
			along += profile[i].distance_to(profile[i - 1])
		var run := (profile[mini(i + 1, profile.size() - 1)] - profile[maxi(i - 1, 0)]).normalized()
		for side: float in [-0.5, 0.5]:
			tool.set_normal(Vector3(0, -run.x, run.y))
			tool.set_uv(Vector2(side + 0.5, along / 9.0))
			tool.add_vertex(Vector3(side * size.x, profile[i].y, profile[i].x))
	for i in profile.size() - 1:
		for index: int in [0, 2, 1, 1, 2, 3]:
			tool.add_index(i * 2 + index)
	tool.generate_tangents()
	return tool.commit()


func _build_table() -> void:
	cyl(1.16, 0.10, Vector3(0, 0.05, 0), "graphite")
	ring(1.17, 0.05, Vector3(0, 0.10, 0), "brass")
	box(Vector3(0.10, 0.05, 0.16), Vector3(0, 0.10, 1.20), "orange", Vector3.ZERO, null, 0.02)
	table = group(Vector3(0, TABLE_TOP, 0))
	cyl(1.08, 0.06, Vector3(0, -0.03, 0), "putty", Vector3.ZERO, table)
	for i in 72:
		var is_long := i % 6 == 0
		var arm := group(Vector3.ZERO, Vector3(0, i * 5.0, 0), table)
		box(Vector3(0.018 if is_long else 0.010, 0.006, 0.14 if is_long else 0.07), Vector3(0, 0.002, 0.98 if is_long else 1.015), "graphite", Vector3.ZERO, arm, 0.002)


# --- The machine ------------------------------------------------------------------------------------

## Puts a machine on the table. As a shadow it is only an outline against the paper.
func show_machine(id: String, as_shadow := false, drop := true) -> void:
	if rig != null:
		table.remove_child(rig)
		rig.queue_free()
	is_shadow = as_shadow
	table.rotation.y = 0.0
	_hold = HOLD
	_speed = 0.0
	rig = ModelRig.create("characters", id, true)
	rig.rotation_degrees.y = FRONT
	table.add_child(rig)
	_paper.albedo_color = backdrop(id) if not as_shadow else backdrop(id).lerp(UI.PUTTY_DARK, 0.45)
	_dim(as_shadow)
	if as_shadow:
		_black_out(rig)
	if drop and not Settings.val("reduce_motion"):
		rig.arrive()
		flash()


## Colour and strength of the lamp on the backdrop.
func _wall() -> Array:
	return _look.get("wall", ["#FFE9C9", 1.0])


func _dim(on: bool) -> void:
	key_light.light_energy = 0.0 if on else float(_look.key[1])
	environment.ambient_light_energy = 0.06 if on else float(_look.ambient[1])
	_wall_light.light_energy = WALL_LIGHT * float(_wall()[1]) * (1.9 if on else 1.0)


static func _black_out(node: Node3D) -> void:
	var black := StandardMaterial3D.new()
	black.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	black.albedo_color = Color("#15120F")
	for mesh: Node in node.find_children("*", "GeometryInstance3D", true, false):
		(mesh as GeometryInstance3D).material_override = black


## The studio strobe.
func flash() -> void:
	if is_shadow or Settings.val("reduce_flashing"):
		return
	if _strobe != null:
		_strobe.kill()
	var usual := float(_look.key[1])
	_strobe = create_tween()
	_strobe.tween_interval(Settings.time(0.32))
	_strobe.tween_property(key_light, "light_energy", usual * 2.6, 0.03)
	_strobe.tween_property(key_light, "light_energy", usual, 0.24).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)


## Turns the table by hand.
func turn(radians: float) -> void:
	table.rotation.y += radians
	_hold = HOLD
	_speed = 0.0


func _process(delta: float) -> void:
	super(delta)
	if not turns or rig == null or Settings.val("reduce_motion"):
		return
	_hold -= delta
	if _hold <= 0.0:
		_speed = lerpf(_speed, TURN_SPEED, 1.0 - exp(-1.2 * delta))
		table.rotation.y += _speed * delta


## Moves the camera that is there, with the picture shifted sideways by `shift` metres.
func look_again(eye: Vector3, aim: Vector3, shift: float) -> void:
	_eye = eye
	_aim = aim
	camera.h_offset = shift
	camera.look_at_from_position(eye, aim)


# --- The name on the wall ---------------------------------------------------------------------------

## Prints the name across the paper, plates slightly out of register, no wider than `room` metres.
func print_name(text: String, room: float, top: float, tint: Color) -> void:
	UI.clear(_letters)
	var font := UI.font("display")
	var wide := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, LETTER_PX).x
	var em := minf(1.02, room / wide * LETTER_PX)
	for plate: Array in [[tint.darkened(0.62), Vector3(0.045, -0.05, 0.0) * em, 0], [UI.PAPER.darkened(0.10), Vector3(0, 0, 0.012), 1]]:
		var label := words(text, plate[1] + Vector3(0, top - em * 0.5, 0), em, plate[0], "display", Vector3.ZERO, _letters)
		label.font_size = LETTER_PX
		label.pixel_size = em / LETTER_PX
		label.render_priority = plate[2]
		label.alpha_cut = Label3D.ALPHA_CUT_DISABLED
		label.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC


## Metres of paper wall that fit across a picture of this shape.
static func wall_width(shape: Vector2) -> float:
	return 2.0 * (EYE.z - WALL) * tan(deg_to_rad(FOV) * 0.5) * shape.x / maxf(1.0, shape.y)


# --- Contact strip ----------------------------------------------------------------------------------

## A small still of one machine in front of its own paper, close enough to see a face.
static func portrait(id: String, as_shadow: bool) -> DioramaView:
	var place := Diorama.new()
	place.parallax = false
	place.light({"sky": "#15120F", "ambient": ["#E2D4BA", 0.55], "key": ["#FFE4C0", 1.9, Vector3(-36, 30, 0)],
		"rim": ["#BFD8E0", 1.4, Vector3(-20, 205, 0)], "fog": ["#1A1613", 0.0], "env": "motherboard"})
	var still := ModelRig.create("characters", id, true)
	still.rotation_degrees.y = FRONT
	place.add_child(still)
	if as_shadow:
		_black_out(still)
	var paper := StandardMaterial3D.new()
	paper.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paper.albedo_color = Color("#8D846D") if as_shadow else backdrop(id).lightened(0.16)
	var tall := still.height
	place.plane(Vector2(tall, tall) * 6.0, Vector3(0, tall * 0.6, -tall), paper)
	place.look_from(Vector3(0, tall * 0.70, tall * 2.05), Vector3(0, tall * 0.62, 0), 24.0)
	return DioramaView.make(place)
