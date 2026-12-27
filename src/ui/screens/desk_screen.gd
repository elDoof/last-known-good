class_name DeskScreen
extends SubViewport
## What the picture tube on the desk shows. Drawn in 2D and used as a texture in the 3D scene.

const RESOLUTION := Vector2i(640, 480)
const LEFT := 40.0

var lines: Array = []      ## [text, brightness 0-1]
var prompt := "Are you still there? [Y/N]"
var reply := ""
var power := 1.0
var _page: Control
var _time := 0.0


static func create() -> DeskScreen:
	var out := DeskScreen.new()
	out.size = RESOLUTION
	out.disable_3d = true
	out.gui_disable_input = true
	out.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	out._page = Control.new()
	out._page.set_anchors_preset(Control.PRESET_FULL_RECT)
	out._page.draw.connect(out._draw_page)
	out.add_child(out._page)
	out.show_session()
	return out


## The night desk console, as the story leaves it.
func show_session() -> void:
	lines = [["LKG/OS 4.11            NIGHT DESK", 0.75], ["", 0.0], ["SESSION  USER  STATUS     IDLE", 0.5], ["0        diag  logged in  never", 0.75], ["", 0.0],
		["Records held   6,314,202,117", 0.5], ["Waiting for    operator", 0.5], ["", 0.0]]


func _process(delta: float) -> void:
	_time += delta
	_page.queue_redraw()


func _draw_page() -> void:
	_page.draw_rect(Rect2(Vector2.ZERO, _page.size), Color("#15120C"))
	if power < 0.05:
		return
	var font := UI.font("mono")
	var y := 62.0
	for line: Array in lines:
		_page.draw_string(font, Vector2(LEFT, y), line[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Color(UI.AMBER, line[1] * power))
		y += 30.0
	_draw_prompt(font, y + 26.0)
	for row in range(0, RESOLUTION.y, 3):
		_page.draw_rect(Rect2(0, row, RESOLUTION.x, 1), Color(0, 0, 0, 0.34))
	var roll := fmod(_time * 46.0, RESOLUTION.y + 160.0) - 80.0
	_page.draw_rect(Rect2(0, roll, RESOLUTION.x, 60), Color(1, 0.8, 0.4, 0.02))


func _draw_prompt(font: Font, y: float) -> void:
	if prompt == "":
		return
	const SIZE := 33
	var text := prompt + " " + reply
	var wide := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, SIZE).x
	_page.draw_string(font, Vector2(LEFT, y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, SIZE, Color(1.0, 0.82, 0.5, power))
	if fmod(_time, 1.1) < 0.6:
		_page.draw_rect(Rect2(LEFT + wide + 2, y - 26, 18, 31), Color(1.0, 0.82, 0.5, power))
