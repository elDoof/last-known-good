class_name CassetteDeck
extends HBoxContainer
## A tape behind a window, its reels turning, a counter, and a play button that does what it says.

const CASE := Vector2(330, 188)

var label := ""
var note := ""    ## Written small on the label.
var source := ""  ## Who recorded it.
var playing := true
var _turned := 0.0
var _tape: Control
var _wave: Control
var _counter: Label
var _button: Button


func _ready() -> void:
	add_theme_constant_override("separation", 20)
	_tape = Control.new()
	_tape.custom_minimum_size = CASE
	_tape.draw.connect(_draw_tape)
	add_child(_tape)
	var col := UI.column(10)
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	add_child(col)
	var row := UI.row(12)
	_button = UI.button("Stop", _toggle, "dark")
	_button.custom_minimum_size.x = 110
	row.add_child(_button)
	var glass := UI.panel("glass")
	_counter = UI.label("000", 33, UI.AMBER, "mono")
	glass.add_child(_counter)
	row.add_child(glass)
	var from := UI.label(source, 22, UI.INK_SOFT, "italic")
	from.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(from)
	col.add_child(row)
	var well := UI.panel("glass")
	well.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_wave = Control.new()
	_wave.custom_minimum_size = Vector2(300, 60)
	_wave.draw.connect(_draw_wave)
	well.add_child(_wave)
	col.add_child(well)


func _toggle() -> void:
	playing = not playing
	_button.text = "Stop" if playing else "Play"
	Audio.play("install" if playing else "task_end")


func _process(delta: float) -> void:
	if playing and not Settings.val("reduce_motion"):
		_turned += delta
		_counter.text = "%03d" % (int(_turned * 2.0) % 1000)
		_tape.queue_redraw()
		_wave.queue_redraw()


func _draw_tape() -> void:
	var box := Rect2(Vector2.ZERO, CASE)
	_tape.draw_rect(Rect2(Vector2(5, 5), CASE), Color(0.05, 0.04, 0.03, 0.4))
	_tape.draw_rect(box, UI.INK)
	_tape.draw_rect(box.grow(-3), UI.GRAPHITE)
	for corner: Vector2 in [Vector2(12, 12), Vector2(CASE.x - 12, 12), Vector2(12, CASE.y - 12), Vector2(CASE.x - 12, CASE.y - 12)]:
		_tape.draw_circle(corner, 4, UI.INK)
	var paper := Rect2(22, 18, CASE.x - 44, 112)
	_tape.draw_rect(paper, UI.PAPER)
	_tape.draw_rect(Rect2(22, 100, CASE.x - 44, 12), UI.ORANGE)
	_tape.draw_rect(Rect2(22, 116, CASE.x - 44, 5), UI.OXBLOOD)
	_tape.draw_string(UI.font("bold"), Vector2(34, 44), label, HORIZONTAL_ALIGNMENT_LEFT, CASE.x - 70, 22, UI.INK)
	_tape.draw_string(UI.font("italic"), Vector2(34, 0) + Vector2(0, 62), note, HORIZONTAL_ALIGNMENT_LEFT, CASE.x - 70, 17, UI.INK_SOFT)
	var window := Rect2(78, 68, CASE.x - 156, 54)
	_tape.draw_rect(window.grow(3), UI.INK)
	_tape.draw_rect(window, Color("#3B322A"))
	for side in 2:
		var at := Vector2(window.position.x + (28 if side == 0 else window.size.x - 28), window.get_center().y)
		_tape.draw_circle(at, 25.0 if side == 0 else 19.0, Color("#241C16"))
		_tape.draw_circle(at, 14, UI.PUTTY_LIGHT)
		for tooth in 6:
			var a := _turned * 2.2 + TAU * tooth / 6.0
			_tape.draw_line(at + Vector2.from_angle(a) * 6.0, at + Vector2.from_angle(a) * 13.0, UI.INK, 3.0)
		_tape.draw_circle(at, 5, UI.INK)
	_tape.draw_colored_polygon(PackedVector2Array([Vector2(66, CASE.y - 3), Vector2(82, CASE.y - 38), Vector2(CASE.x - 82, CASE.y - 38), Vector2(CASE.x - 66, CASE.y - 3)]), Color("#26272A"))


func _draw_wave() -> void:
	var count := int(_wave.size.x / 7.0)
	var middle := _wave.size.y * 0.5
	for i in count:
		var t := i * 0.37 + floorf(_turned * 11.0) * 0.37
		var loud := absf(sin(t * 1.7) * sin(t * 0.43 + 1.0)) * (0.35 + 0.65 * absf(sin(t * 0.11)))
		var tall := maxf(2.0, loud * middle * 0.95)
		_wave.draw_rect(Rect2(i * 7.0, middle - tall, 4.0, tall * 2.0), UI.AMBER if i > count - 4 else Color(UI.AMBER, 0.55))
