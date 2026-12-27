class_name PartIcon
extends TextureRect
## One piece of hardware in the top bar. A part that acts every third time or so shows how far it has counted.

const SIZE := 44.0
const PULSE := 1.35  ## How large it gets for a moment when it does something.

var _every := 0  ## What it counts to. 0 for parts that do not count.
var _count: Label


static func make(id: String) -> PartIcon:
	var def := Content.hardware(id)
	var icon := PartIcon.new()
	icon.texture = UI.icon("hardware/" + id)
	icon.custom_minimum_size = Vector2(SIZE, SIZE)
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	icon.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	icon.mouse_filter = Control.MOUSE_FILTER_PASS
	for trigger: Dictionary in def.triggers:
		icon._every = maxi(icon._every, int(trigger.get("every", 0)))
	if icon._every > 0:
		icon._add_count()
	FocusRing.attach(icon)
	Tips.attach(icon, icon._explain.bind(def))
	return icon


func _add_count() -> void:
	_count = UI.label("0", 18, UI.AMBER, "mono")
	_count.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_count.custom_minimum_size.x = 18
	_count.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	_count.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_count.grow_vertical = Control.GROW_DIRECTION_BEGIN
	add_child(_count)
	show_count(0)


func show_count(count: int) -> void:
	if _count == null:
		return
	_count.text = str(count)
	var is_next := count == _every - 1  # The next time counts.
	_count.add_theme_color_override("font_color", UI.INK if is_next else UI.AMBER)
	_count.add_theme_stylebox_override("normal", BevelBox.make(BevelBox.Look.FLAT, UI.AMBER if is_next else UI.GRAPHITE, 0.0, Vector2(3, 0)))


## Nothing for parts that do not count.
func count_text() -> String:
	return "" if _count == null else _count.text


func _explain(def: HardwareDef) -> Array:
	var body := CardText.describe_hardware(def)
	if _count != null:
		body += "\nCounted so far: [b]%s of %d[/b]" % [_count.text, _every]
	return [{"title": def.name, "body": body, "flavor": def.flavor, "color": UI.RARITY_COLORS.get(def.rarity, UI.INK).darkened(0.35)}]


## It did something.
func pulse() -> void:
	show_count(0)
	pivot_offset = size * 0.5
	modulate = Color(1.8, 1.5, 1.0)
	var tween := create_tween()
	tween.tween_property(self, "scale", Vector2(PULSE, PULSE), 0.07)
	tween.tween_property(self, "scale", Vector2.ONE, 0.18)
	tween.parallel().tween_property(self, "modulate", Color.WHITE, 0.3)
