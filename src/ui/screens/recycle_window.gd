class_name RecycleWindow
extends RefCounted
## The recycle bin. Nothing in it helps, and all of it is somebody's.


static func open() -> OsWindow:
	var desk := Game.main.current as DesktopScreen
	var came_back := desk != null and desk.is_bin_empty()
	if came_back and desk.windows.window_of("recycle") != null:
		desk.windows.window_of("recycle").close_window()  # Still open and empty: it is filled again.
	var win := Apps.window("RECYCLE BIN", Vector2(Apps.roomy(900), 620), "ui/app_recycle_full")
	var row := UI.row(16)
	row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	win.body.add_child(row)
	var left := UI.column(0)
	left.custom_minimum_size.x = 400
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(left)
	var list := Apps.scroll_column(left, 6)
	var paper := UI.panel("paper")
	paper.custom_minimum_size.x = 380
	var text := UI.rich("You emptied this. It has all been restored from the last known good configuration." if came_back else "Choose a file to see what it was.", 23, UI.INK, 340)
	if came_back:
		desk.set_bin_empty(false)
	paper.add_child(text)
	row.add_child(paper)
	_fill(list, text, "")
	var foot := UI.row(12)
	foot.alignment = BoxContainer.ALIGNMENT_END
	foot.add_child(UI.button("Empty the bin", _empty.bind(list, text)))
	win.body.add_child(foot)
	Profile.set_flag("recycle_bin")
	return Apps.present(win, "recycle")


static func _fill(list: VBoxContainer, text: RichTextLabel, chosen: String) -> void:
	for entry: Array in DeskText.recycled():
		list.add_child(Apps.list_button(UI.label(entry[0], 22, UI.INK, "mono"), func() -> void:
			text.text = "[b]%s[/b]\n\n%s" % entry
			Apps.refill(list, _fill.bind(list, text, entry[0])), entry[0] == chosen))


static func _empty(list: VBoxContainer, text: RichTextLabel) -> void:
	if list.get_child_count() == 0:
		text.text = "It is empty. You feel a little worse."
		return
	UI.clear(list)
	Audio.play("card_delete")
	text.text = "Done. Everything in it has been moved to the last backup, which is what always happens."
	var desk := Game.main.current as DesktopScreen
	if desk != null:
		desk.set_bin_empty(true)
