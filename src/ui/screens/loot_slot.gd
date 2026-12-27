class_name LootSlot
extends Button
## One compartment of the loot tray. Holds a thing you can take, then the gap it left.

const HOLE := Color("#171815")
const HOLE_LIT := Color("#24251F")
const GONE := 0.62

var picture: TextureRect
var is_done := false
var _title: Label
var _body: RichTextLabel
var _note: Label
var _content: MarginContainer
var _is_held := false


## `options`: size (icon), width (of the text), note (small line above the title).
static func make(icon: String, title: String, body: String, on_take: Callable, options := {}) -> LootSlot:
	var out := LootSlot.new()
	for look: Array in [["normal", HOLE], ["hover", HOLE_LIT], ["pressed", HOLE_LIT], ["hover_pressed", HOLE_LIT], ["disabled", HOLE]]:
		out.add_theme_stylebox_override(look[0], BevelBox.make(BevelBox.Look.SUNKEN, look[1], 4.0, Vector2(14, 10)))
	out._build(icon, title, body, options)
	out.mouse_entered.connect(func() -> void:
		if not out.is_done:
			Audio.play("ui_hover"))
	out.pressed.connect(on_take)
	return out


func _build(icon: String, title: String, body: String, options: Dictionary) -> void:
	var row := UI.row(16)
	picture = UI.icon_rect(icon, float(options.get("size", 72)))
	picture.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(picture)
	var col := UI.column(0)
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	col.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_title = UI.label(title, 26, UI.PUTTY_LIGHT, "bold")
	_title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	col.add_child(_title)
	_body = UI.rich(body, 21, UI.PUTTY, float(options.get("width", 220)))
	_body.visible = body != ""
	col.add_child(_body)
	_note = UI.label("", 21, UI.PUTTY_DARK, "italic")
	_note.visible = false
	col.add_child(_note)
	row.add_child(col)
	_content = UI.margin(row, 18, 12)
	_content.set_anchors_preset(Control.PRESET_FULL_RECT)
	for node: Node in [_content, row, col, picture, _title, _body, _note]:
		(node as Control).mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_content)
	_content.minimum_size_changed.connect(_grow)
	_grow()


func _grow() -> void:
	if not _is_held:
		custom_minimum_size.y = _content.get_combined_minimum_size().y


## Keeps the height as it is now, so that nothing moves under the pointer while the tray is being emptied.
func hold_height() -> void:
	_is_held = false
	_grow()
	_is_held = true


## Empties the compartment. `note` says where the thing went, in the place of what it did.
func finish(note: String, left_behind := false) -> void:
	is_done = true
	disabled = true
	focus_mode = Control.FOCUS_NONE
	picture.modulate = Color(1, 1, 1, 0.22) if left_behind else Color(0, 0, 0, GONE)
	_title.add_theme_color_override("font_color", UI.PUTTY_DARK)
	_body.visible = false
	_note.text = note
	_note.visible = true


func _draw() -> void:
	if not is_done and (is_hovered() or (has_focus() and Controls.uses_keys)):
		draw_rect(Rect2(Vector2.ZERO, size).grow(-1.0), UI.ORANGE, false, 4.0)
