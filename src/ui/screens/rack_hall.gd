class_name RackHall
extends Node3D
## The machine hall in the dark: rows of racks with small red lamps. `lit` 0-1 puts them out from the back.

const ROWS := 9
const SIDE := 7
const RACK := Vector3(2.6, 6.4, 2.2)
const LAMPS_PER_RACK := 16
const LAMP_SHADER := """
shader_type spatial;
render_mode unshaded, cull_disabled;
uniform float lit = 1.0;
uniform float calm = 0.0;
varying vec4 data;
varying vec4 tone;
void vertex() { data = INSTANCE_CUSTOM; tone = COLOR; }
void fragment() {
	float blink = mix(step(0.35, fract(TIME * (0.15 + data.x * 0.9) + data.y)), 0.75, max(calm, step(0.6, data.x)));
	float on = step(data.z, lit - 0.0001);
	ALBEDO = tone.rgb * mix(0.03, 3.4, blink * on);
}
"""

var _material: ShaderMaterial


static func create() -> RackHall:
	var out := RackHall.new()
	out._build()
	return out


func _build() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 212
	var spots: Array[Vector3] = []
	for row in ROWS:
		for i in SIDE * 2:
			var x := (i - SIDE + 0.5) * (RACK.x + 0.12)
			x += 1.5 * signf(x)
			spots.append(Vector3(x, RACK.y * 0.5, -row * 5.2))
	_build_racks(spots)
	_build_lamps(spots, rng)


func _build_racks(spots: Array[Vector3]) -> void:
	var mesh := MultiMesh.new()
	mesh.transform_format = MultiMesh.TRANSFORM_3D
	mesh.mesh = MeshKit.box(RACK, 0.10, 0.05)
	mesh.instance_count = spots.size()
	for i in spots.size():
		mesh.set_instance_transform(i, Transform3D(Basis.IDENTITY, spots[i]))
	_add(mesh, StageMaterials.named("graphite", false))


func _build_lamps(spots: Array[Vector3], rng: RandomNumberGenerator) -> void:
	var mesh := MultiMesh.new()
	mesh.transform_format = MultiMesh.TRANSFORM_3D
	mesh.use_colors = true
	mesh.use_custom_data = true
	var quad := QuadMesh.new()
	quad.size = Vector2(0.10, 0.06)
	mesh.mesh = quad
	mesh.instance_count = spots.size() * LAMPS_PER_RACK
	for i in mesh.instance_count:
		var spot := spots[i / LAMPS_PER_RACK]
		var slot := i % LAMPS_PER_RACK
		var at := spot + Vector3(-0.9 + (slot % 4) * 0.22 + rng.randf_range(0, 1.0), 2.6 - (slot / 4) * 1.45 - rng.randf() * 0.4, RACK.z * 0.5 + 0.02)
		mesh.set_instance_transform(i, Transform3D(Basis.IDENTITY, at))
		var tone := Color("#FF3A1C") if rng.randf() < 0.78 else Color("#FFA030")
		mesh.set_instance_color(i, tone if rng.randf() > 0.12 else Color("#8FD06A"))
		# Each lamp goes out at its own moment, back rows first.
		var depth := 1.0 + spot.z / (ROWS * 5.2)
		mesh.set_instance_custom_data(i, Color(rng.randf(), rng.randf(), clampf(1.0 - depth * 0.86 - rng.randf() * 0.12, 0.0, 0.98), 0.0))
	var shader := Shader.new()
	shader.code = LAMP_SHADER
	_material = ShaderMaterial.new()
	_material.shader = shader
	_material.set_shader_parameter("calm", 1.0 if Settings.val("reduce_flashing") else 0.0)
	_add(mesh, _material)


func _add(mesh: MultiMesh, material: Material) -> void:
	var node := MultiMeshInstance3D.new()
	node.multimesh = mesh
	node.material_override = material
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)


func set_lit(share: float) -> void:
	_material.set_shader_parameter("lit", share)
