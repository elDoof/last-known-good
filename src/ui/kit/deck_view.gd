class_name DeckView
extends RefCounted
## Windows that list cards: browsing a pile, or picking some of them.


## `options`: pick (how many, 0 = browse), min, on_done (Callable receiving an Array of uids), cancel (bool), note (text), sort (bool).
static func open(title: String, cards: Array, options := {}) -> OsWindow:
	var pick := int(options.get("pick", 0))
	var win := OsWindow.make(title, Vector2(1480, 860), "ui/deck", pick == 0 or options.get("cancel", false))
	if options.has("note"):
		win.body.add_child(UI.label(options.note, 23, UI.INK_SOFT))
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.custom_minimum_size.y = 680
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.follow_focus = true
	win.body.add_child(scroll)
	var grid := GridContainer.new()
	grid.columns = 5
	grid.add_theme_constant_override("h_separation", 30)
	grid.add_theme_constant_override("v_separation", 34)
	scroll.add_child(UI.margin(grid, 34, 26))
	var chosen: Array = []
	var confirm := UI.button("Confirm", Callable(), "primary")
	for inst: CardInst in _ordered(cards) if options.get("sort", true) else cards:
		var view := CardView.make(inst, 0.78, options.get("combat"))
		grid.add_child(view)
		if pick > 0:
			view.pressed.connect(func(v: CardView) -> void: _toggle(v, chosen, pick, confirm, int(options.get("min", pick))))
	if cards.is_empty():
		grid.add_child(UI.label("Nothing here.", 26, UI.INK_SOFT))
	if pick > 0:
		confirm.disabled = int(options.get("min", pick)) > 0
		confirm.pressed.connect(func() -> void:
			win.close_window()
			(options.on_done as Callable).call(chosen.map(func(v: CardView) -> int: return v.inst.uid)))
		var row := UI.row()
		row.alignment = BoxContainer.ALIGNMENT_END
		row.add_child(confirm)
		win.body.add_child(row)
	return win.open_modal(pick == 0 or options.get("cancel", false))


static func _toggle(view: CardView, chosen: Array, pick: int, confirm: Button, minimum: int) -> void:
	if view in chosen:
		chosen.erase(view)
		view.set_rim(Color(UI.ORANGE, 0.0))
	else:
		if chosen.size() >= pick:
			var oldest: CardView = chosen.pop_front()
			oldest.set_rim(Color(UI.ORANGE, 0.0))
		chosen.append(view)
		view.set_rim(Color(UI.ORANGE, 1.0))
		view.kick(Vector2(0.25, 0.0))
	Audio.play("card_pick")
	confirm.disabled = chosen.size() < minimum
	if chosen.size() == pick:
		FocusRows.lead_on(view, confirm)


static func _ordered(cards: Array) -> Array:
	const TYPES := ["exploit", "utility", "process", "peripheral", "anomaly", "junk"]
	var out := cards.duplicate()
	out.sort_custom(func(a: CardInst, b: CardInst) -> bool:
		var ta := TYPES.find(a.def.type)
		var tb := TYPES.find(b.def.type)
		if ta != tb:
			return ta < tb
		return a.def.name < b.def.name if a.def.name != b.def.name else a.uid < b.uid)
	return out
