class_name TextWindow
extends RefCounted
## A plain text file in a window.


## `id` is the program it belongs to. Without one it opens on top of whatever is there.
static func open(title: String, text: String, id := "") -> OsWindow:
	var win := Apps.window(title, Vector2(880, 760), "ui/app_files")
	var paper := UI.panel("paper")
	paper.size_flags_vertical = Control.SIZE_EXPAND_FILL
	win.body.add_child(paper)
	var body := UI.rich(text, 22, UI.INK)
	body.bbcode_enabled = false
	body.add_theme_font_override("normal_font", UI.font("mono"))
	Apps.scroll_column(paper, 10, true).add_child(body)
	return win.open_modal() if id == "" else Apps.present(win, id)
