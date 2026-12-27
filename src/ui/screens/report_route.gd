class_name ReportRoute
extends Control
## The way a run went: every stop in order, with the Integrity it was reached with, as a pen plotter would draw it.

const SHORT_NAME := 4
const TOP := 30.0          ## Room for the names of the acts.
const ICONS := 30.0        ## Room for the stops under the chart.
const LEFT := 44.0
const ICON_MAX := 26.0
const ICON_MIN := 15.0     ## Below this only elites and bosses are marked.
const STEP_MAX := 54.0
const PEN := UI.OXBLOOD

var stops: Array = []
var top_hp := 1
var won := false
var _names: Array = []     ## [first stop, text] per act.


static func make(run: RunState, has_won: bool, height := 156.0) -> ReportRoute:
	var out := ReportRoute.new()
	out.stops = run.history
	out.top_hp = maxi(1, run.max_hp)
	for stop: Dictionary in run.history:
		out.top_hp = maxi(out.top_hp, int(stop.get("hp", 0)))
	out.won = has_won
	out.custom_minimum_size.y = height
	out.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	out._find_acts()
	return out


func _find_acts() -> void:
	var last := ""
	for i in stops.size():
		var key := "%s/%s" % [stops[i].get("act", 1), stops[i].get("region", "")]
		if key != last:
			last = key
			_names.append([i, str(Content.region(stops[i].region).name).trim_prefix("THE ") if Content.regions.has(stops[i].get("region", "")) else "ACT %d" % int(stops[i].get("act", 1))])


func _step() -> float:
	return minf(STEP_MAX, (size.x - LEFT - 40.0) / maxf(1.0, stops.size()))


func _x(i: int) -> float:
	return LEFT + (i + 0.5) * _step()


func _y(hp: int) -> float:
	return lerpf(size.y - ICONS - 6.0, TOP + 6.0, clampf(float(hp) / top_hp, 0.0, 1.0))


func _draw() -> void:
	if stops.is_empty():
		draw_string(UI.font("italic"), Vector2(0, size.y * 0.5), "Never left the first room.", HORIZONTAL_ALIGNMENT_LEFT, -1, UI.fs(23), UI.INK_SOFT)
		return
	_draw_grid()
	_draw_acts()
	_draw_line()
	_draw_stops()
	_draw_end()


func _draw_grid() -> void:
	var font := UI.font("mono")
	for share: float in [0.0, 0.5, 1.0]:
		var y := _y(int(top_hp * share))
		draw_line(Vector2(LEFT, y), Vector2(size.x, y), Color(UI.PUTTY_DARK, 0.75), 1.6)
		draw_string(font, Vector2(0, y + 8), str(int(top_hp * share)), HORIZONTAL_ALIGNMENT_RIGHT, LEFT - 8.0, 22, UI.INK_SOFT)


## A name that does not fit is cut to the same few letters everywhere: MOTH, COOL, MAIN.
func _draw_acts() -> void:
	var font := UI.font("mono")
	var letter := font.get_string_size("0", HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x
	for i in _names.size():
		var x := LEFT + float(_names[i][0]) * _step()
		var until: float = LEFT + float(_names[i + 1][0]) * _step() if i + 1 < _names.size() else size.x
		if i > 0:
			draw_dashed_line(Vector2(x, 0), Vector2(x, size.y), UI.INK_SOFT, 2.0, 7.0)
		var title := str(_names[i][1])
		var fits := int((until - x - 8.0) / letter)
		draw_string(font, Vector2(x + 6.0, 20), title if title.length() <= fits else title.left(mini(fits, SHORT_NAME)), HORIZONTAL_ALIGNMENT_LEFT, -1, 22, UI.INK_SOFT)


func _draw_line() -> void:
	var points := PackedVector2Array()
	for i in stops.size():
		points.append(Vector2(_x(i), _y(int(stops[i].get("hp", 0)))))
	if points.size() < 2:
		return
	var under := points.duplicate()
	under.append(Vector2(points[-1].x, _y(0)))
	under.append(Vector2(points[0].x, _y(0)))
	draw_colored_polygon(under, Color(PEN, 0.10))
	draw_polyline(points, PEN, 3.0, true)
	for point in points:
		draw_rect(Rect2(point - Vector2(3, 3), Vector2(6, 6)), PEN)


func _draw_stops() -> void:
	var span := clampf(_step() - 3.0, ICON_MIN, ICON_MAX)
	var is_crowded := _step() < ICON_MIN + 2.0
	for i in stops.size():
		var kind := str(stops[i].get("type", "combat"))
		if is_crowded and not kind in ["elite", "boss"]:
			continue
		draw_texture_rect(UI.icon("ui/node_" + kind), Rect2(Vector2(_x(i), size.y - ICONS * 0.5) - Vector2(span, span) * 0.5, Vector2(span, span)), false)


## A tick when it worked, a cross where it stopped.
func _draw_end() -> void:
	var at := Vector2(_x(stops.size() - 1) + minf(34.0, maxf(20.0, _step())), _y(int(stops[-1].get("hp", 0))) if won else _y(0))
	draw_line(Vector2(_x(stops.size() - 1), _y(int(stops[-1].get("hp", 0)))), at, PEN, 3.0, true)
	draw_texture_rect(UI.icon("ui/check" if won else "ui/cross"), Rect2(at - Vector2(4, 14), Vector2(28, 28)), false)
