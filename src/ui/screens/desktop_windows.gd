class_name DesktopWindows
extends Control
## Window manager for the desktop: places, stacks, minimises and closes OsWindows.

signal changed

const FIRST := Vector2(0.34, 0.07)
const CASCADE := Vector2(38, 34)
const MARGIN := 18.0

var _open := {}  ## Program id: OsWindow, oldest first.
var _placed := 0


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func ids() -> Array:
	return _open.keys()


func has(id: String) -> bool:
	return _open.has(id)


func window_of(id: String) -> OsWindow:
	return _open.get(id)


## The visible window in front, or null.
func top() -> OsWindow:
	for i in range(get_child_count() - 1, -1, -1):
		var win := get_child(i) as OsWindow
		if win != null and win.visible and not win.is_queued_for_deletion():
			return win
	return null


func top_id() -> String:
	var front := top()
	for id: String in _open:
		if _open[id] == front and front != null:
			return id
	return ""


## Adds a window, or brings the one that is already open to the front.
func add(win: OsWindow, id: String) -> OsWindow:
	if _open.has(id):
		win.free()
		raise(id)
		return _open[id]
	_open[id] = win
	add_child(win)
	_add_minimise(win, id)
	win.closed.connect(_on_closed.bind(id))
	win.reset_size()
	_place(win)
	Audio.play("ui_open")
	UI.snap_in.call_deferred(win)
	raise(id)
	return win


func _add_minimise(win: OsWindow, id: String) -> void:
	var row := win.title_label.get_parent() as HBoxContainer
	var button := Apps.box_button("ui/win_min", minimise.bind(id))
	row.add_child(button)
	row.move_child(button, row.get_child_count() - 2)


func _place(win: OsWindow) -> void:
	var room := size - win.size
	var at := size * FIRST + CASCADE * (_placed % 5)
	_placed += 1
	win.position = at.clamp(Vector2.ONE * MARGIN, (room - Vector2.ONE * MARGIN).max(Vector2.ONE * MARGIN))


func raise(id: String) -> void:
	var win: OsWindow = _open[id]
	win.show()
	move_child(win, -1)
	focus_top()
	win._focus_first.call_deferred()


func minimise(id: String) -> void:
	(_open[id] as OsWindow).hide()
	Audio.play("ui_close")
	focus_top()


## What a taskbar button does.
func toggle(id: String) -> void:
	if top_id() == id:
		minimise(id)
	else:
		Audio.play("ui_open")
		raise(id)


## Closes the front window. False when there was none.
func close_top() -> bool:
	var front := top()
	if front == null:
		return false
	front.close_window()
	return true


func _on_closed(id: String) -> void:
	_open.erase(id)
	focus_top.call_deferred()


## Only the front window takes part in keyboard and controller movement.
func focus_top() -> void:
	var front := top()
	for child: Node in get_children():
		if child is OsWindow:
			child.focus_behavior_recursive = Control.FOCUS_BEHAVIOR_INHERITED if child == front else Control.FOCUS_BEHAVIOR_DISABLED
			child.modulate = Color.WHITE if child == front else Color(0.87, 0.86, 0.84)
	changed.emit()


## Clicking anywhere on a window brings it forward before the click lands.
func _input(event: InputEvent) -> void:
	if not (event is InputEventMouseButton and event.pressed):
		return
	for i in range(get_child_count() - 1, -1, -1):
		var win := get_child(i) as OsWindow
		if win == null or not win.visible or not win.get_global_rect().has_point(event.position):
			continue
		if win != top():
			move_child(win, -1)
			focus_top()
		return
