class_name DeskScene
extends Node3D
## The night desk: a picture tube, a lamp, a cup of tea, and the machine hall behind the glass.
## Four units to the metre, so the shared surface shaders have the right grain. The desk top is y = 0.

const PROP_SCALE := 4.0
const PROP := "res://assets/models/props/%s/%s.gltf"
const TUBE := Vector2(1.36, 1.02)
const MONITOR := Vector3(1.55, 0.0, -0.75)
const CAMERA := Vector3(0.42, 1.62, 5.9)
const AIM := Vector3(0.20, 0.72, -0.6)
const FOV := 34.0

var screen: DeskScreen
var hall: RackHall
var camera: Camera3D
var lamp_on := true
var environment: Environment
var _lamp_light: SpotLight3D
var _bulb: OmniLight3D
var _tube_light: OmniLight3D
var _rim: DirectionalLight3D
var _lean := Vector2.ZERO
var _time := 0.0
var _night := {}


static func create() -> DeskScene:
	var out := DeskScene.new()
	out._build()
	return out


func _build() -> void:
	screen = DeskScreen.create()
	add_child(screen)
	_build_air()
	_build_room()
	_build_monitor()
	DeskProps.build(self)
	_build_lights()
	camera = Camera3D.new()
	camera.fov = FOV
	camera.current = true
	camera.position = CAMERA
	var lens := CameraAttributesPractical.new()
	lens.dof_blur_far_enabled = Settings.val("depth_of_field")
	lens.dof_blur_far_distance = 8.4
	lens.dof_blur_far_transition = 5.0
	lens.dof_blur_amount = 0.11
	camera.attributes = lens
	add_child(camera)
	camera.look_at_from_position(CAMERA, AIM)
	Settings.changed.connect(_on_setting)


func _on_setting(key: String) -> void:
	match key:
		"depth_of_field": (camera.attributes as CameraAttributesPractical).dof_blur_far_enabled = Settings.val(key)
		"shadows": _lamp_light.shadow_enabled = Settings.val(key)
		"fog": environment.volumetric_fog_enabled = Settings.val(key)
		"quality": environment.ssao_enabled = Settings.val("quality") == "high"


func _build_air() -> void:
	environment = Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color("#0D0F10")
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color("#7C8C93")
	environment.ambient_light_energy = 0.30
	environment.tonemap_mode = Environment.TONE_MAPPER_AGX
	environment.tonemap_exposure = 1.15
	environment.glow_enabled = true
	environment.glow_intensity = 0.7
	environment.glow_bloom = 0.05
	environment.glow_hdr_threshold = 1.0
	environment.ssao_enabled = Settings.val("quality") == "high"
	environment.fog_enabled = true
	environment.fog_light_color = Color("#1B2429")
	environment.fog_density = 0.018
	environment.volumetric_fog_enabled = Settings.val("fog")
	environment.volumetric_fog_density = 0.016
	environment.volumetric_fog_albedo = Color("#B9A88C")
	environment.volumetric_fog_length = 24.0
	var node := WorldEnvironment.new()
	node.environment = environment
	add_child(node)


func _build_room() -> void:
	var top := MeshKit.node(MeshKit.box(Vector3(22, 3.6, 0.22), 0.05, 0.05), "yellowed", Vector3(0, -0.11, 0.3), Vector3(-90, 0, 0))
	top.material_override = _wood()
	add_child(top)
	# The partition: a sill, uprights and the glass between the desk and the hall.
	add_child(MeshKit.node(MeshKit.box(Vector3(24, 0.5, 0.3), 0.05, 0.04), "putty_dark", Vector3(0, 0.02, -2.05)))
	for x: float in [-6.4, -2.1, 4.0, 8.2]:
		add_child(MeshKit.node(MeshKit.box(Vector3(0.20, 8, 0.26), 0.04, 0.03), "putty_dark", Vector3(x, 4.0, -2.05)))
	hall = RackHall.create()
	hall.position = Vector3(0.6, -2.6, -11.0)
	add_child(hall)
	add_child(MeshKit.node(MeshKit.box(Vector3(60, 0.1, 60), 0.02, 0.02), "black_glass", Vector3(0, -2.65, -32)))


func _wood() -> StandardMaterial3D:
	var out := StandardMaterial3D.new()
	out.albedo_color = Color("#5B4331")
	out.roughness = 0.42
	out.uv1_triplanar = true
	out.uv1_scale = Vector3(0.35, 0.35, 0.35)
	var grain := FastNoiseLite.new()
	grain.frequency = 0.012
	grain.domain_warp_enabled = true
	var texture := NoiseTexture2D.new()
	texture.width = 512
	texture.height = 512
	texture.seamless = true
	texture.noise = grain
	texture.color_ramp = _ramp([Color("#8A694C"), Color("#6B4D36"), Color("#94724F")])
	out.albedo_texture = texture
	out.albedo_color = Color("#9A8570")
	return out


static func _ramp(colors: Array) -> Gradient:
	var out := Gradient.new()
	out.offsets = PackedFloat32Array(range(colors.size()).map(func(i: int) -> float: return float(i) / (colors.size() - 1)))
	out.colors = PackedColorArray(colors)
	return out


func _build_monitor() -> void:
	var monitor := Node3D.new()
	monitor.position = MONITOR
	monitor.rotation_degrees = Vector3(-4, -13, 0)
	add_child(monitor)
	var middle := 0.98
	monitor.add_child(MeshKit.node(MeshKit.frame(Vector2(1.86, 1.62), TUBE, 0.42, 0.13, 0.11, 0.05), "putty", Vector3(0, middle, 0.1)))
	monitor.add_child(MeshKit.node(MeshKit.taper(Vector2(1.10, 0.95), Vector2(1.72, 1.48), 1.0, 0.14, 0.05), "putty", Vector3(0, middle, -0.56)))
	monitor.add_child(MeshKit.node(MeshKit.box(Vector3(0.62, 0.16, 0.6), 0.08, 0.03), "putty_dark", Vector3(0, 0.15, -0.2)))
	monitor.add_child(MeshKit.node(MeshKit.box(Vector3(1.24, 1.0, 0.09), 0.18, 0.03), "putty", Vector3(0, 0.045, -0.2), Vector3(-90, 0, 0)))
	for i in 3:
		monitor.add_child(MeshKit.node(MeshKit.box(Vector3(0.09, 0.035, 0.05), 0.01, 0.008), "putty_dark", Vector3(0.36 + i * 0.13, middle - 0.70, 0.31)))
	monitor.add_child(MeshKit.node(MeshKit.box(Vector3(0.035, 0.035, 0.05), 0.017, 0.008), "led_green", Vector3(0.78, middle - 0.70, 0.31)))
	var badge := Label3D.new()
	badge.text = "LAST KNOWN GOOD"
	badge.font = UI.font("display")
	badge.font_size = 64
	badge.pixel_size = 0.00082
	badge.modulate = Color("#3A372F")
	badge.outline_size = 0
	badge.shaded = true
	badge.position = Vector3(-0.50, middle - 0.70, 0.315)
	monitor.add_child(badge)
	var tube := MeshInstance3D.new()
	tube.mesh = MeshKit.tube_face(TUBE + Vector2(0.03, 0.03), 0.07)
	tube.material_override = _tube_material()
	tube.position = Vector3(0, middle, 0.17)
	monitor.add_child(tube)
	_tube_light = OmniLight3D.new()
	_tube_light.light_color = UI.AMBER
	_tube_light.light_energy = 0.9
	_tube_light.omni_range = 3.6
	_tube_light.light_specular = 0.0
	_tube_light.position = Vector3(0, middle, 1.1)
	monitor.add_child(_tube_light)
	DeskProps.sticker(self, monitor, "note", Vector2(0.34, 0.34), Vector3(-0.80, middle + 0.70, 0.325), Vector3(0, 0, 6))


func _tube_material() -> StandardMaterial3D:
	var out := StandardMaterial3D.new()
	out.albedo_color = Color("#141310")
	out.roughness = 0.12
	out.clearcoat_enabled = true
	out.clearcoat_roughness = 0.05
	out.emission_enabled = true
	out.emission_texture = screen.get_texture()
	out.emission = Color.WHITE
	out.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY
	out.emission_energy_multiplier = 2.1
	return out


func _build_lights() -> void:
	_lamp_light = SpotLight3D.new()
	_lamp_light.light_color = Color("#FFD6A3")
	_lamp_light.light_energy = 9.0
	_lamp_light.spot_range = 8.0
	_lamp_light.spot_angle = 58.0
	_lamp_light.spot_attenuation = 0.9
	_lamp_light.shadow_enabled = Settings.val("shadows")
	_lamp_light.shadow_blur = 1.5
	add_child(_lamp_light)
	_lamp_light.look_at_from_position(Vector3(3.35, 2.75, 0.0), Vector3(1.4, 0.0, 0.6))
	_bulb = OmniLight3D.new()
	_bulb.light_color = Color("#FFD6A3")
	_bulb.light_energy = 0.4
	_bulb.omni_range = 5.0
	_bulb.position = Vector3(3.1, 2.3, 0.3)
	add_child(_bulb)
	_rim = DirectionalLight3D.new()
	_rim.light_color = Color("#86A5B5")
	_rim.light_energy = 0.55
	_rim.rotation_degrees = Vector3(-24, 160, 0)
	add_child(_rim)
	_night = {"ambient": environment.ambient_light_energy, "rim": _rim.light_energy}


func toggle_lamp() -> void:
	lamp_on = not lamp_on
	_lamp_light.visible = lamp_on
	_bulb.visible = lamp_on


## 0 is night, 1 is a clear morning. Used by the ending in which somebody presses Y.
func set_dawn(share: float) -> void:
	environment.background_color = Color("#0D0F10").lerp(Color("#E8C9A0"), share)
	environment.ambient_light_color = Color("#7C8C93").lerp(Color("#FFE3BE"), share)
	environment.ambient_light_energy = lerpf(_night.ambient, 0.95, share)
	environment.fog_light_color = Color("#1B2429").lerp(Color("#F0CFA4"), share)
	_rim.light_color = Color("#86A5B5").lerp(Color("#FFD9A6"), share)
	_rim.light_energy = lerpf(_night.rim, 3.2, share)


func _process(delta: float) -> void:
	_time += delta
	if Settings.val("reduce_motion"):
		return
	# Leaning a little in the chair.
	var view := get_viewport().get_visible_rect().size
	var mouse := (get_viewport().get_mouse_position() / view * 2.0 - Vector2.ONE).clamp(-Vector2.ONE, Vector2.ONE)
	_lean = _lean.lerp(mouse, 1.0 - exp(-2.2 * delta))
	var sway := Vector3(_lean.x * 0.16 + sin(_time * 0.23) * 0.03, -_lean.y * 0.07 + sin(_time * 0.31) * 0.015, 0)
	camera.look_at_from_position(CAMERA + sway, AIM + sway * 0.25)
	_tube_light.light_energy = 0.9 * (0.96 + 0.04 * sin(_time * 21.0))


## Where a point of the scene is on the interface, for clicking on props.
func on_screen(at: Vector3) -> Vector2:
	return camera.unproject_position(at)
