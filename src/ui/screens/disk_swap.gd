class_name DiskSwap
extends RefCounted
## Every drive is full and there is another disk: throw one away to make room, or leave the new one.


## `on_done` receives true when the new disk went in.
static func open(run: RunState, id: String, on_done: Callable) -> OsWindow:
	var fresh := Content.disk(id)
	var win := OsWindow.make("NO FREE DRIVE", Vector2(720, 0), "ui/disk", false)
	var row := UI.row(18)
	row.add_child(UI.icon_rect("disks/" + id, 72))
	row.add_child(UI.rich("[b]%s[/b]\n%s" % [fresh.name, CardText.describe_disk(fresh)], 23, UI.INK, 560))
	win.body.add_child(row)
	win.body.add_child(UI.label("Throw one away to make room.", 22, UI.INK_SOFT, "italic"))
	for i in run.disks.size():
		var old := Content.disk(run.disks[i])
		win.body.add_child(ChoiceButton.make("Throw away " + old.name, func() -> void:
			win.close_window()
			run.disks[i] = id
			on_done.call(true), {"hint": plain(CardText.describe_disk(old)), "icon": "disks/" + old.id}))
	var foot := UI.row()
	foot.alignment = BoxContainer.ALIGNMENT_END
	foot.add_child(UI.button("Leave it", func() -> void:
		win.close_window()
		on_done.call(false), "primary"))
	win.body.add_child(foot)
	return win.open_modal(false)


## Rules text without its markup, for controls that cannot show any.
static func plain(bbcode: String) -> String:
	return RegEx.create_from_string("\\[/?[a-z]+[^\\]]*\\]").sub(bbcode, "", true)
