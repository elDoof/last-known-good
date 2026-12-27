class_name DeskProps
extends RefCounted
## Set dressing for the night desk. Each thing on it is somewhere in the recovered files.

const KEY := 0.125
const KEY_ROWS := [15, 15, 14, 13, 12, 7]
const Y_KEY := Vector2i(6, 2)

const MUG_AT := Vector3(2.42, 0, 1.55)  ## Clear of the session window at every screen size.


static func build(desk: DeskScene) -> void:
	keyboard(desk)
	mug(desk, MUG_AT)
	model(desk, "ext_desk_lamp", Vector3(3.35, 0, -0.45), -118.0, 0.82)
	model(desk, "ext_tape_recorder", Vector3(3.0, 0.05, 0.95), 24.0, 1.0, Vector3(-90, 0, 0))
	model(desk, "ext_boombox", Vector3(-3.55, 0, -1.05), 24.0)
	model(desk, "ext_cardboard_box", Vector3(-5.1, 0, -0.95), 12.0)
	sticker(desk, desk, "picture", Vector2(1.02, 0.77), Vector3(0.02, 0.78, -1.72), Vector3(-7, 5, -2.5))
	sticker(desk, desk, "crossword", Vector2(0.72, 0.96), Vector3(-0.95, 0.012, 1.0), Vector3(-90, 0, 14))
	pencil(desk, Vector3(-0.72, 0.03, 1.12), 38.0)
	egg_timer(desk, Vector3(2.62, 0, 0.25))


## A CC0 model at desk scale. Missing files leave a gap instead of an error.
static func model(desk: Node3D, id: String, at: Vector3, turn: float, grow := 1.0, tilt := Vector3.ZERO) -> Node3D:
	var path := DeskScene.PROP % [id, id]
	if not ResourceLoader.exists(path):
		return null
	var holder := Node3D.new()
	holder.position = at
	holder.rotation_degrees.y = turn
	var node: Node3D = (load(path) as PackedScene).instantiate()
	node.scale = Vector3.ONE * DeskScene.PROP_SCALE * grow
	node.rotation_degrees = tilt
	holder.add_child(node)
	desk.add_child(holder)
	return holder


static func keyboard(desk: Node3D) -> void:
	var board := Node3D.new()
	board.position = Vector3(1.28, 0.07, 1.02)
	board.rotation_degrees = Vector3(5, -5, 0)
	desk.add_child(board)
	board.add_child(MeshKit.node(MeshKit.box(Vector3(2.12, 0.86, 0.12), 0.06, 0.04), "putty", Vector3.ZERO, Vector3(-90, 0, 0)))
	var cap := MeshKit.taper(Vector2(KEY * 0.93, KEY * 0.93), Vector2(KEY * 0.70, KEY * 0.72), 0.085, 0.02, 0.012)
	for row in KEY_ROWS.size():
		var x := -0.98
		for i: int in KEY_ROWS[row]:
			var wide := _key_width(row, i)
			var key := MeshKit.node(cap, _key_material(row, i), Vector3(x + wide * KEY * 0.5, 0.095, -0.33 + row * KEY * 1.02), Vector3(-90, 0, 0))
			key.scale.x = wide
			board.add_child(key)
			x += wide * KEY


static func _key_width(row: int, i: int) -> float:
	if row == 5:
		return [1.4, 1.2, 1.4, 6.9, 1.4, 1.2, 2.2][i]
	if i == KEY_ROWS[row] - 1:
		return 15.7 - (KEY_ROWS[row] - 1) - (0.5 * row if row > 1 else 0.0)
	return 1.0 + 0.5 * row if i == 0 and row > 1 else 1.0


## One key matters.
static func _key_material(row: int, i: int) -> String:
	if Vector2i(i, row) == Y_KEY:
		return "orange"
	var is_edge: bool = i == 0 or i == KEY_ROWS[row] - 1 or row == 0 or (row == 5 and i != 3)
	return "keycap_dark" if is_edge else "keycap"


static func mug(desk: Node3D, at: Vector3) -> void:
	var holder := Node3D.new()
	holder.position = at
	desk.add_child(holder)
	const R := 0.19
	const H := 0.42
	var wall := [[R * 0.86, 0.0, -PI * 0.5], [R * 0.97, 0.02, -0.6], [R, 0.06, 0.0], [R, H - 0.012, 0.0], [R - 0.006, H, PI * 0.5], [R - 0.022, H, PI * 0.5], [R - 0.028, H - 0.012, PI], [R - 0.03, H - 0.09, PI]]
	holder.add_child(MeshKit.node(MeshKit.lathe(wall, false), "bone", Vector3.ZERO, Vector3(-90, 0, 0)))
	var tea := MeshKit.node(MeshKit.lathe([[R - 0.03, 0.0, 0.0], [R - 0.03, 0.005, PI * 0.5]]), "copper", Vector3(0, H - 0.09, 0), Vector3(-90, 0, 0))
	var brown := StandardMaterial3D.new()
	brown.albedo_color = Color("#7A4320")
	brown.roughness = 0.08
	tea.material_override = brown
	holder.add_child(tea)
	var ring := TorusMesh.new()
	ring.inner_radius = 0.085
	ring.outer_radius = 0.13
	ring.rings = 24
	ring.ring_segments = 12
	holder.add_child(MeshKit.node(ring, "bone", Vector3(-R - 0.02, H * 0.52, 0), Vector3(90, 0, 0)))
	var heart := Decal.new()
	heart.texture_albedo = UI.icon("ui/integrity")
	heart.size = Vector3(0.2, R, 0.2)
	heart.position = Vector3(0.02, H * 0.5, R)
	heart.rotation_degrees.x = 90
	holder.add_child(heart)
	var bounce := OmniLight3D.new()  # The lamp stands behind the mug, so its front would stay black.
	bounce.light_color = Color("#FFD6A3")
	bounce.light_energy = 0.55
	bounce.light_specular = 0.0
	bounce.omni_range = 1.1
	bounce.position = Vector3(-0.3, H * 1.1, 0.7)
	holder.add_child(bounce)
	holder.add_child(steam(Vector3(0, H, 0)))


static func steam(at: Vector3) -> GPUParticles3D:
	var out := GPUParticles3D.new()
	out.amount = 14
	out.lifetime = 3.4
	out.preprocess = 3.4
	out.position = at
	out.visibility_aabb = AABB(Vector3(-1, 0, -1), Vector3(2, 2.5, 2))
	var process := ParticleProcessMaterial.new()
	process.direction = Vector3.UP
	process.spread = 9.0
	process.gravity = Vector3(0.015, 0.03, 0)
	process.initial_velocity_min = 0.10
	process.initial_velocity_max = 0.17
	process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	process.emission_sphere_radius = 0.07
	process.scale_min = 0.7
	process.scale_max = 1.5
	process.turbulence_enabled = true
	process.turbulence_noise_strength = 0.25
	process.turbulence_noise_scale = 2.2
	process.color_ramp = _texture(DeskScene._ramp([Color(1, 1, 1, 0), Color(1, 1, 1, 0.13), Color(1, 1, 1, 0)]))
	out.process_material = process
	var quad := QuadMesh.new()
	quad.size = Vector2(0.26, 0.26)
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	material.vertex_color_use_as_albedo = true
	material.albedo_color = Color("#E9D9BC")
	var puff := GradientTexture2D.new()
	puff.fill = GradientTexture2D.FILL_RADIAL
	puff.fill_from = Vector2(0.5, 0.5)
	puff.fill_to = Vector2(1.0, 0.5)
	puff.gradient = DeskScene._ramp([Color.WHITE, Color(1, 1, 1, 0.35), Color(1, 1, 1, 0)])
	material.albedo_texture = puff
	quad.material = material
	out.draw_pass_1 = quad
	return out


static func _texture(gradient: Gradient) -> GradientTexture1D:
	var out := GradientTexture1D.new()
	out.gradient = gradient
	return out


## A sheet of paper with something drawn on it. `view_parent` holds the viewport that draws it.
static func sticker(view_parent: Node, parent: Node3D, kind: String, size: Vector2, at: Vector3, turn: Vector3) -> void:
	var sheet := DeskPaper.create(kind)
	view_parent.add_child(sheet)
	var node := MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size = size
	node.mesh = quad
	var material := StandardMaterial3D.new()
	material.albedo_texture = sheet.get_texture()
	material.roughness = 0.95
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	node.material_override = material
	node.position = at
	node.rotation_degrees = turn
	parent.add_child(node)
	if kind == "picture":
		for x: float in [-0.42, 0.42]:
			var tape := MeshInstance3D.new()
			var strip := QuadMesh.new()
			strip.size = Vector2(0.20, 0.07)
			tape.mesh = strip
			tape.material_override = StageMaterials.named("clear_tint", false)
			tape.position = Vector3(x * size.x, size.y * 0.48, 0.004)
			tape.rotation_degrees.z = 40.0 * signf(x)
			node.add_child(tape)


static func pencil(desk: Node3D, at: Vector3, turn: float) -> void:
	var holder := Node3D.new()
	holder.position = at
	holder.rotation_degrees = Vector3(0, turn, 0)
	desk.add_child(holder)
	holder.add_child(MeshKit.node(MeshKit.lathe([[0.022, 0.0, 0.0], [0.022, 0.52, 0.0]]), "yellowed"))
	holder.add_child(MeshKit.node(MeshKit.lathe([[0.022, 0.52, 0.3], [0.006, 0.60, 0.3]]), "card_stock"))
	holder.add_child(MeshKit.node(MeshKit.lathe([[0.023, -0.06, 0.0], [0.023, 0.0, 0.0]]), "oxblood"))


## "Have learned to sleep in fourteen-minute pieces. Egg timer."
static func egg_timer(desk: Node3D, at: Vector3) -> void:
	var profile := []
	for i in 13:
		var t := lerpf(-1.25, 1.45, i / 12.0)
		profile.append([maxf(0.012, cos(t) * 0.155), 0.17 + sin(t) * (0.20 if t > 0 else 0.17), t])
	desk.add_child(MeshKit.node(MeshKit.lathe(profile), "bone", at, Vector3(-90, 0, 0)))
	desk.add_child(MeshKit.node(MeshKit.lathe([[0.158, 0.0, 0.0], [0.158, 0.025, 0.0]]), "steel", at + Vector3(0, 0.155, 0), Vector3(-90, 0, 0)))
