class_name StopScreen
extends RunScreen
## Base for the stops where nobody fights: the stall, the maintenance bay and the hardware cache. Hardware has its
## say on arrival exactly once, also when the game was closed in the middle of a question.

var _is_leaving := false


## Fires a hardware event for this stop, or continues what a reload interrupted. True when something was waiting.
func arrive(event: String) -> bool:
	if ops.has_todo():
		ops.resume(settled)
		return true
	if event == "" or run.screen.get("fired", false):
		return false
	run.screen["fired"] = true
	ops.fire(event, settled)
	return false


## Called with the notes of everything hardware did. Screens override it to show the new state as well.
func settled(notes: Array) -> void:
	toast_notes(notes)


## Back to the map, once.
func go_on() -> void:
	if _is_leaving:
		return
	_is_leaving = true
	Game.leave_node()


## True while a window lies over the screen, so that shortcuts do not reach through it.
static func is_covered() -> bool:
	return OsWindow.any_open()


## The button "next" and the B button lead to. Null when there is none.
func way_out() -> Control:
	return null


func _unhandled_input(event: InputEvent) -> void:
	if is_covered() or _is_leaving:
		return
	var out := way_out()
	if out == null:
		return
	if event.is_action_pressed("end_turn"):
		get_viewport().set_input_as_handled()
		if out is Button and not (out as Button).disabled:
			(out as Button).pressed.emit()
	elif event is InputEventJoypadButton and event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		out.grab_focus()
