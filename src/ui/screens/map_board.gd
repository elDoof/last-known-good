class_name MapBoard
extends Control
## A region's network map: the sheet, its wires and stops, the boss at the top and where you are.
## Scrolls by wheel, drag, trackpad, stick and page keys. Shared by the map screen and the read-only window.

signal chosen(id: String)

const BOTTOM_GAP := 30.0
const WHEEL := 170.0
const STICK_SPEED := 1700.0
const STICK_DEAD := 0.25
const EASE := 13.0
const HERE_AT := 0.70  ## How far down the view your own stop rests.
const COMFORT := Vector2(0.28, 0.84)  ## The part of the height that counts as well in view.
const PULSE_SECONDS := 0.36
const PULSE_FAST := 0.10
const ARRIVE_SECONDS := 0.95

var run: RunState
var region := ""
var can_travel := true
var top_gap := 24.0  ## Room kept free above the sheet when scrolled right up.
var _sheet: Control
var _wires: MapWires
var _nodes := {}  ## id: MapNode
var _boss: BossPlate
var _marker: Control
var _scroll := 0.0
var _goal := 0.0
var _dragging := false
var _ahead := {}
var _steps := {}  ## "from>to" of every wire already travelled.
var _arrival: Tween


static func make(for_run: RunState, travel := true) -> MapBoard:
	var out := MapBoard.new()
	out.run = for_run
	out.region = for_run.region if MapLayout.STYLES.has(for_run.region) else "mainframe"
	out.can_travel = travel
	out.clip_contents = not travel
	out._build()
	return out


func _build() -> void:
	_sheet = Control.new()
	_sheet.size = Vector2(MapLayout.WIDTH, MapLayout.height())
	_sheet.mouse_filter = Control.MOUSE_FILTER_PASS
	add_child(_sheet)
	var points := PackedVector2Array()
	for row: Array in run.map.rows:
		for data: Dictionary in row:
			points.append(MapLayout.point(run.map, data.id))
	_sheet.add_child(MapSheet.make(region, points))
	_wires = MapWires.make(region)
	_wires.wires = MapLayout.wires(run.map, region)
	_sheet.add_child(_wires)
	_boss = BossPlate.make(run, region)
	_boss.position = MapLayout.point(run.map, MapGen.BOSS_ID) - Vector2(BossPlate.SIZE.x * 0.5, BossPlate.SIZE.y * 0.5 - 6.0)
	_register(_boss, MapGen.BOSS_ID, "boss")
	for row: Array in run.map.rows:
		for data: Dictionary in row:
			var stop := MapNode.make(data, region)
			stop.position = MapLayout.point(run.map, data.id) - stop.size * 0.5
			_nodes[data.id] = stop
			_register(stop, data.id, data.type)
	_marker = _make_marker()
	_sheet.add_child(_marker)
	refresh()
	resized.connect(settle)


func _register(stop: Button, id: String, type: String) -> void:
	stop.pressed.connect(_press.bind(id))
	stop.mouse_entered.connect(preview.bind(id))
	stop.mouse_exited.connect(preview.bind(""))
	stop.focus_entered.connect(func() -> void:
		if Controls.uses_keys:  # A stop that moves away under the mouse does not get its click.
			_show(id)
			preview(id))
	stop.focus_exited.connect(preview.bind(""))
	Tips.attach(stop, _tip.bind(id, type))
	_sheet.add_child(stop)


func _tip(id: String, type: String) -> Array:
	var out := MapLegend.tip(run, type)
	if type == "boss" and _boss.enemy != null:
		out[0].title = _boss.printed_name()
		if _boss.is_wrong:
			out[0].body = "This entry has changed since the map was printed. Your deck holds %d corrupted cards, and something has noticed." % run.corrupted_count()
			return out
	var state: MapNode.State = _state_of(id)
	if state == MapNode.State.DONE:
		out[0].body = "You have been here."
	elif state == MapNode.State.HERE:
		out[0].body = "You are here."
	elif state == MapNode.State.DEAD:
		out[0].body += "\n[i]No route left from where you are.[/i]"
	return out


# --- State ------------------------------------------------------------------------------------------

## Reads where the run is and updates every wire and stop.
func refresh() -> void:
	_ahead = MapLayout.ahead(run.map, run.node)
	_steps = {}
	var from := MapLayout.START
	for id: String in run.visited:
		_steps["%s>%s" % [from, id]] = true
		from = id
	for id: String in _nodes:
		(_nodes[id] as MapNode).set_state(_state_of(id))
	_boss.set_state(_state_of(MapGen.BOSS_ID))
	preview("")
	_place_marker()
	_link_focus()


func _state_of(id: String) -> MapNode.State:
	if id == run.node:
		return MapNode.State.HERE
	if id in run.visited:
		return MapNode.State.DONE
	if id in run.reachable() and can_travel:
		return MapNode.State.OPEN
	return MapNode.State.AHEAD if _ahead.has(id) else MapNode.State.DEAD


## Shows every route through a stop: how to get there from here, and what is left after it. "" shows none.
func preview(id: String) -> void:
	var route := {}
	if id != "" and _ahead.has(id) and id != run.node:
		route = MapLayout.ahead(run.map, id).merged(_ways_to(id))
	for wire: Dictionary in _wires.wires:
		wire["state"] = _wire_state(wire, route)
	_wires.queue_redraw()
	for other: String in _nodes:
		var stop: MapNode = _nodes[other]
		stop.lit = route.has(other)
		var keeps: bool = route.is_empty() or stop.lit or stop.state in [MapNode.State.HERE, MapNode.State.DONE]
		stop.modulate.a = 1.0 if keeps else 0.4


## Shows only stops of one kind. "" shows all.
func highlight(type: String) -> void:
	for id: String in _nodes:
		var stop: MapNode = _nodes[id]
		stop.lit = type != "" and stop.node.type == type
		stop.modulate.a = 1.0 if type == "" or stop.lit else 0.22


func _wire_state(wire: Dictionary, route: Dictionary) -> MapWires.State:
	var from: String = wire.from
	if _steps.has("%s>%s" % [from, wire.to]):
		return MapWires.State.DONE
	if not route.is_empty():
		return MapWires.State.ROUTE if route.has(from) and route.has(wire.to) else MapWires.State.DEAD
	if from == _here():
		return MapWires.State.LIVE
	return MapWires.State.IDLE if _ahead.has(from) else MapWires.State.DEAD


## Stops between here and `id` that lead to it.
func _ways_to(id: String) -> Dictionary:
	var out := {id: true}
	var rows: Array = run.map.rows
	for i in range(rows.size() - 1, -1, -1):
		for data: Dictionary in rows[i]:
			if _ahead.has(data.id) and (data.next as Array).any(func(to: String) -> bool: return out.has(to)):
				out[data.id] = true
	if run.node == "" and rows[0].any(func(data: Dictionary) -> bool: return out.has(data.id)):
		out[MapLayout.START] = true
	return out


func _here() -> String:
	return run.node if run.node != "" else MapLayout.START


# --- The marker -------------------------------------------------------------------------------------

## A name tag that hangs under the stop you are at.
func _make_marker() -> Control:
	var out := Control.new()
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var text := str(Content.character(run.character).name)
	var wide := UI.font("mono").get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x + 28.0
	out.draw.connect(func() -> void:
		var plate := Rect2(-wide * 0.5, 14, wide, 34)
		out.draw_rect(Rect2(plate.position + Vector2(4, 6), plate.size), Color(0, 0, 0, 0.35))
		out.draw_colored_polygon(PackedVector2Array([Vector2(0, -4), Vector2(17, 15), Vector2(-17, 15)]), UI.INK)
		out.draw_rect(plate.grow(3), UI.INK)
		out.draw_rect(plate, UI.ORANGE)
		out.draw_colored_polygon(PackedVector2Array([Vector2(0, 2), Vector2(12, 15), Vector2(-12, 15)]), UI.ORANGE)
		out.draw_string(UI.font("mono"), Vector2(-wide * 0.5 + 14, 39), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, UI.INK))
	return out


func _place_marker() -> void:
	var drop := 62.0 if run.node != "" else 26.0
	_marker.position = MapLayout.point(run.map, run.node) + Vector2(0, drop)


# --- Travel -----------------------------------------------------------------------------------------

func _press(id: String) -> void:
	if not can_travel:
		return
	if not _is_in_view(id):  # With keys, the focus can be on a stop that nobody has seen yet.
		_end_arrival()
		_show(id)
	elif id in run.reachable():
		chosen.emit(id)
	else:
		Audio.play("ui_error")


## Runs the pulse along the cable, then calls `then`.
func travel(id: String, then: Callable) -> void:
	_end_arrival()
	Audio.play("map_travel")
	var seconds := PULSE_FAST if Settings.val("fast_travel") else Settings.time(PULSE_SECONDS)
	if Settings.val("reduce_motion"):
		seconds = 0.0
	_wires.pulse_path = MapLayout.path(run.map, region, _here(), id)
	var tween := create_tween()
	tween.tween_method(func(t: float) -> void:
		_wires.pulse = t
		_wires.queue_redraw(), 0.0, 1.0, maxf(seconds, 0.01)).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tween.tween_callback(func() -> void:
		var stop: Control = _nodes.get(id, _boss)
		RunScreen.bump(stop, 0.2)
		Audio.play("map_select"))
	tween.tween_interval(seconds * 0.3)
	tween.tween_callback(then)


# --- Scrolling --------------------------------------------------------------------------------------

func _limits() -> Vector2:
	var low := size.y - _sheet.size.y - BOTTOM_GAP
	return Vector2(minf(low, top_gap), top_gap)


func _aim(value: float) -> void:
	var limits := _limits()
	_goal = clampf(value, limits.x, limits.y)


func _rest_position() -> float:
	return size.y * HERE_AT - MapLayout.point(run.map, run.node).y


## Goes straight to where you are.
func settle() -> void:
	_aim(_rest_position())
	if _arrival == null:
		_scroll = _goal
	_apply()


## A look at who is waiting, then down to where you came in. Any input cuts it short.
func arrive() -> void:
	if Settings.val("reduce_motion") or Settings.val("fast_travel"):
		return
	_scroll = _limits().y
	_apply()
	_arrival = create_tween()
	_arrival.tween_interval(Settings.time(0.45))
	_arrival.tween_method(func(t: float) -> void:
		_scroll = lerpf(_limits().y, _goal, t)
		_apply(), 0.0, 1.0, Settings.time(ARRIVE_SECONDS)).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	_arrival.tween_callback(_end_arrival)


func _end_arrival() -> void:
	if _arrival != null:
		_arrival.kill()
		_arrival = null


## Brings a stop into view when it is near an edge.
func _show(id: String) -> void:
	var y := MapLayout.point(run.map, id).y
	var on_screen := y + _goal
	if on_screen < size.y * COMFORT.x or on_screen > size.y * COMFORT.y:
		_end_arrival()
		_aim(size.y * 0.55 - y)


func _is_in_view(id: String) -> bool:
	var y := MapLayout.point(run.map, id).y + _scroll
	return y > RunScreen.TOP and y < size.y


func _apply() -> void:
	_sheet.position = Vector2((size.x - _sheet.size.x) * 0.5, roundf(_scroll))


func _process(delta: float) -> void:
	for pad in Input.get_connected_joypads():
		var push := Input.get_joy_axis(pad, JOY_AXIS_RIGHT_Y)
		if absf(push) > STICK_DEAD:
			_end_arrival()
			_aim(_goal - push * STICK_SPEED * delta)
	if _arrival != null or is_equal_approx(_scroll, _goal):
		return
	_scroll = _goal if Settings.val("reduce_motion") or absf(_scroll - _goal) < 0.5 else lerpf(_scroll, _goal, 1.0 - exp(-delta * EASE))
	_apply()


func _input(event: InputEvent) -> void:
	if _arrival != null and event.is_pressed() and (event is InputEventKey or event is InputEventJoypadButton):
		_end_arrival()


func _gui_input(event: InputEvent) -> void:
	if event is InputEventPanGesture:
		_push(-event.delta.y * WHEEL * 0.35)
	elif event is InputEventMouseButton:
		match event.button_index:
			MOUSE_BUTTON_WHEEL_UP: _push(WHEEL * maxf(event.factor, 0.2) if event.pressed else 0.0)
			MOUSE_BUTTON_WHEEL_DOWN: _push(-WHEEL * maxf(event.factor, 0.2) if event.pressed else 0.0)
			MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT, MOUSE_BUTTON_MIDDLE:
				_dragging = event.pressed
				_end_arrival()
	elif event is InputEventMouseMotion and _dragging:
		_push(event.relative.y)
		_scroll = _goal
		_apply()


func _push(amount: float) -> void:
	_end_arrival()
	_aim(_goal + amount)


func _unhandled_input(event: InputEvent) -> void:
	if OsWindow.covers(self):
		return
	for key: Array in [["ui_page_up", 0.7], ["ui_page_down", -0.7], ["ui_home", 9.0], ["ui_end", -9.0]]:
		if event.is_action_pressed(key[0], true):
			_push(size.y * key[1])
			get_viewport().set_input_as_handled()


# --- Keyboard and controller --------------------------------------------------------------------------

## The stop to start from: the open one nearest the middle.
func first_stop() -> Control:
	var open := run.reachable()
	if MapGen.BOSS_ID in open:
		return _boss
	var best: Control = null
	for id: String in open:
		var stop: Control = _nodes.get(id)
		if best == null or absf(stop.position.x - MapLayout.WIDTH * 0.5) < absf(best.position.x - MapLayout.WIDTH * 0.5):
			best = stop
	return best


## Left and right move along a row, up and down follow the wires. Stops you cannot reach any more are skipped.
func _link_focus() -> void:
	var open := func(id: String) -> bool: return _ahead.has(id) and id != run.node
	for id: String in _nodes:
		(_nodes[id] as Control).focus_mode = Control.FOCUS_ALL if open.call(id) else Control.FOCUS_NONE
	for row: Array in run.map.rows:
		var live := row.map(func(data: Dictionary) -> String: return data.id).filter(open)
		for i in live.size():
			var stop: Control = _nodes[live[i]]
			stop.focus_neighbor_left = stop.get_path_to(_nodes[live[maxi(i - 1, 0)]])
			stop.focus_neighbor_right = stop.get_path_to(_nodes[live[mini(i + 1, live.size() - 1)]])
			stop.focus_neighbor_bottom = stop.get_path_to(stop)
	# Later rows overwrite what earlier ones set, so every "down" leads to a stop that leads here.
	for row: Array in run.map.rows:
		for data: Dictionary in row.filter(func(d: Dictionary) -> bool: return open.call(d.id)):
			var stop: Control = _nodes[data.id]
			var ups: Array = data.next.map(func(id: String) -> Control: return _nodes.get(id, _boss))
			ups.sort_custom(func(a: Control, b: Control) -> bool: return _gap(a, stop) < _gap(b, stop))
			stop.focus_neighbor_top = stop.get_path_to(ups[0])
			for up: Control in ups:
				up.focus_neighbor_bottom = up.get_path_to(stop)


static func _gap(a: Control, b: Control) -> float:
	return absf(a.position.x + a.size.x * 0.5 - b.position.x - b.size.x * 0.5)
