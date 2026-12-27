class_name RegionWeather
extends RefCounted
## Things that drift through a region: dust, snow, ash, embers, steam and paper.

## kind: [count, lifetime, half extents, drift, speed, size, alpha, unshaded]
const KINDS := {
	"dust": [60, 10.0, Vector3(9, 2.6, 5), Vector3(0.02, 0.012, 0), 0.09, 0.020, 0.45],
	"snow": [220, 9.0, Vector3(15, 1.0, 9), Vector3(-0.10, -0.05, 0.03), 0.22, 0.030, 0.75],
	"ash": [70, 12.0, Vector3(12, 1.5, 8), Vector3(0.10, -0.03, 0), 0.16, 0.030, 0.55],
}


static func add_to(stage: RegionSet, look: Dictionary) -> void:
	var share := 0.4 if Settings.val("quality") == "low" else 1.0
	for kind: String in look.weather:
		if KINDS.has(kind):
			var spec: Array = KINDS[kind]
			var node := _emitter(int(spec[0] * share), spec[1], spec[2], spec[3], spec[4], _speck(spec[5], Color(Color(look.mote), spec[6])))
			node.position = Vector3(1.0, 2.8 if kind == "dust" else 5.4, -0.5)
			stage.add_child(node)
	for marker: Node3D in stage.markers("ember"):
		marker.add_child(_embers(int(26 * share)))
	for marker: Node3D in stage.markers("steam"):
		marker.add_child(_steam(maxi(4, int(12 * share)), Color(look.get("steam", "#8A7F74"))))


static func _emitter(amount: int, lifetime: float, extents: Vector3, gravity: Vector3, speed: float, mesh: Mesh) -> GPUParticles3D:
	var node := GPUParticles3D.new()
	node.amount = maxi(1, amount)
	node.lifetime = lifetime
	node.preprocess = lifetime
	node.layers = RegionSet.SETTING
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.visibility_aabb = AABB(-extents - Vector3(3, 8, 3), extents * 2.0 + Vector3(6, 16, 6))
	var process := ParticleProcessMaterial.new()
	process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	process.emission_box_extents = extents
	process.gravity = gravity
	process.spread = 180.0
	process.initial_velocity_min = speed * 0.3
	process.initial_velocity_max = speed
	process.scale_min = 0.4
	process.scale_max = 1.5
	process.color_ramp = _ramp([0.0, 0.15, 0.8, 1.0], [0.0, 1.0, 1.0, 0.0])
	node.process_material = process
	node.draw_pass_1 = mesh
	return node


static func _embers(amount: int) -> GPUParticles3D:
	var mesh := _speck(0.05, Color(1.0, 0.45, 0.12))
	(mesh.material as StandardMaterial3D).albedo_color = Color(3.0, 1.1, 0.25)
	var node := _emitter(amount, 4.5, Vector3(0.7, 0.2, 0.7), Vector3(0.12, 0.30, 0), 0.5, mesh)
	(node.process_material as ParticleProcessMaterial).turbulence_enabled = Settings.val("quality") != "low"
	(node.process_material as ParticleProcessMaterial).turbulence_noise_strength = 0.6
	return node


static func _steam(amount: int, color: Color) -> GPUParticles3D:
	var mesh := QuadMesh.new()
	mesh.size = Vector2(1.9, 1.9)
	var puff := GradientTexture2D.new()
	puff.width = 64
	puff.height = 64
	puff.fill = GradientTexture2D.FILL_RADIAL
	puff.fill_from = Vector2(0.5, 0.5)
	puff.fill_to = Vector2(0.5, 0.0)
	puff.gradient = Gradient.new()
	puff.gradient.offsets = PackedFloat32Array([0.0, 0.45, 1.0])
	puff.gradient.colors = PackedColorArray([Color(1, 1, 1, 0.8), Color(1, 1, 1, 0.3), Color(1, 1, 1, 0)])
	var material := _speck(1.0, Color(color, 0.16)).material as StandardMaterial3D
	material.albedo_texture = puff
	mesh.material = material
	var node := _emitter(amount, 6.0, Vector3(0.35, 0.1, 0.35), Vector3(0.05, 0.16, 0), 0.25, mesh)
	var process := node.process_material as ParticleProcessMaterial
	process.angle_max = 360.0
	var grow := Curve.new()
	grow.add_point(Vector2(0, 0.35))
	grow.add_point(Vector2(1, 1.0))
	var texture := CurveTexture.new()
	texture.curve = grow
	process.scale_curve = texture
	return node


static func _speck(size: float, color: Color) -> QuadMesh:
	var quad := QuadMesh.new()
	quad.size = Vector2(size, size)
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	material.vertex_color_use_as_albedo = true
	material.albedo_color = color
	quad.material = material
	return quad


static func _ramp(offsets: Array, alphas: Array) -> GradientTexture1D:
	var gradient := Gradient.new()
	gradient.offsets = PackedFloat32Array(offsets)
	gradient.colors = PackedColorArray(alphas.map(func(a: float) -> Color: return Color(1, 1, 1, a)))
	var out := GradientTexture1D.new()
	out.gradient = gradient
	return out
