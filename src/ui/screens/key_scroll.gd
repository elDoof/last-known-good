class_name KeyScroll
extends ScrollContainer
## A scroll area that also works without a mouse. The right stick moves it while its window is in front.
## Text without buttons in it sets `is_reading`: the area then takes focus itself, and the arrow keys scroll it to its end
## before they move on.

const STEP := 64
const STICK_SPEED := 1400.0
const DEAD_ZONE := 0.25

var is_reading := false: set = _set_reading
var _frame := BevelBox.make(BevelBox.Look.FOCUS, UI.PAPER)


func _init() -> void:
	horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	follow_focus = true


func _ready() -> void:
	var panel := get_parent() as Control
	if panel == null:
		return
	panel.draw.connect(_draw_frame.bind(panel))
	for change: Signal in [focus_entered, focus_exited]:
		change.connect(panel.queue_redraw)


## The focus frame goes round the panel, because a scroll area cuts off whatever is drawn outside itself.
func _draw_frame(panel: Control) -> void:
	if is_reading and has_focus(true):
		_frame.draw(panel.get_canvas_item(), Rect2(Vector2.ZERO, panel.size))


func _set_reading(on: bool) -> void:
	is_reading = on
	focus_mode = Control.FOCUS_ALL if on else Control.FOCUS_NONE


func _gui_input(event: InputEvent) -> void:
	for pair: Array in [["ui_down", STEP], ["ui_up", -STEP], ["ui_page_down", size.y * 0.9], ["ui_page_up", -size.y * 0.9]]:
		if event.is_action_pressed(pair[0], true) and _move(pair[1]):
			accept_event()


## False at the end of the text, so that the same key then leaves the area.
func _move(by: float) -> bool:
	var before := scroll_vertical
	scroll_vertical += int(by)
	return scroll_vertical != before


func _process(delta: float) -> void:
	if get_focus_mode_with_override() == Control.FOCUS_NONE and not _holds_focus():
		return
	for pad in Input.get_connected_joypads():
		var push := Input.get_joy_axis(pad, JOY_AXIS_RIGHT_Y)
		if absf(push) > DEAD_ZONE and is_visible_in_tree():
			_move(push * STICK_SPEED * delta)


func _holds_focus() -> bool:
	var owner := get_viewport().gui_get_focus_owner()
	return owner != null and is_ancestor_of(owner)
