class_name PatchPicker
extends RefCounted
## Choose one card to patch, with the card as it is and as it will be side by side.

const GRID_SCALE := 0.56
const BIG_SCALE := 0.86


## `on_done` receives [uid]. With `can_cancel`, closing the window changes nothing.
static func open(cards: Array, on_done: Callable, can_cancel := true) -> OsWindow:
	var win := OsWindow.make("PATCH A CARD", Vector2(1640, 0), "ui/type_utility", can_cancel)
	var split := UI.row(26)
	win.body.add_child(split)
	var grid := _grid(split)
	var bench := UI.panel("sunken")
	bench.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	split.add_child(bench)
	var side := UI.column(18)
	side.alignment = BoxContainer.ALIGNMENT_CENTER
	bench.add_child(side)
	var pair := UI.row(14)
	pair.alignment = BoxContainer.ALIGNMENT_CENTER
	pair.custom_minimum_size.y = 448 * BIG_SCALE + 60
	side.add_child(pair)
	var state := {"uid": -1}
	var confirm := UI.button("Patch it", Callable(), "primary")
	confirm.disabled = true
	confirm.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	confirm.custom_minimum_size.x = 300
	confirm.pressed.connect(func() -> void:
		win.close_window()
		on_done.call([state.uid]))
	side.add_child(confirm)
	_show_hint(pair)
	for inst: CardInst in DeckView._ordered(cards):
		var view := CardView.make(inst, GRID_SCALE)
		view.show_tips = false
		grid.add_child(view)
		view.pressed.connect(func(v: CardView) -> void:
			for other: CardView in grid.get_children():
				other.set_rim(Color(UI.ORANGE, 1.0 if other == v else 0.0))
			Audio.play("card_pick")
			v.kick(Vector2(0.25, 0))
			state.uid = v.inst.uid
			confirm.disabled = false
			_compare(pair, v.inst)
			FocusRows.lead_on(v, confirm))
	win.open_modal(can_cancel)
	RunScreen.focus_in_window(null)
	return win


static func _grid(into: Control) -> GridContainer:
	var scroll := KeyScroll.new()
	scroll.custom_minimum_size = Vector2(870, 720)
	into.add_child(scroll)
	var grid := GridContainer.new()
	grid.columns = 4
	grid.add_theme_constant_override("h_separation", 22)
	grid.add_theme_constant_override("v_separation", 24)
	scroll.add_child(UI.margin(grid, 22, 18))
	return grid


static func _show_hint(pair: HBoxContainer) -> void:
	UI.clear(pair)
	pair.add_child(UI.label("Pick a card to see what a patch changes.", 24, UI.INK_SOFT))


static func _compare(pair: HBoxContainer, inst: CardInst) -> void:
	UI.clear(pair)
	var after := CardInst.create(inst.def, -1, true, inst.corrupted)
	for step: Array in [["NOW", inst], ["PATCHED", after]]:
		var col := UI.column(12)
		var head := UI.label(step[0], 22, UI.INK_SOFT if step[0] == "NOW" else UI.SOLDER, "mono")
		head.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		col.add_child(head)
		var view := CardView.make(step[1], BIG_SCALE)
		view.focus_mode = Control.FOCUS_NONE
		col.add_child(view)
		pair.add_child(col)
		if step[0] == "NOW":
			var arrow := UI.icon_rect("ui/arrow_right", 40)
			arrow.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			pair.add_child(arrow)
		else:
			view.kick(Vector2(-0.4, 0.4))
			view.set_rim(Color(UI.GREEN, 0.9))
