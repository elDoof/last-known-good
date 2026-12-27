class_name Vfx
extends RefCounted
## One-shot effects in the 3D stage. Each frees itself.

enum Wall { RAISE, HOLD, BREAK }

## kind: [mesh size, count, speed, gravity, lifetime, spread, unshaded]
const BURSTS := {
	"sparks": [Vector3(0.018, 0.018, 0.10), 26, 7.0, -9.0, 0.45, 60.0, true],
	"shards": [Vector3(0.09, 0.06, 0.07), 16, 4.5, -12.0, 0.8, 70.0, false],
	"keys": [Vector3(0.10, 0.07, 0.10), 14, 5.0, -12.0, 1.0, 60.0, false],
	"bits": [Vector3(0.05, 0.05, 0.05), 30, 2.6, 1.2, 0.8, 180.0, true],
	"smoke": [Vector3(0.22, 0.22, 0.22), 12, 0.9, 1.0, 1.1, 60.0, false],
	"spores": [Vector3(0.045, 0.045, 0.045), 34, 1.6, 0.5, 1.2, 180.0, true],
	"scrap": [Vector3(0.12, 0.03, 0.08), 12, 4.0, -11.0, 0.9, 50.0, false],
	"frost": [Vector3(0.03, 0.10, 0.03), 20, 2.2, -3.0, 0.8, 120.0, true],
}
const STAR_LENGTHS := [1.0, 0.74, 0.92, 0.66, 1.0, 0.8, 0.95, 0.7, 0.86]
const STAR_POINTS := 9
const STAR_ABOVE_WALL := 4
const PRINT_PRIORITY := 40  ## Flat printed effects are drawn over the machines.
const WALL_ROWS := 5
const BRICK := Vector2(0.38, 0.2)
const BRICK_JOINT := 0.045
const STYLES := {  ## character id: [tracer colour, burst]
	"redline": ["#FF7A35", "sparks"], "spool": ["#C9A961", "bits"], "mildew": ["#A7D98A", "spores"],
	"solder": ["#D8D6CE", "scrap"], "afterimage": ["#B9AEDC", "bits"], "rev0": ["#C2406F", "shards"],
}


static func burst(parent: Node3D, at: Vector3, kind: String, color: Color, amount := 1.0, direction := Vector3.UP) -> void:
	var spec: Array = BURSTS[kind]
	var node := GPUParticles3D.new()
	node.one_shot = true
	node.explosiveness = 0.94
	node.amount = maxi(4, roundi(spec[1] * amount * (0.5 if Settings.val("quality") == "low" else 1.0)))
	node.lifetime = spec[4]
	var process := ParticleProcessMaterial.new()
	process.direction = direction
	process.spread = spec[5]
	process.initial_velocity_min = float(spec[2]) * 0.45
	process.initial_velocity_max = spec[2]
	process.gravity = Vector3(0, spec[3], 0)
	process.angular_velocity_min = -500.0
	process.angular_velocity_max = 500.0
	process.scale_min = 0.5
	process.scale_max = 1.3
	process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	process.emission_sphere_radius = 0.12
	var shrink := Curve.new()
	shrink.add_point(Vector2(0, 1))
	shrink.add_point(Vector2(0.6, 0.8))
	shrink.add_point(Vector2(1, 0))
	var curve := CurveTexture.new()
	curve.curve = shrink
	process.scale_curve = curve
	node.process_material = process
	var box := BoxMesh.new()
	box.size = spec[0]
	box.material = _material(color, spec[6])
	node.draw_pass_1 = box
	if kind == "sparks":
		node.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Y_TO_VELOCITY
		box.size = Vector3(0.018, 0.13, 0.018)
	parent.add_child(node)
	node.global_position = at
	node.emitting = true
	node.finished.connect(node.queue_free)


static func _material(color: Color, unshaded: bool) -> StandardMaterial3D:
	var out := StandardMaterial3D.new()
	out.albedo_color = color
	if unshaded:
		out.emission_enabled = true
		out.emission = color
		out.emission_energy_multiplier = 2.4
	else:
		out.roughness = 0.6
	return out


## A solid slug of light between two points. Returns its travel time.
static func tracer(parent: Node3D, from: Vector3, to: Vector3, color: Color, seconds := 0.09) -> float:
	var travel := Settings.time(seconds)
	var node := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(0.05, 0.05, 0.9)
	box.material = _material(color, true)
	node.mesh = box
	parent.add_child(node)
	node.global_position = from
	if from.distance_to(to) > 0.01:
		node.look_at(to)
	var tween := node.create_tween()
	tween.tween_property(node, "global_position", to, travel)
	tween.tween_callback(node.queue_free)
	return travel


## A flat ring that opens on the floor or around a target.
static func ring(parent: Node3D, at: Vector3, color: Color, radius := 1.6, seconds := 0.35, upright := false) -> void:
	var node := MeshInstance3D.new()
	var torus := TorusMesh.new()
	torus.inner_radius = 0.93
	torus.outer_radius = 1.0
	torus.rings = 40
	torus.ring_segments = 6
	var material := _material(color, true)
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	torus.material = material
	node.mesh = torus
	parent.add_child(node)
	node.global_position = at
	if upright:
		node.rotation.x = PI * 0.5
	node.scale = Vector3.ONE * 0.2
	var tween := node.create_tween()
	tween.tween_property(node, "scale", Vector3(radius, 0.4, radius), Settings.time(seconds)).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	tween.parallel().tween_property(material, "albedo_color:a", 0.0, Settings.time(seconds))
	tween.parallel().tween_property(material, "emission_energy_multiplier", 0.0, Settings.time(seconds))
	tween.tween_callback(node.queue_free)


## Firewall, printed like a cartoon brick wall standing in front of a unit. RAISE builds it brick by brick,
## HOLD shows it taking a blow, BREAK scatters the bricks. `size` is 1 for a unit of ordinary height.
static func wall(parent: Node3D, at: Vector3, facing: float, what := Wall.RAISE, size := 1.0) -> void:
	var node := Node3D.new()
	parent.add_child(node)
	node.global_position = at + Vector3(0.95 * facing * size, 0.0, 0.7)
	node.rotation_degrees.y = -28.0 * facing
	node.scale = Vector3.ONE * size
	var width := BRICK.x * 2.0 + BRICK_JOINT
	var longest := 0.0
	for row in WALL_ROWS:
		var parts: Array = [BRICK.x, BRICK.x] if row % 2 == 0 else [BRICK.x * 0.5 - BRICK_JOINT * 0.5, BRICK.x, BRICK.x * 0.5 - BRICK_JOINT * 0.5]
		var x := -width * 0.5
		for column in parts.size():
			var brick := _brick(parts[column], UI.TEAL.lightened([0.0, 0.16, 0.07][(row * 2 + column) % 3]))
			node.add_child(brick)
			brick.position = Vector3(x + parts[column] * 0.5, (row - (WALL_ROWS - 1) * 0.5) * (BRICK.y + BRICK_JOINT), 0.0)
			x += parts[column] + BRICK_JOINT
			longest = maxf(longest, _move_brick(brick, what, facing, row * 0.028 + column * 0.012))
	var end := node.create_tween()
	end.tween_interval(longest + 0.02)
	end.tween_callback(node.queue_free)


static func _brick(width: float, color: Color) -> Node3D:
	var out := Node3D.new()
	for layer: Array in [[Vector2(width, BRICK.y) + Vector2.ONE * BRICK_JOINT * 1.6, UI.INK, 0], [Vector2(width, BRICK.y), color, 1]]:
		var quad := QuadMesh.new()
		quad.size = layer[0]
		out.add_child(_print(quad, layer[1], layer[2]))
	return out


## Starts the brick's own movement and returns how long it takes.
static func _move_brick(brick: Node3D, what: Wall, facing: float, delay: float) -> float:
	var tween := brick.create_tween()
	var home := brick.position
	match what:
		Wall.RAISE:
			brick.scale = Vector3.ONE * 0.001
			tween.tween_interval(maxf(0.001, Settings.time(delay)))
			tween.tween_property(brick, "scale", Vector3.ONE, Settings.time(0.10)).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			tween.tween_interval(Settings.time(0.24))
			tween.tween_property(brick, "scale", Vector3(1.0, 0.001, 1.0), Settings.time(0.09))
			return Settings.time(delay + 0.43)
		Wall.HOLD:
			brick.position = home - Vector3(0.10 * facing, 0, 0)
			tween.tween_property(brick, "position", home, Settings.time(0.14)).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
			tween.tween_interval(Settings.time(0.05))
			tween.tween_property(brick, "scale", Vector3(1.0, 0.001, 1.0), Settings.time(0.09))
			return Settings.time(0.28)
	var goal := home + Vector3(-facing * randf_range(0.3, 1.5), randf_range(-0.5, 1.0), 0.0)
	tween.tween_property(brick, "position", goal, Settings.time(0.34)).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tween.parallel().tween_property(brick, "rotation:z", randf_range(-4.0, 4.0), Settings.time(0.34))
	tween.parallel().tween_property(brick, "scale", Vector3.ONE * 0.001, Settings.time(0.34)).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	return Settings.time(0.34)


## One flat sheet of ink. A higher `order` is printed later, so it lies on top.
static func _print(mesh: Mesh, color: Color, order: int) -> MeshInstance3D:
	var sheet := MeshInstance3D.new()
	sheet.mesh = mesh
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.albedo_color = color
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	material.no_depth_test = true
	material.render_priority = PRINT_PRIORITY + order
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	sheet.material_override = material
	sheet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return sheet


## A printed starburst at the point of impact: dark outline, paper white, one ink. Gone after a few frames.
static func star(parent: Node3D, at: Vector3, color: Color, size: float) -> void:
	var node := Node3D.new()
	parent.add_child(node)
	node.global_position = at
	node.rotation.z = randf() * TAU
	for layer: Array in [[1.0, UI.INK, 0], [0.86, color, 1], [0.5, UI.PAPER, 2]]:
		node.add_child(_print(_star_mesh(size * layer[0]), layer[1], layer[2] + STAR_ABOVE_WALL))
	node.scale = Vector3.ONE * 0.35
	var tween := node.create_tween()
	tween.tween_property(node, "scale", Vector3.ONE, Settings.time(0.06)).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tween.tween_interval(Settings.time(0.07))
	tween.tween_property(node, "scale", Vector3(1.25, 0.02, 1.0), Settings.time(0.07))
	tween.tween_callback(node.queue_free)


## A flat star facing the camera side (+Z), with uneven points so that no two hits look the same.
static func _star_mesh(size: float) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rim: Array[Vector3] = []
	for i in STAR_POINTS * 2:
		var angle := TAU * i / (STAR_POINTS * 2)
		var reach: float = size * (STAR_LENGTHS[i / 2] if i % 2 == 0 else 0.46)
		rim.append(Vector3(cos(angle) * reach, sin(angle) * reach, 0.0))
	for i in rim.size():
		tool.add_vertex(Vector3.ZERO)
		tool.add_vertex(rim[(i + 1) % rim.size()])
		tool.add_vertex(rim[i])
	return tool.commit()

