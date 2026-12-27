class_name DioramaView
extends TextureRect
## Shows a 3D scene inside the interface. Renders in its own world at the size it is displayed.

var view: SubViewport


static func make(place: Node3D, eye: Camera3D = null) -> DioramaView:
	var out := DioramaView.new()
	out.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	out.view = SubViewport.new()
	out.view.own_world_3d = true
	out.view.msaa_3d = Viewport.MSAA_4X
	out.view.size = Vector2i(64, 64)
	out.view.add_child(place)
	if eye != null:
		out.view.add_child(eye)
	out.add_child(out.view)
	out.texture = out.view.get_texture()
	out.resized.connect(out._fit)
	return out


## A size set before the view was in the tree could not be applied yet.
func _ready() -> void:
	_fit()


func _fit() -> void:
	if not is_inside_tree() or size.x < 2.0 or size.y < 2.0:
		return
	var sharpness := get_viewport().get_stretch_transform().get_scale().x * get_tree().root.scaling_3d_scale
	view.size = Vector2i((size * clampf(sharpness, 0.5, 2.0)).max(Vector2(2, 2)))
