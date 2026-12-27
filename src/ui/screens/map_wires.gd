class_name MapWires
extends Control
## The connections. Drawn in the region's own material; travelled ones are traced in orange.

enum State { DEAD, IDLE, LIVE, ROUTE, DONE }

var region := "motherboard"
var wires: Array = []  ## MapLayout.wires() plus a "state" each.
var pulse := -1.0      ## Position of the travelling pulse along `pulse_path`, or -1.
var pulse_path := PackedVector2Array()
var _look: Dictionary


static func make(id: String) -> MapWires:
	var out := MapWires.new()
	out.region = id
	out._look = MapLayout.style(id)
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	out.size = Vector2(MapLayout.WIDTH, MapLayout.height())
	return out


func _draw() -> void:
	for state in State.values():
		for wire: Dictionary in wires:
			if wire.state == state:
				_wire(wire.path, state, hash(str(wire.from) + str(wire.to)))
	if pulse >= 0.0:
		_draw_pulse()


func _wire(path: PackedVector2Array, state: State, tag: int) -> void:
	var wide: float = _look.width * (1.0 if state < State.LIVE else 1.25)
	var core := Color(_look.wire)
	if state == State.LIVE or state == State.ROUTE:
		core = Color(_look.live)
	elif state == State.DONE:
		core = UI.ORANGE
	elif str(_look.route) == "cable":
		core = [Color("#5F6468"), Color("#7A4238"), Color("#39434A"), Color("#8C7430")][tag % 4]
	var fade := 0.34 if state == State.DEAD else 1.0
	match str(_look.route):
		"trace": _trace(path, core, wide, fade)
		"pipe": _pipe(path, core, wide, fade)
		"string": _string(path, core, wide, fade)
		"link": _link(path, core, wide, fade, state)
		_: _cable(path, core, wide, fade, state)


func _shift(path: PackedVector2Array, by: Vector2) -> PackedVector2Array:
	var out := path.duplicate()
	for i in out.size():
		out[i] += by
	return out


func _line(path: PackedVector2Array, color: Color, wide: float) -> void:
	draw_polyline(path, color, wide, true)
	for i in range(1, path.size() - 1):
		draw_circle(path[i], wide * 0.5, color, true, -1.0, true)


func _trace(path: PackedVector2Array, core: Color, wide: float, fade: float) -> void:
	_line(path, Color(Color(_look.edge), fade), wide + 7.0)
	_line(path, Color(core, fade), wide)
	for end: Vector2 in [path[0], path[path.size() - 1]]:
		draw_circle(end, wide * 1.25, Color(core, fade), true, -1.0, true)
		draw_circle(end, wide * 0.5, Color(_look.edge), true, -1.0, true)


func _pipe(path: PackedVector2Array, core: Color, wide: float, fade: float) -> void:
	_line(_shift(path, Vector2(5, 7)), Color(0.2, 0.3, 0.34, 0.22 * fade), wide + 4.0)
	_line(path, Color(Color(_look.edge), fade), wide + 5.0)
	_line(path, Color(core, fade), wide)
	_line(_shift(path, Vector2(-wide * 0.2, -wide * 0.1)), Color(core.lightened(0.45), 0.8 * fade), wide * 0.26)
	for i in [1, path.size() - 2]:
		var next: Vector2 = path[i + 1] if i == 1 else path[i - 1]
		var dir := (next - path[i]).normalized()
		var at := path[i] + dir * 14.0
		var across := dir.orthogonal() * (wide * 0.5 + 6.0)
		draw_line(at - across, at + across, Color(Color(_look.edge), fade), 9.0, true)
		draw_line(at - across * 0.86, at + across * 0.86, Color(core.lightened(0.15), fade), 5.0, true)


func _string(path: PackedVector2Array, core: Color, wide: float, fade: float) -> void:
	_line(_shift(path, Vector2(4, 8)), Color(0.08, 0.04, 0.02, 0.35 * fade), wide)
	_line(path, Color(Color(_look.edge), 0.9 * fade), wide + 2.5)
	_line(path, Color(core, fade), wide)
	var length := path[0].distance_to(path[1])
	var dir := (path[1] - path[0]) / maxf(length, 0.01)
	var twist := dir.orthogonal() * wide * 0.4 + dir * wide * 0.5
	var at := 6.0
	while at < length - 6.0:
		draw_line(path[0] + dir * at - twist, path[0] + dir * at + twist, Color(core.darkened(0.35), fade), 1.4, true)
		at += 8.0
	for end: Vector2 in path:
		draw_circle(end + Vector2(2, 3), 8, Color(0.08, 0.04, 0.02, 0.4 * fade), true, -1.0, true)
		draw_circle(end, 7.5, Color(UI.OXBLOOD if core != UI.ORANGE else UI.ORANGE, fade), true, -1.0, true)
		draw_circle(end + Vector2(-2, -2.5), 2.5, Color(1, 0.85, 0.8, 0.8 * fade), true, -1.0, true)


func _link(path: PackedVector2Array, core: Color, wide: float, fade: float, state: State) -> void:
	_line(path, Color(Color(_look.edge), 0.8 * fade), wide + 6.0)
	if state >= State.LIVE:
		_line(path, Color(core, fade), wide)
	else:
		for i in path.size() - 1:
			draw_dashed_line(path[i], path[i + 1], Color(core, fade), wide, 13.0, true, true)
	var tip := path[path.size() - 1]
	draw_colored_polygon(PackedVector2Array([tip + Vector2(0, -9), tip + Vector2(11, 9), tip + Vector2(-11, 9)]), Color(core, fade))


func _cable(path: PackedVector2Array, core: Color, wide: float, fade: float, state: State) -> void:
	_line(_shift(path, Vector2(6, 9)), Color(0.05, 0.03, 0.02, 0.32 * fade), wide)
	_line(path, Color(Color(_look.edge), fade), wide + 4.0)
	_line(path, Color(core, fade), wide)
	_line(_shift(path, Vector2(-wide * 0.18, -1)), Color(core.lightened(0.4), 0.55 * fade), wide * 0.24)
	if str(_look.route) == "patch":
		for i: int in [0, path.size() - 1]:
			var up := -1.0 if i == 0 else 1.0
			var plug := Rect2(path[i] + Vector2(-9, -26.0 if up < 0 else 0.0), Vector2(18, 26))
			draw_rect(plug.grow(2), Color(Color(_look.edge), fade))
			draw_rect(plug, Color(UI.ORANGE if state == State.DONE else (UI.OXBLOOD if state >= State.LIVE else Color("#4D4A42")), fade))


## A bright bead with a tail, running to the next stop.
func _draw_pulse() -> void:
	for i in 9:
		var t := pulse - i * 0.045
		if t < 0.0:
			break
		var at := MapLayout.along(pulse_path, t)
		draw_circle(at, 26.0 - i * 2.4, Color(1.0, 0.62, 0.28, 0.10), true, -1.0, true)
		draw_circle(at, 12.0 - i, Color(1.0, 0.93, 0.78, 1.0 - i * 0.1), true, -1.0, true)
