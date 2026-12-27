class_name MapScreen
extends RunScreen
## The network map between fights. Pick a stop, the pulse runs down the cable, and you are there.

const SIDE := 326.0
const SIDE_GAP := 30.0

var _board: MapBoard
var _leaving := false


## The run bar's map button does nothing here.
func is_map() -> bool:
	return true


func _open() -> void:
	Audio.music(run.region)
	var region := run.region if MapLayout.STYLES.has(run.region) else "mainframe"
	var desk := MapDesk.make(region)
	desk.add_props(region, MapLayout.WIDTH * 0.5 + SIDE_GAP + SIDE * 0.5)
	add_child(desk)
	_board = MapBoard.make(run)
	_board.top_gap = TOP + 14.0
	_board.set_anchors_preset(Control.PRESET_FULL_RECT)
	_board.chosen.connect(_go)
	add_child(_board)
	_add_side(RegionCard.make(run, SIDE), -1.0, TOP + 14.0)
	_add_side(_key(), 1.0, TOP + 14.0)
	if run.visited.is_empty() and not run.screen.get("shown", false):
		run.screen["shown"] = true
		_board.arrive.call_deferred()


## Puts a panel beside the sheet, whatever the width of the screen.
func _add_side(panel: Control, side: float, top: float) -> void:
	var edge := MapLayout.WIDTH * 0.5 + SIDE_GAP
	panel.anchor_left = 0.5
	panel.anchor_right = 0.5
	panel.offset_left = edge if side > 0.0 else -edge - SIDE
	panel.offset_right = edge + SIDE if side > 0.0 else -edge
	panel.offset_top = top
	add_child(panel)


func _key() -> Control:
	var out := UI.column(16)
	var card := UI.panel("paper")
	var col := UI.column(8)
	col.add_child(UI.label("STOP %d OF %d" % [run.visited.size(), MapGen.ROWS + 1], 22, UI.INK_SOFT, "mono"))
	var legend := MapLegend.make(run)
	legend.pointed.connect(_board.highlight)
	col.add_child(legend)
	card.add_child(col)
	out.add_child(card)
	out.add_child(_fragments())
	return out


## The three pieces of the key, found or not.
func _fragments() -> Control:
	var card := UI.panel("paper")
	var col := UI.column(6)
	col.add_child(UI.label("Key Fragments", 23, UI.INK, "bold"))
	var row := UI.row(10)
	for i in RunFlow.FRAGMENTS_NEEDED:
		row.add_child(UI.icon_rect("ui/key_fragment" if i < run.fragments else "ui/key_blank", 54))
	col.add_child(row)
	card.add_child(col)
	Tips.attach(card, Tips.simple("Key Fragments", "The first elite you beat in each act has one, if you give up its hardware. All %d open a door at the end." % RunFlow.FRAGMENTS_NEEDED, "ui/key_fragment"))
	return card


func _go(id: String) -> void:
	if _leaving:
		return
	_leaving = true
	Game.main.tips.clear()
	_board.travel(id, func() -> void: Game.enter_node(id))


func first_focus() -> Control:
	return _board.first_stop()
