class_name RouteScreen
extends RunScreen
## After a boss: where to go next. One poster for each region on offer.

const GAP := 56
const WIDE := 860.0
const WIDE_ALONE := 1120.0
const PICTURE := Vector2(150.0, 430.0)  ## Smallest and largest height of a picture.
const BOTTOM_GAP := 22.0

var _posters: Array[RegionPoster] = []
var _column: VBoxContainer
var _go: Button
var _picked := ""
var _leaving := false


func _open() -> void:
	Audio.music("menu")
	var options: Array = run.screen.options
	add_child(_wall())
	_column = UI.column(30)
	_column.alignment = BoxContainer.ALIGNMENT_CENTER
	_column.set_anchors_preset(Control.PRESET_FULL_RECT)
	_column.offset_top = TOP
	_column.offset_bottom = -BOTTOM_GAP
	_column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_column)
	_column.add_child(_heading(options.size()))
	var row := UI.row(GAP)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	_column.add_child(row)
	for id: String in options:
		var poster := RegionPoster.make(id, run.seed_value + run.act, WIDE if options.size() > 1 else WIDE_ALONE, PICTURE.x)
		poster.pressed.connect(_pick.bind(id))
		_posters.append(poster)
		row.add_child(poster)
	_go = UI.button("Pick a direction", _travel, "primary")
	_go.custom_minimum_size = Vector2(460, 60)
	_go.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_go.disabled = true
	_column.add_child(_go)
	if options.size() == 1:
		_pick(options[0])


## The pictures get the height that the words leave.
func _settle_layout() -> void:
	var others := _column.get_combined_minimum_size().y - _posters[0].picture_height()
	var tall := clampf(size.y - TOP - BOTTOM_GAP - others, PICTURE.x, PICTURE.y)
	for poster in _posters:
		poster.set_picture_height(tall)


## A bare wall in the departure hall.
func _wall() -> Control:
	return MapDesk.make("mainframe")


func _heading(count: int) -> Control:
	var col := UI.column(0)
	var title := "Two ways on" if count > 1 else "One way on"
	if RunFlow.SECRET_REGION in run.screen.options:
		title = "The key fits"
	if run.loop > 0 and run.act >= 3:
		title = "Round again"
	col.add_child(_centred(title, 40, UI.PUTTY_LIGHT, "heavy"))
	col.add_child(_centred(_notes(), 22, UI.PUTTY, "regular"))
	return col


func _centred(text: String, px: int, color: Color, weight: String) -> Label:
	var out := UI.label(text, px, color, weight)
	out.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	return out


## What the journey does, in exact numbers.
func _notes() -> String:
	var to_secret: bool = RunFlow.SECRET_REGION in run.screen.options
	var bonus := 1.0 if to_secret else 1.0 + run.mod("heal_pct")
	var repaired := mini(run.max_hp - run.hp, floori(RunFlow.route_repair(run, str(run.screen.options[0])) * bonus))
	var text := "You repair %d Integrity on the way." % repaired if repaired > 0 else "You are in one piece."
	if run.loop > 0 and run.act >= 3:
		text += " Everything there has been put back, with %d%% more Integrity and %d%% more damage." % [roundi(RunState.LOOP_HP * run.loop * 100.0), roundi(RunState.LOOP_DAMAGE * run.loop * 100.0)]
	return text


## The first press picks a poster, a second one on the same poster goes there.
func _pick(id: String) -> void:
	if _picked == id and not _posters.is_empty() and _posters.size() > 1:
		_travel()
		return
	if _picked != "" or _posters.size() > 1:
		Audio.play("ui_click")
	_picked = id
	for poster in _posters:
		poster.set_picked(poster.region == id)
	_go.disabled = false
	_go.text = "Go to %s" % str(Content.region(id).get("name", id)).capitalize().replace("The ", "the ")


func _travel() -> void:
	if _leaving or _picked == "":
		return
	_leaving = true
	Audio.play("map_travel")
	RunFlow.take_route(run, _picked)
	Game.commit()


func first_focus() -> Control:
	return _posters[0] if _posters.size() > 1 else _go
