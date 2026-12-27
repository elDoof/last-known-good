class_name MapView
extends RefCounted
## The network map as a window, to look at from anywhere during a run. Nothing can be chosen in it.

const BOARD := Vector2(1210, 800)
const SIDE := 330.0

static var _open: OsWindow


## Opens the window, or closes it when it is already open, so the map key works both ways.
static func open_window() -> void:
	if is_instance_valid(_open) and _open.is_inside_tree():
		_open.close_window()
		return
	var run := Game.run
	if run == null or not run.map.has("rows"):
		return
	var win := OsWindow.make("NETWORK MAP", Vector2.ZERO, "ui/node_event")
	_open = win
	var row := UI.row(18)
	win.body.add_child(row)
	var well := UI.panel("sunken")
	var frame := Control.new()
	frame.custom_minimum_size = BOARD
	frame.clip_contents = true
	frame.add_child(MapDesk.make(run.region))
	var board := MapBoard.make(run, false)
	board.set_anchors_preset(Control.PRESET_FULL_RECT)
	frame.add_child(board)
	well.add_child(frame)
	row.add_child(well)
	var side := UI.column(14)
	side.custom_minimum_size.x = SIDE
	row.add_child(side)
	side.add_child(RegionCard.make(run, SIDE, false))
	var legend := MapLegend.make(run)
	legend.pointed.connect(board.highlight)
	var key := UI.panel("paper")
	key.add_child(legend)
	side.add_child(key)
	var gap := UI.spacer()
	gap.size_flags_vertical = Control.SIZE_EXPAND_FILL
	side.add_child(gap)
	var close := UI.button("Back", win.close_window, "primary")
	side.add_child(close)
	win.open_modal()
	close.grab_focus.call_deferred()
	board.settle.call_deferred()  # The window tried its first control, and with keys the board has followed that.
