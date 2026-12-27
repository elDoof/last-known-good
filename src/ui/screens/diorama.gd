class_name Diorama
extends Node3D
## A tabletop scene built in code from moulded primitives, cables and the CC0 props. Lives behind a screen in
## Game.main.world, or inside a DioramaView. Scene builders get a Diorama and fill it.

const PARALLAX := 0.16

static var _surfaces := {}

var camera: Camera3D
var environment: Environment
var key_light: DirectionalLight3D
var hero: ModelRig
var parallax := true
var _ticks: Array[Callable] = []
var _time := 0.0
var _eye := Vector3(0, 1.8, 8)
var _aim := Vector3(0, 1.2, 0)
var _nudge := Vector2.ZERO
var _shake := 0.0


# --- Air and camera ---------------------------------------------------------------------------------

## `look`: sky, ambient [colour, energy], key [colour, energy, angles], rim [colour, energy, angles], fog [colour, density], floor.
func light(look: Dictionary) -> void:
	environment = Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color(look.sky)
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(look.ambient[0])
	environment.ambient_light_energy = look.ambient[1]
	environment.tonemap_mode = Environment.TONE_MAPPER_AGX
	environment.tonemap_exposure = float(look.get("exposure", 1.15))
	environment.glow_enabled = true
	environment.glow_intensity = 0.6
	environment.glow_bloom = 0.05
	environment.glow_hdr_threshold = 1.1
	environment.ssao_enabled = Settings.val("quality") == "high"
	environment.ssao_intensity = 2.0
	environment.fog_enabled = true
	environment.fog_light_color = Color(look.fog[0])
	environment.fog_density = look.fog[1]
	environment.fog_sky_affect = 0.0
	_reflect(str(look.get("env", "")))
	if Settings.val("fog") and look.get("haze", 0.0) > 0.0:
		environment.volumetric_fog_enabled = true
		environment.volumetric_fog_density = look.haze
		environment.volumetric_fog_albedo = Color(look.fog[0]).lightened(0.4)
		environment.volumetric_fog_length = 24.0
	var node := WorldEnvironment.new()
	node.environment = environment
	add_child(node)
	key_light = _sun(look.key, true)
	if look.has("rim"):
		_sun(look.rim, false)
	if look.has("floor"):
		floor_plane(look.floor)


func _reflect(region: String) -> void:
	var path := "res://assets/textures/env_%s.hdr" % region
	if region == "" or not ResourceLoader.exists(path):
		return
	var panorama := PanoramaSkyMaterial.new()
	panorama.panorama = load(path)
	environment.sky = Sky.new()
	environment.sky.sky_material = panorama
	environment.reflected_light_source = Environment.REFLECTION_SOURCE_SKY


func _sun(spec: Array, shadows: bool) -> DirectionalLight3D:
	var sun := DirectionalLight3D.new()
	sun.light_color = Color(spec[0])
	sun.light_energy = spec[1]
	sun.rotation_degrees = spec[2]
	sun.shadow_enabled = shadows and bool(Settings.val("shadows"))
	sun.directional_shadow_max_distance = 26.0
	sun.shadow_blur = 1.4
	sun.light_volumetric_fog_energy = 0.25
	add_child(sun)
	return sun


## `shift` slides the picture sideways, so the subject clears the interface. Positive moves it left.
func look_from(eye: Vector3, aim: Vector3, fov := 34.0, shift := 0.0, focus := 0.0) -> void:
	_eye = eye
	_aim = aim
	camera = Camera3D.new()
	camera.fov = fov
	camera.h_offset = shift
	camera.current = true
	if focus > 0.0 and Settings.val("depth_of_field"):
		var lens := CameraAttributesPractical.new()
		lens.dof_blur_far_enabled = true
		lens.dof_blur_far_distance = focus
		lens.dof_blur_far_transition = focus * 0.6
		lens.dof_blur_amount = 0.07
		camera.attributes = lens
	add_child(camera)
	camera.look_at_from_position(_eye, _aim)


func move_camera(eye: Vector3, aim: Vector3, seconds: float) -> Tween:
	var from_eye := _eye
	var from_aim := _aim
	var tween := create_tween()
	tween.tween_method(func(t: float) -> void:
		_eye = from_eye.lerp(eye, t)
		_aim = from_aim.lerp(aim, t), 0.0, 1.0, Settings.time(seconds)).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	return tween


func shake(amount: float) -> void:
	_shake = minf(1.2, _shake + amount * Settings.shake())


func _process(delta: float) -> void:
	_time += delta
	for tick in _ticks:
		tick.call(_time)
	if camera == null:
		return
	var goal := Vector2.ZERO
	if parallax and not Settings.val("reduce_motion"):
		var view := get_viewport().get_visible_rect().size
		goal = (get_viewport().get_mouse_position() / view - Vector2(0.5, 0.5)).clamp(Vector2(-0.5, -0.5), Vector2(0.5, 0.5)) * PARALLAX * 2.0
	_nudge = _nudge.lerp(goal, 1.0 - exp(-3.0 * delta))
	_shake = maxf(0.0, _shake - 7.0 * _shake * delta)
	var jolt := Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * _shake * 0.08
	camera.look_at_from_position(_eye + Vector3(_nudge.x, -_nudge.y * 0.6, 0) + jolt, _aim + jolt)


## Calls `tick(seconds)` every frame. Decorative movement stops with reduced motion.
func animate(tick: Callable) -> void:
	if not Settings.val("reduce_motion"):
		_ticks.append(tick)


## A photographed surface from assets/textures, for floors, walls and big plain parts.
static func surface(name: String, repeat := 0.5, tint := Color.WHITE) -> ORMMaterial3D:
	var key := "%s/%.2f/%s" % [name, repeat, tint.to_html()]
	if not _surfaces.has(key):
		var out := ORMMaterial3D.new()
		out.albedo_texture = load("res://assets/textures/%s_albedo.webp" % name)
		out.orm_texture = load("res://assets/textures/%s_orm.webp" % name.replace("_navy", ""))
		out.normal_enabled = true
		out.normal_texture = load("res://assets/textures/%s_normal.webp" % name.replace("_navy", ""))
		out.albedo_color = tint
		out.uv1_triplanar = true
		out.uv1_world_triplanar = true
		out.uv1_scale = Vector3.ONE * repeat
		_surfaces[key] = out
	return _surfaces[key]


# --- Building blocks --------------------------------------------------------------------------------

func _put(mesh: Mesh, at: Vector3, material: Variant, turn: Vector3, into: Node3D) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = material if material is Material else StageMaterials.named(material, false)
	node.position = at
	node.rotation_degrees = turn
	(self if into == null else into).add_child(node)
	return node


func group(at := Vector3.ZERO, turn := Vector3.ZERO, into: Node3D = null) -> Node3D:
	var node := Node3D.new()
	node.position = at
	node.rotation_degrees = turn
	(self if into == null else into).add_child(node)
	return node


## A box with moulded edges. `at` is its centre.
func box(size: Vector3, at: Vector3, material: Variant, turn := Vector3.ZERO, into: Node3D = null, radius := 0.03) -> MeshInstance3D:
	return _put(SolidMesh.rounded(size, radius), at, material, turn, into)


func cyl(radius: float, tall: float, at: Vector3, material: Variant, turn := Vector3.ZERO, into: Node3D = null, top := -1.0) -> MeshInstance3D:
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius if top < 0.0 else top
	mesh.bottom_radius = radius
	mesh.height = tall
	mesh.radial_segments = 28
	return _put(mesh, at, material, turn, into)


func ball(radius: float, at: Vector3, material: Variant, into: Node3D = null, squash := 1.0) -> MeshInstance3D:
	var mesh := SphereMesh.new()
	mesh.radius = radius
	mesh.height = radius * 2.0 * squash
	mesh.radial_segments = 24
	mesh.rings = 12
	return _put(mesh, at, material, Vector3.ZERO, into)


func ring(outer: float, thick: float, at: Vector3, material: Variant, turn := Vector3.ZERO, into: Node3D = null) -> MeshInstance3D:
	var mesh := TorusMesh.new()
	mesh.outer_radius = outer
	mesh.inner_radius = outer - thick
	mesh.rings = 40
	return _put(mesh, at, material, turn, into)


func plane(size: Vector2, at: Vector3, material: Variant, turn := Vector3.ZERO, into: Node3D = null) -> MeshInstance3D:
	var mesh := QuadMesh.new()
	mesh.size = size
	return _put(mesh, at, material, turn, into)


func floor_plane(material: Variant) -> MeshInstance3D:
	return plane(Vector2(70, 50), Vector3(0, 0, -8), material, Vector3(-90, 0, 0))


## A tube through the points, for leads, pipes and hoses.
func cable(points: Array, radius: float, material: Variant, into: Node3D = null) -> MeshInstance3D:
	var curve := Curve3D.new()
	for i in points.size():
		var before: Vector3 = points[maxi(0, i - 1)]
		var after: Vector3 = points[mini(points.size() - 1, i + 1)]
		var tangent := (after - before) * 0.22
		curve.add_point(points[i], -tangent, tangent)
	return _put(SolidMesh.tube(curve, radius), Vector3.ZERO, material, Vector3.ZERO, into)


## A lead that hangs between two points.
func sag(from: Vector3, to: Vector3, drop: float, radius: float, material: Variant, into: Node3D = null) -> MeshInstance3D:
	var points := []
	for i in 7:
		var t := i / 6.0
		points.append(from.lerp(to, t) - Vector3(0, drop * 4.0 * t * (1.0 - t), 0))
	return cable(points, radius, material, into)


func screen(size: Vector2, at: Vector3, colour := "amber", shows := "data", turn := Vector3.ZERO, into: Node3D = null) -> MeshInstance3D:
	var node := plane(size, at, "screen_" + colour, turn, into)
	node.set_instance_shader_parameter("kind", 0.0 if shows == "face" else 1.0)
	node.set_instance_shader_parameter("seed", randf() * 10.0)
	return node


func words(text: String, at: Vector3, tall := 0.2, colour := UI.INK, font := "mono", turn := Vector3.ZERO, into: Node3D = null) -> Label3D:
	var node := Label3D.new()
	node.text = text
	node.font = UI.font(font)
	node.font_size = 66
	node.pixel_size = tall / 66.0
	node.modulate = colour
	node.outline_size = 0
	node.shaded = true
	node.double_sided = false
	node.position = at
	node.rotation_degrees = turn
	node.alpha_cut = Label3D.ALPHA_CUT_DISCARD
	(self if into == null else into).add_child(node)
	return node


func picture(texture: Texture2D, size: float, at: Vector3, turn := Vector3.ZERO, into: Node3D = null) -> Sprite3D:
	var node := Sprite3D.new()
	node.texture = texture
	node.pixel_size = size / maxf(1.0, texture.get_width()) if texture != null else 0.01
	node.position = at
	node.rotation_degrees = turn
	node.shaded = true
	node.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	(self if into == null else into).add_child(node)
	return node


## One of assets/models/props/ext_*. They are real-world size; `scale` brings them up to character size.
func prop(name: String, at: Vector3, scale := 2.6, turn := 0.0, into: Node3D = null) -> Node3D:
	var path := "res://assets/models/props/ext_%s/ext_%s.gltf" % [name, name]
	var node: Node3D = (load(path) as PackedScene).instantiate()
	node.position = at
	node.scale = Vector3.ONE * scale
	node.rotation_degrees.y = turn
	(self if into == null else into).add_child(node)
	return node


func lamp(at: Vector3, colour: String, energy := 3.0, reach := 6.0, into: Node3D = null, shadows := false) -> OmniLight3D:
	var node := OmniLight3D.new()
	node.position = at
	node.light_color = Color(colour)
	node.light_energy = energy
	node.omni_range = reach
	node.shadow_enabled = shadows and bool(Settings.val("shadows"))
	(self if into == null else into).add_child(node)
	return node


func beam(at: Vector3, aim: Vector3, colour: String, energy := 8.0, angle := 32.0, reach := 12.0) -> SpotLight3D:
	var node := SpotLight3D.new()
	node.light_color = Color(colour)
	node.light_energy = energy
	node.spot_angle = angle
	node.spot_range = reach
	node.spot_attenuation = 0.8
	node.shadow_enabled = bool(Settings.val("shadows"))
	node.shadow_blur = 1.6
	node.light_volumetric_fog_energy = 2.0
	add_child(node)
	node.look_at_from_position(at, aim, Vector3.UP if absf((aim - at).normalized().y) < 0.98 else Vector3.RIGHT)
	return node


## The player's machine, standing in the scene.
func add_hero(character: String, at: Vector3, right := true, turn := 0.0) -> ModelRig:
	hero = ModelRig.create("characters", character, right)
	hero.position = at
	hero.rotation_degrees.y = turn
	add_child(hero)
	return hero


func motes(colour: Color, amount := 60, drift := Vector3(0.02, 0.02, 0), size := 0.02) -> GPUParticles3D:
	var out := GPUParticles3D.new()
	out.amount = amount
	out.lifetime = 9.0
	out.preprocess = 9.0
	out.visibility_aabb = AABB(Vector3(-10, -3, -8), Vector3(20, 10, 16))
	var process := ParticleProcessMaterial.new()
	process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	process.emission_box_extents = Vector3(6, 3, 4)
	process.gravity = drift
	process.initial_velocity_max = 0.08
	process.spread = 180.0
	process.scale_min = 0.5
	process.scale_max = 1.5
	out.process_material = process
	var quad := QuadMesh.new()
	quad.size = Vector2(size, size)
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	material.albedo_color = colour
	quad.material = material
	out.draw_pass_1 = quad
	out.position = Vector3(0, 2.5, 0)
	add_child(out)
	return out
