class_name RegionSet
extends Node3D
## Light, air, floor and set dressing for one region. The set comes from assets/models/env/<region>.glb,
## built by tools/blender/env/<region>.py; node names there decide what each piece does (see envkit.py).
## Fighters live on render layer 1 and the set on layer 2, so fighters can have lights of their own.

const FIGHTERS := 1
const SETTING := 2
const NEAR_VALUE := 0.45
const NEAR_LIFT := 0.30  ## Share of the fog colour that lies over the foreground.
const BACKDROP_RADIUS := 150.0
const KEY_DISTANCE := 32.0  ## Far enough that both sides of the fight get the same light.
const KEY_TARGET := Vector3(1.3, 0.4, -0.6)
const KEY_CONE_MAX := 34.0
## How much more rim and fill the fighters get in a battle, and how far the set steps back behind them.
const APART_RIM := 1.7
const APART_FILL := 1.9
const APART_RECEDE := 1.0
const FAN_SPEED := 1.5
const REEL_SPEED := 0.55

var region := ""
var key_light: Light3D
var _fighter_lights: Array[DirectionalLight3D] = []  ## Rim and fill. They leave the set alone.
var environment: Environment
var _look: Dictionary
var _frame: RegionFrame
var _spinners: Array[Dictionary] = []
var _swingers: Array[Dictionary] = []
var _floaters: Array[Dictionary] = []
var _lamps := RegionLamps.new()
var _cursor: MeshInstance3D
var _materials: Array[ShaderMaterial] = []  ## Every surface the lamps light. (The floor ignores "steady".)
var _optional: Array[Node3D] = []  ## Dropped at low quality.
var _time := 0.0


static func create(id: String) -> RegionSet:
	var out := RegionSet.new()
	out.region = id
	out._build()
	return out


func _build() -> void:
	_frame = RegionFrame.new()
	add_child(_frame)
	_look = RegionLooks.of(region)
	_build_air(_look.air)
	_build_backdrop(_look.back)
	_build_lights()
	var path := "res://assets/models/env/%s.glb" % region
	if ResourceLoader.exists(path):
		_adopt((load(path) as PackedScene).instantiate())
	else:
		_build_bare_floor()
	_lamps.place(_materials)
	_lamps.shine(_materials, 0.0)
	RegionWeather.add_to(self, _look)
	_apply_quality()
	Settings.changed.connect(_on_setting)


## Video settings apply to a scene that is already open.
func _on_setting(key: String) -> void:
	if key in ["shadows", "fog", "quality", "reduce_flashing"]:
		_apply_quality()


func _apply_quality() -> void:
	var quality: String = Settings.val("quality")
	key_light.shadow_enabled = Settings.val("shadows")
	environment.ssao_enabled = quality == "high"
	environment.glow_enabled = quality != "low"
	for node in _optional:
		node.visible = quality != "low" and bool(Settings.val("fog"))
	for material in _materials:
		material.set_shader_parameter("steady", 1.0 if Settings.val("reduce_flashing") else 0.0)
	if is_inside_tree():
		get_viewport().msaa_3d = Viewport.MSAA_DISABLED if quality == "low" else _project_msaa()


func _ready() -> void:
	_apply_quality()


func _exit_tree() -> void:
	get_viewport().msaa_3d = _project_msaa()


static func _project_msaa() -> Viewport.MSAA:
	return int(ProjectSettings.get_setting("rendering/anti_aliasing/quality/msaa_3d", Viewport.MSAA_2X)) as Viewport.MSAA


# --- Air and light ----------------------------------------------------------------------------------

func _build_air(air: Dictionary) -> void:
	environment = Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color(air.fog)
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(air.ambient)
	environment.ambient_light_energy = air.ambient_energy
	_add_reflections(air.reflect)
	environment.tonemap_mode = Environment.TONE_MAPPER_AGX
	environment.tonemap_exposure = air.exposure
	environment.adjustment_enabled = true
	environment.adjustment_contrast = air.get("contrast", 1.12)
	environment.adjustment_saturation = air.get("saturation", 1.08)
	environment.glow_intensity = 0.45
	environment.glow_bloom = 0.0
	environment.glow_hdr_threshold = 1.1
	environment.ssao_radius = 0.9
	environment.ssao_intensity = 1.8
	# The sets carry baked occlusion, so this only has to ground the fighters: half size, few samples.
	RenderingServer.environment_set_ssao_quality(RenderingServer.ENV_SSAO_QUALITY_VERY_LOW, true, 0.5, 2, 20.0, 40.0)
	# Depth fog with a start and an end: the fight is always clear of it.
	environment.fog_enabled = true
	environment.fog_mode = Environment.FOG_MODE_DEPTH
	environment.fog_light_color = Color(air.fog)
	environment.fog_density = air.amount
	environment.fog_depth_begin = air.from
	environment.fog_depth_end = air.to
	environment.fog_depth_curve = air.curve
	environment.fog_sky_affect = 0.0
	var node := WorldEnvironment.new()
	node.environment = environment
	add_child(node)


## Metals need something to reflect: the region's panorama if there is one.
func _add_reflections(energy: float) -> void:
	var path := "res://assets/textures/env_%s.hdr" % _look.get("panorama", region)
	if not ResourceLoader.exists(path):
		return
	var panorama := PanoramaSkyMaterial.new()
	panorama.panorama = load(path)
	panorama.energy_multiplier = energy
	var sky := Sky.new()
	sky.sky_material = panorama
	environment.sky = sky
	environment.reflected_light_source = Environment.REFLECTION_SOURCE_SKY


func _build_backdrop(back: Dictionary) -> void:
	var dome := MeshInstance3D.new()
	var mesh := SphereMesh.new()
	mesh.radius = BACKDROP_RADIUS
	mesh.height = BACKDROP_RADIUS * 2.0
	mesh.radial_segments = 24
	mesh.rings = 12
	dome.mesh = mesh
	var material := ShaderMaterial.new()
	material.shader = load("res://src/shaders/backdrop.gdshader")
	for key: String in back:
		var value: Variant = back[key]
		material.set_shader_parameter("glow_color" if key == "glow" else key, Color(value) if value is String else value)
	material.set_shader_parameter("haze", Color(_look.air.fog))
	material.set_shader_parameter("grunge", load("res://assets/textures/mask_grunge.webp"))
	material.set_shader_parameter("blue_noise", load("res://assets/textures/blue_noise_128.png"))
	dome.material_override = material
	dome.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	dome.position.y = 1.6
	add_child(dome)


func _build_lights() -> void:
	var spot := SpotLight3D.new()
	var angles: Vector2 = _look.key[2]
	var from := Vector3.BACK.rotated(Vector3.RIGHT, -deg_to_rad(angles.y)).rotated(Vector3.UP, deg_to_rad(angles.x))
	spot.light_color = Color(_look.key[0])
	spot.light_energy = _look.key[1]
	spot.look_at_from_position(KEY_TARGET + from * KEY_DISTANCE, KEY_TARGET)
	spot.spot_range = KEY_DISTANCE * 2.0
	spot.spot_attenuation = 0.0
	spot.spot_angle = _look.key[3]
	spot.spot_angle_attenuation = _look.get("key_edge", 1.1)
	spot.light_specular = 0.25
	spot.shadow_blur = 1.4
	spot.shadow_bias = 0.04
	add_child(spot)
	key_light = spot
	_fighter_lights.append(_directional(_look.rim, FIGHTERS, 0.15))  # It grazes flat roofs, which burn out with more.
	_fighter_lights.append(_directional(_look.fill, FIGHTERS, 0.3))
	_directional(_look.world, SETTING, 0.0)  # A low sun would leave a hot patch on the floor.


func _directional(spec: Array, layers: int, specular: float) -> DirectionalLight3D:
	var light := DirectionalLight3D.new()
	light.light_color = Color(spec[0])
	light.light_energy = spec[1]
	light.rotation_degrees = spec[2]
	light.light_cull_mask = layers
	light.light_specular = specular
	light.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	add_child(light)
	return light


## Lifts the fighters off the set: more light along their edges and in their shadows, less colour behind them.
func set_apart() -> void:
	_fighter_lights[0].light_energy = float(_look.rim[1]) * APART_RIM
	_fighter_lights[1].light_energy = float(_look.fill[1]) * APART_FILL
	for material in _materials:
		material.set_shader_parameter("recede", APART_RECEDE)
		material.set_shader_parameter("recede_haze", Color(_look.air.fog))


# --- The set ----------------------------------------------------------------------------------------

func _adopt(scene: Node3D) -> void:
	add_child(scene)
	var surface := _set_material(1.0)
	var shaded := _set_material(NEAR_VALUE)
	var many := {}
	for node: Node in scene.get_children():
		var item := node as Node3D
		if item == null:
			continue
		var kind := str(item.name).get_slice("_", 0)
		var mesh := item as MeshInstance3D
		if mesh == null:
			_place_marker(item)
			continue
		mesh.layers = SETTING
		match kind:
			"many":
				many.get_or_add(mesh.mesh, []).append(mesh)
				continue
			"floor": mesh.material_override = _ground_material()
			"near": _frame.adopt(mesh, shaded)
			"screen": _dress_screen(mesh)
			"shaft": _dress_shaft(mesh)
			_: mesh.material_override = surface
		match kind:
			"far": mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			"fan": _spinners.append({"node": mesh, "speed": FAN_SPEED * (0.7 + 0.6 * fposmod(mesh.position.x * 0.37, 1.0))})
			"reel": _spinners.append({"node": mesh, "speed": REEL_SPEED * (1.0 if fposmod(mesh.position.x, 2.0) < 1.0 else -0.7)})
			"sway", "shaft":
				_swingers.append({"node": mesh, "rest": mesh.transform, "phase": mesh.position.x * 1.7 + mesh.position.z,
					"amount": 0.035 if kind == "sway" else float(_look.get("sweep", 0.0)), "pace": 1.0 if kind == "sway" else 0.22})
			"float": _floaters.append({"node": mesh, "rest": mesh.transform, "phase": mesh.position.x * 2.3 + mesh.position.z})
			"cursor": _cursor = mesh
	_merge(scene, many, surface)


## Instances that share a mesh become one draw call.
func _merge(parent: Node3D, many: Dictionary, material: Material) -> void:
	for mesh: Mesh in many:
		var nodes: Array = many[mesh]
		var multi := MultiMesh.new()
		multi.transform_format = MultiMesh.TRANSFORM_3D
		multi.mesh = mesh
		multi.instance_count = nodes.size()
		for i in nodes.size():
			multi.set_instance_transform(i, (nodes[i] as Node3D).transform)
			(nodes[i] as Node3D).free()
		var out := MultiMeshInstance3D.new()
		out.multimesh = multi
		out.material_override = material
		out.layers = SETTING
		parent.add_child(out)


## Stands in for a set that has not been built: an empty floor under the same lights.
func _build_bare_floor() -> void:
	var plane := PlaneMesh.new()
	plane.size = Vector2(120, 90)
	var node := MeshInstance3D.new()
	node.mesh = plane
	node.material_override = _ground_material()
	node.position.z = -25.0
	node.layers = SETTING
	add_child(node)


func _set_material(value: float) -> ShaderMaterial:
	var look: Dictionary = _look.set
	var out := ShaderMaterial.new()
	out.shader = load("res://src/shaders/set.gdshader")
	RegionPalette.apply(out)
	out.set_shader_parameter("value", value * float(look.value))
	out.set_shader_parameter("soil", Color(look.soil))
	out.set_shader_parameter("soil_height", look.soil_height if value == 1.0 else 0.001)
	out.set_shader_parameter("settle_color", Color(look.settle))
	out.set_shader_parameter("settle", look.settle_amount)
	out.set_shader_parameter("tint", Color(look.get("tint", "#FFFFFF")))
	out.set_shader_parameter("mono", look.get("mono", 0.0))
	out.set_shader_parameter("glow_scale", float(look.get("glow", 1.0)) * (1.0 if value == 1.0 else 0.4))
	if value < 1.0:
		out.set_shader_parameter("lift", Color.BLACK.lerp(Color(_look.air.fog), NEAR_LIFT))
	_materials.append(out)
	return out


func _ground_material() -> ShaderMaterial:
	var look: Dictionary = _look.ground
	var out := ShaderMaterial.new()
	out.shader = load("res://src/shaders/ground.gdshader")
	for map: String in ["albedo", "normal", "orm"]:
		out.set_shader_parameter("base_" + map, load("res://assets/textures/%s_%s.webp" % [look.base, map]))
	out.set_shader_parameter("over_albedo", load("res://assets/textures/%s_albedo.webp" % look.over))
	out.set_shader_parameter("grunge", load("res://assets/textures/mask_grunge.webp"))
	for key: String in look:
		if key not in ["base", "over"]:
			out.set_shader_parameter(key, Color(look[key]) if look[key] is String else look[key])
	_materials.append(out)
	return out


func _dress_screen(mesh: MeshInstance3D) -> void:
	mesh.material_override = StageMaterials.named(_look.get("screen", "screen_amber"))
	mesh.set_instance_shader_parameter("kind", 0.0 if "face" in mesh.name else 1.0)
	mesh.set_instance_shader_parameter("seed", fposmod(mesh.position.x * 3.1, 10.0))


func _dress_shaft(mesh: MeshInstance3D) -> void:
	var out := ShaderMaterial.new()
	out.shader = load("res://src/shaders/shaft.gdshader")
	out.set_shader_parameter("color", Color(_look.shaft[0]))
	out.set_shader_parameter("strength", _look.shaft[1])
	out.set_shader_parameter("grunge", load("res://assets/textures/mask_grunge.webp"))
	mesh.material_override = out
	mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_optional.append(mesh)


## Empties from Blender: light_<kind>_n becomes a lamp, prop_<model>_n a CC0 model, the rest feed RegionWeather.
func _place_marker(marker: Node3D) -> void:
	var words := str(marker.name).split("_")
	match words[0]:
		"light":
			var spec: Array = _look.lights.get(words[1], [])
			if not spec.is_empty():
				_lamps.add(words[1], spec, marker.position)
		"prop":
			var id := "_".join(words.slice(1, words.size() - 1))
			var path := "res://assets/models/props/%s/%s.gltf" % [id, id]
			if ResourceLoader.exists(path):
				var prop: Node3D = (load(path) as PackedScene).instantiate()
				marker.add_child(prop)
				for mesh: MeshInstance3D in prop.find_children("*", "MeshInstance3D", true, false):
					mesh.layers = SETTING


func markers(prefix: String) -> Array[Node]:
	return find_children(prefix + "_*", "Node3D", true, false).filter(func(n: Node) -> bool: return not n is MeshInstance3D)


## Hangs the foreground on the edges of the picture and opens the key light far enough to reach the front of the floor.
## BattleStage calls this when its view or the window changes.
func frame_view(home: Vector3, aim: Vector3, fov: float, aspect: float) -> void:
	(key_light as SpotLight3D).spot_angle = minf(KEY_CONE_MAX, float(_look.key[3]) * maxf(1.0, home.z / BattleStage.CAMERA_DISTANCE))
	_frame.hang(home, aim, fov, aspect)


# --- Life -------------------------------------------------------------------------------------------

func _process(delta: float) -> void:
	_time += delta
	if not Settings.val("reduce_motion"):
		_move(delta)
	var cursor := _blink_cursor()
	if _lamps.restless:
		_lamps.shine(_materials, _time, cursor)


## Fans and reels turn, cables and tape swing, loose windows float. All of it stands still with "Reduce motion".
func _move(delta: float) -> void:
	for item in _spinners:
		(item.node as Node3D).rotate_object_local(Vector3.BACK, delta * float(item.speed))
	for item in _swingers:
		var clock := _time * float(item.pace)
		var wave := sin(clock * 0.9 + float(item.phase)) + 0.4 * sin(clock * 2.3 + float(item.phase) * 2.0)
		(item.node as Node3D).transform = (item.rest as Transform3D).rotated_local(Vector3.BACK, wave * float(item.amount))
	for item in _floaters:
		var lift := sin(_time * 0.5 + float(item.phase)) * 0.16
		(item.node as Node3D).transform = (item.rest as Transform3D).rotated_local(Vector3.UP, sin(_time * 0.23 + float(item.phase)) * 0.22).translated(Vector3(0, lift, 0))


## On for a second, off for a second, for as long as it takes. A slow fade when flashing is reduced.
func _blink_cursor() -> float:
	if _cursor == null:
		return 1.0
	var on := 0.6 + 0.4 * sin(_time * 1.5) if Settings.val("reduce_flashing") else float(fmod(_time, 2.0) < 1.15)
	_cursor.visible = on > 0.05
	return on
