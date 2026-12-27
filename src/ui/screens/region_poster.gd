class_name RegionPoster
extends Button
## A travel poster for a region: the place itself with some of the locals in it, its rule, and who lives there.

const LOCALS := 3
const FOV := 30.0
const WIDEST := 0.5  ## Half the width of the view at one metre, so that a wide picture does not make the locals small.
const EDGE := 1.14   ## The set's foreground hangs this much further out than in a fight, or it reads as a black border.
const EYE := Vector3(0.2, 1.5, 7.7)
const AIM := Vector3(0.2, 1.22, 0.0)
const SPOTS := [Vector3(-2.35, 0, 0.3), Vector3(0.35, 0, -0.7), Vector3(2.75, 0, 0.35)]

var region := ""
var is_picked := false
var _set: RegionSet
var _view: DioramaView


static func make(id: String, seed_value: int, wide: float, tall: float) -> RegionPoster:
	var out := RegionPoster.new()
	out.region = id
	for look: String in ["normal", "hover", "pressed", "hover_pressed", "focus"]:
		out.add_theme_stylebox_override(look, StyleBoxEmpty.new())
	out.custom_minimum_size.x = wide
	out._build(seed_value, wide, tall)
	for change: Signal in [out.mouse_entered, out.mouse_exited, out.focus_entered, out.focus_exited]:
		change.connect(out.queue_redraw)
	out.mouse_entered.connect(func() -> void: Audio.play("ui_hover"))
	return out


func picture_height() -> float:
	return _view.custom_minimum_size.y


func set_picture_height(tall: float) -> void:
	_view.custom_minimum_size.y = tall


## Names of what can be met in a region's ordinary fights.
static func locals_of(id: String) -> Array:
	var out := []
	for entry: Dictionary in Content.encounters:
		if entry.region == id and entry.pool in ["easy", "hard"]:
			for enemy: String in entry.enemies:
				if not (enemy in out):
					out.append(enemy)
	return out


func _build(seed_value: int, wide: float, tall: float) -> void:
	var info := Content.region(region)
	var story: Dictionary = Content.story.get("regions", {}).get(region, {})
	var col := UI.column(10)
	_view = _picture(seed_value)
	_view.custom_minimum_size = Vector2(wide - 40.0, tall)
	col.add_child(_view)
	var name := UI.label(str(info.get("name", region)), 46, UI.INK, "display")
	name.add_theme_constant_override("line_spacing", -10)
	while name.get_theme_font_size("font_size") > 26 and UI.font("display").get_string_size(name.text, HORIZONTAL_ALIGNMENT_LEFT, -1, name.get_theme_font_size("font_size")).x > wide - 48.0:
		name.add_theme_font_size_override("font_size", name.get_theme_font_size("font_size") - 1)
	col.add_child(name)
	col.add_child(UI.label("%s." % story.get("subtitle", ""), 23, UI.INK_SOFT, "italic"))
	col.add_child(RegionCard._rule(info, wide - 40.0))
	var names := locals_of(region).map(func(id: String) -> String: return Content.enemy(id).name)
	var words := "[b]Lives there:[/b] %s." % ", ".join(names)
	if names.is_empty():  # Behind the last door there is no map to read this on.
		words = str(story.arrive[absi(seed_value) % story.arrive.size()])
	col.add_child(UI.rich(words, 21, UI.INK, wide - 44.0))
	var pad := UI.margin(col, 20, 20)
	pad.set_anchors_preset(Control.PRESET_FULL_RECT)
	for node: Node in [pad] + pad.find_children("*", "Control", true, false):
		(node as Control).mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(pad)
	pad.minimum_size_changed.connect(func() -> void: custom_minimum_size.y = pad.get_combined_minimum_size().y)
	custom_minimum_size.y = pad.get_combined_minimum_size().y


func _picture(seed_value: int) -> DioramaView:
	var place := Node3D.new()
	_set = RegionSet.create(region)
	place.add_child(_set)
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value + hash(region)
	var crowd := locals_of(region)
	for i in mini(LOCALS, crowd.size()):
		var rig := ModelRig.create("enemies", crowd.pop_at(rng.randi() % crowd.size()), i == 0)
		rig.position = SPOTS[i]
		place.add_child(rig)
	var eye := Camera3D.new()
	eye.fov = FOV
	eye.current = true
	eye.look_at_from_position(EYE, AIM)
	var out := DioramaView.make(place, eye)
	out.resized.connect(func() -> void:
		if out.size.y > 2.0:
			var aspect := out.size.x / out.size.y
			eye.fov = minf(FOV, rad_to_deg(2.0 * atan(WIDEST / aspect)))
			_set.frame_view(EYE, AIM, eye.fov, aspect * EDGE))
	return out


func set_picked(on: bool) -> void:
	is_picked = on
	queue_redraw()


func _draw() -> void:
	var box := Rect2(Vector2.ZERO, size)
	draw_rect(Rect2(Vector2(12, 14), size), Color(0.03, 0.03, 0.02, 0.5))
	if is_picked or is_hovered() or (has_focus() and Controls.uses_keys):
		draw_rect(box.grow(12.0), UI.INK)
		draw_rect(box.grow(9.0), UI.ORANGE if is_picked else UI.PUTTY)
		draw_rect(box.grow(2.0), UI.INK)
	draw_rect(box, UI.PAPER)
	draw_rect(box, UI.INK, false, 3.0)
	for x: float in [size.x * 0.12, size.x * 0.88]:
		draw_set_transform(Vector2(x, 0), -0.05 if x < size.x * 0.5 else 0.04)
		draw_rect(Rect2(-52, -19, 104, 32), Color("#E3D3A0", 0.88))
		draw_set_transform(Vector2.ZERO)
