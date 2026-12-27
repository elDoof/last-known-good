class_name DeskProp
extends Control
## An object lying on a desk, seen from straight above, with the same hard shadow as everything else on it.

const SHADOW := Vector2(13, 16)
const EYE_HEIGHT := 20.0
const TILT := 24.0  ## Degrees away from straight down, so that tall things still read.
const SPAN := 2.3   ## Metres every prop is scaled to, whatever its real size.
const FRAME := 2.9


## `size_px` is the longest side on screen. `turn` is how it was put down, in degrees.
static func make(prop: String, size_px: float, turn := 0.0) -> DeskProp:
	var out := DeskProp.new()
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	out.custom_minimum_size = Vector2(size_px, size_px)
	var place := Diorama.new()
	var item := place.prop(prop, Vector3.ZERO, 1.0, turn)
	var box := _bounds(item)
	var fit := SPAN / maxf(0.001, maxf(box.size.x, box.size.z))
	item.scale = Vector3.ONE * fit
	item.position = -(box.get_center() * fit).rotated(Vector3.UP, deg_to_rad(turn))
	for spec: Array in [[Vector3(-52, 34, 0), 2.3, "#FFE9C8"], [Vector3(-30, 190, 0), 0.7, "#AFC7D0"]]:
		var sun := DirectionalLight3D.new()
		sun.rotation_degrees = spec[0]
		sun.light_energy = spec[1]
		sun.light_color = Color(str(spec[2]))
		place.add_child(sun)
	var eye := Camera3D.new()
	eye.projection = Camera3D.PROJECTION_ORTHOGONAL
	eye.size = FRAME
	eye.current = true
	var away := Vector3(0, EYE_HEIGHT, 0).rotated(Vector3.RIGHT, deg_to_rad(TILT))
	eye.look_at_from_position(away, Vector3.ZERO, Vector3.FORWARD)
	var view := DioramaView.make(place, eye)
	view.view.transparent_bg = true
	view.view.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE
	view.set_anchors_preset(Control.PRESET_FULL_RECT)
	var shade := TextureRect.new()
	shade.texture = view.texture
	shade.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	shade.modulate = Color(0, 0, 0, 0.42)
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	shade.offset_left = SHADOW.x
	shade.offset_right = SHADOW.x
	shade.offset_top = SHADOW.y
	shade.offset_bottom = SHADOW.y
	out.add_child(shade)
	out.add_child(view)
	return out


## Size of everything under a node, in the node's own space.
static func _bounds(top: Node3D) -> AABB:
	var out := AABB()
	for mesh: MeshInstance3D in top.find_children("*", "MeshInstance3D", true, false):
		var at := Transform3D.IDENTITY
		var node: Node3D = mesh
		while node != top:
			at = node.transform * at
			node = node.get_parent()
		var box := at * mesh.get_aabb()
		out = box if out.size == Vector3.ZERO else out.merge(box)
	return out
