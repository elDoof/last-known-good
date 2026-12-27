class_name ScoreGraph
extends Control
## Scores of the latest runs as phosphor bars, oldest on the left. A won run is bright and carries a mark on top,
## so the difference does not depend on colour. The list beside it holds the same numbers.

signal picked(run: Dictionary)

const SHOWN := 30
const AXIS := 58.0
const HEAD := 30.0
const FOOT := 12.0
const BAR_MAX := 22.0
const GAP := 4.0
const NOTCH := 2.0      ## The top corners of a bar, cut the way a coarse screen would draw them.
const TICKS := 4        ## The most there may be.
const STEPS := [25, 50, 100, 150, 200, 250, 300, 400, 500, 750, 1000, 1500, 2000, 2500, 5000]

var _runs: Array = []  ## Oldest first.
var _over := -1


## `history` is newest first, the way the profile keeps it.
static func make(history: Array) -> ScoreGraph:
	var out := ScoreGraph.new()
	out._runs = history.slice(0, SHOWN)
	out._runs.reverse()
	out.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	out.mouse_exited.connect(out._point_at.bind(-1))
	return out


static func bar_color(is_won: bool) -> Color:
	return UI.AMBER if is_won else UI.GLASS.lerp(UI.AMBER, 0.5)


## The round number between two grid lines.
static func step_for(top: int) -> int:
	for step: int in STEPS:
		if step * TICKS >= top:
			return step
	return ceili(top / float(TICKS))


static func ticks_for(top: int) -> int:
	return maxi(2, ceili(top / float(step_for(top))))


func _top_score() -> int:
	return _runs.reduce(func(most: int, run: Dictionary) -> int: return maxi(most, int(run.score)), 1)


func _plot() -> Rect2:
	return Rect2(AXIS, HEAD, size.x - AXIS, size.y - HEAD - FOOT)


func _slot() -> float:
	return _plot().size.x / maxi(10, _runs.size())


func _draw() -> void:
	var plot := _plot()
	var best := _top_score()
	var step := step_for(best)
	var ticks := ticks_for(best)
	var ink := UI.PUTTY_DARK.lightened(0.25)
	for i in ticks + 1:
		var y := roundf(plot.end.y - plot.size.y * i / ticks)
		draw_line(Vector2(plot.position.x, y), Vector2(plot.end.x, y), Color(UI.PUTTY, 0.32 if i == 0 else 0.12), 1.0)
		draw_string(UI.font("regular"), Vector2(0, y + 6), RankTrack.grouped(step * i), HORIZONTAL_ALIGNMENT_RIGHT, AXIS - 12, UI.fs(19), ink)
	var is_best_named := false
	for i in _runs.size():
		var bar := _bar(i, step * ticks)
		_draw_bar(bar, _runs[i].won, i == _over)
		if int(_runs[i].score) == best and not is_best_named:
			is_best_named = true
			draw_string(UI.font("bold"), Vector2(bar.get_center().x - 40, bar.position.y - (16 if _runs[i].won else 7)), str(best), HORIZONTAL_ALIGNMENT_CENTER, 80, UI.fs(20), UI.PUTTY)


func _bar(i: int, full: int) -> Rect2:
	var plot := _plot()
	var wide := minf(BAR_MAX, _slot() - GAP)
	var tall := maxf(3.0, plot.size.y * int(_runs[i].score) / float(full))
	return Rect2(roundf(plot.position.x + _slot() * (i + 0.5) - wide * 0.5), plot.end.y - tall, roundf(wide), tall)


func _draw_bar(bar: Rect2, is_won: bool, is_over: bool) -> void:
	var hue := bar_color(is_won)
	if is_over:
		hue = hue.lerp(UI.PAPER, 0.45)
	draw_rect(Rect2(bar.position + Vector2(NOTCH, 0), Vector2(bar.size.x - NOTCH * 2.0, NOTCH)), hue)
	draw_rect(bar.grow_individual(0, -NOTCH, 0, 0), hue)
	if is_won:
		draw_rect(Rect2(bar.get_center().x - 4, bar.position.y - 13, 8, 8), hue)


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		var at := int((event.position.x - AXIS) / _slot()) if event.position.x >= AXIS else -1
		_point_at(at if at < _runs.size() else -1)
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT and _over >= 0:
		var run: Dictionary = _runs[_over]
		_point_at(-1)
		Audio.play("ui_click")
		picked.emit(run)


func _point_at(i: int) -> void:
	if i == _over:
		return
	_over = i
	queue_redraw()
	if i < 0:
		Game.main.tips.close(self)
		return
	var run: Dictionary = _runs[i]
	var bar := _bar(i, step_for(_top_score()) * ticks_for(_top_score()))
	Game.main.tips.open(self, Tips.simple(RunRecord.headline(run), "%d points\n%s" % [int(run.score), RunRecord.date_text(run.date)]), Rect2(global_position + bar.position, bar.size))
