class_name StickyNote
extends Button
## A note in the operator's handwriting. It changes with progress. Click it for another one.

const NOTE := Vector2(278, 246)
const YELLOW := Color("#E3C25E")

var _text: RichTextLabel
var _turned := 0


static func make() -> StickyNote:
	var note := StickyNote.new()
	note._build()
	return note


func _build() -> void:
	custom_minimum_size = NOTE
	size = NOTE
	pivot_offset = Vector2(NOTE.x * 0.5, 10)
	rotation_degrees = 2.4
	for state: String in ["normal", "hover", "pressed", "focus"]:
		add_theme_stylebox_override(state, StyleBoxEmpty.new())
	_text = UI.rich(DeskText.sticky(), 24, UI.INK, NOTE.x - 44)
	_text.add_theme_font_override("normal_font", UI.font("italic"))
	_text.position = Vector2(24, 42)
	_text.size.x = NOTE.x - 44
	add_child(_text)
	pressed.connect(_on_pressed)
	for changed: Signal in [mouse_entered, mouse_exited, focus_entered, focus_exited]:
		changed.connect(queue_redraw)


func _on_pressed() -> void:
	_turned += 1
	Audio.play("card_draw", 0.8)
	_text.text = DeskText.sticky() if _turned % 2 == 0 else DeskText.after_run()
	if Settings.val("reduce_motion"):
		return
	var tween := create_tween()
	tween.tween_property(self, "rotation_degrees", -3.0, 0.07)
	tween.tween_property(self, "rotation_degrees", 2.4, 0.16)


func _draw() -> void:
	var lift := 9.0 if is_hovered() or has_focus() else 5.0
	draw_colored_polygon(PackedVector2Array([Vector2(lift, 8), Vector2(NOTE.x + lift, 8), Vector2(NOTE.x + lift - 2, NOTE.y + lift), Vector2(lift + 4, NOTE.y + lift * 1.6)]), Color(0.03, 0.025, 0.02, 0.45))
	var fold := 34.0
	draw_colored_polygon(PackedVector2Array([Vector2.ZERO, Vector2(NOTE.x, 0), Vector2(NOTE.x, NOTE.y - fold), Vector2(NOTE.x - fold, NOTE.y), Vector2(0, NOTE.y)]), YELLOW)
	draw_colored_polygon(PackedVector2Array([Vector2(NOTE.x, NOTE.y - fold), Vector2(NOTE.x - fold, NOTE.y), Vector2(NOTE.x - fold + 3, NOTE.y - fold + 3)]), YELLOW.darkened(0.2))
	draw_rect(Rect2(0, 0, NOTE.x, 28), YELLOW.darkened(0.08))
	if has_focus():
		draw_style_box(BevelBox.make(BevelBox.Look.FOCUS, YELLOW), Rect2(Vector2.ZERO, NOTE))
