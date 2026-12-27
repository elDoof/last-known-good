class_name Tips
extends Control
## Tooltips. Main owns the only instance. Controls register with Tips.attach(), which covers mouse and controller focus.

const WIDTH := 340.0
const GAP := 14.0

var _box: VBoxContainer
var _owner: Control


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)
	_box = UI.column(6)
	_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_box)
	visible = false


## `entries` is an Array of {title, body, icon} or a Callable returning one (evaluated on each show).
static func attach(control: Control, entries: Variant) -> void:
	var open := func() -> void:
		if Game.main != null and control.is_inside_tree():
			Game.main.tips.open(control, entries.call() if entries is Callable else entries)
	var close := func() -> void:
		if Game.main != null:
			Game.main.tips.close(control)
	control.mouse_entered.connect(open)
	control.focus_entered.connect(func() -> void:
		if not Controls.last_was_mouse:  # A click selects too, and so does a window that closes.
			open.call())
	control.mouse_exited.connect(close)
	control.focus_exited.connect(close)
	control.tree_exiting.connect(close)
	if control.mouse_filter == Control.MOUSE_FILTER_IGNORE:
		control.mouse_filter = Control.MOUSE_FILTER_PASS


static func simple(title: String, body: String, icon := "") -> Array:
	return [{"title": title, "body": body, "icon": icon}]


func open(control: Control, entries: Array, anchor := Rect2()) -> void:
	UI.clear(_box)
	if entries.is_empty() or not Settings.val("screen_tips"):
		visible = false
		return
	_owner = control
	for entry: Dictionary in entries.slice(0, 6):
		_box.add_child(_panel(entry))
	visible = true
	_box.reset_size()
	_place.call_deferred(anchor if anchor.has_area() else control.get_global_rect())


func close(control: Control) -> void:
	if control == _owner:
		clear()


func clear() -> void:
	visible = false
	_owner = null


func _panel(entry: Dictionary) -> PanelContainer:
	var panel := UI.panel("tip")
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.custom_minimum_size.x = WIDTH
	var col := UI.column(4)
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if str(entry.get("title", "")) != "":
		var head := UI.row(8)
		head.mouse_filter = Control.MOUSE_FILTER_IGNORE
		if str(entry.get("icon", "")) != "":
			head.add_child(UI.icon_rect(entry.icon, 26))
		head.add_child(UI.label(entry.title, 21, entry.get("color", UI.INK), "bold"))
		col.add_child(head)
	if str(entry.get("body", "")) != "":
		col.add_child(UI.rich(entry.body, 19, UI.INK, WIDTH - 32))
	if str(entry.get("flavor", "")) != "":
		col.add_child(UI.rich("[i]%s[/i]" % entry.flavor, 18, UI.INK_SOFT, WIDTH - 32))
	panel.add_child(col)
	return panel


## Beside the anchor if there is room, otherwise above or below, always on screen.
func _place(anchor: Rect2) -> void:
	var view := get_viewport_rect().size
	var box := _box.get_combined_minimum_size()
	var pos := Vector2(anchor.end.x + GAP, anchor.position.y)
	if pos.x + box.x > view.x - 8:
		pos.x = anchor.position.x - box.x - GAP
	if pos.x < 8:
		pos.x = clampf(anchor.get_center().x - box.x * 0.5, 8, maxf(8, view.x - box.x - 8))
		pos.y = anchor.position.y - box.y - GAP
		if pos.y < 8:
			pos.y = anchor.end.y + GAP
	pos.y = clampf(pos.y, 8, maxf(8, view.y - box.y - 8))
	_box.position = pos
