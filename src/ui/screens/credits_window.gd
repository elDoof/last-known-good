class_name CreditsWindow
extends RefCounted
## About: who made what, under which licence, down to the engine and the typefaces.

const SIDE := 330.0
const WIDE := 880.0
const PAGES := [["game", "This game", "ui/app_run"], ["assets", "Models, surfaces, type", "ui/app_collection"], ["audio", "Sound", "ui/storage"],
	["engine", "The engine", "ui/app_settings"], ["texts", "Licences in full", "ui/app_files"]]

var _side: VBoxContainer
var _sheet: VBoxContainer
var _page := "game"


static func open() -> OsWindow:
	return Apps.present(CreditsWindow.new()._build(), "credits")


func _build() -> OsWindow:
	var win := Apps.window("ABOUT", Vector2(Apps.roomy(1340), 880), "ui/app_credits")
	win.set_meta("owner", self)
	var row := UI.row(18)
	row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	win.body.add_child(row)
	var left := UI.column(12)
	left.custom_minimum_size.x = Apps.roomy(SIDE)
	row.add_child(left)
	left.add_child(_plate())
	_side = UI.column(6)
	left.add_child(_side)
	left.add_child(UI.spacer())
	left.add_child(UI.rich("Names are given even where the licence does not ask for them.", 20, UI.INK_SOFT, Apps.roomy(SIDE) - 10))
	var paper := UI.panel("paper")
	paper.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(paper)
	_sheet = Apps.scroll_column(paper, 8)
	_show(_page)
	return win


static func version() -> String:
	return str(ProjectSettings.get_setting("application/config/version", "1.0"))


static func _plate() -> Control:
	var glass := UI.panel("glass")
	var column := UI.column(2)
	glass.add_child(column)
	for spec: Array in [["LAST KNOWN GOOD", 22, UI.AMBER, "mono"], ["Version %s on LKG/OS 4.11" % version(), 20, UI.PUTTY, "regular"], ["Registered to: the night desk", 20, UI.PUTTY, "regular"]]:
		column.add_child(UI.label(spec[0], spec[1], spec[2], spec[3]))
	return glass


func _show(page: String) -> void:
	_page = page
	Apps.refill(_side, _fill_side)
	UI.clear(_sheet)
	var scroll := _sheet.get_parent().get_parent() as KeyScroll
	scroll.scroll_vertical = 0
	scroll.is_reading = page == "game"
	_sheet.add_child(UI.label(PAGES.filter(func(p: Array) -> bool: return p[0] == page)[0][1], 40, UI.INK, "display"))
	match page:
		"game": _game()
		"engine": _engine()
		"texts": _texts()
		_: _works(page)


func _fill_side() -> void:
	for page: Array in PAGES:
		var row := UI.row(12)
		row.add_child(UI.icon_rect(page[2], 32))
		row.add_child(UI.label(page[1], 23, UI.INK, "bold"))
		_side.add_child(Apps.list_button(row, _show.bind(page[0]), page[0] == _page))


func _say(words: String, size := 24, color := UI.INK) -> void:
	_sheet.add_child(UI.rich(words, size, color, WIDE))


# --- Pages ------------------------------------------------------------------------------------------------

func _game() -> void:
	var works := CreditFiles.works()
	var people := {}
	for work: Dictionary in works:
		people[work.author] = true
	_say("The rules, the cards, the machines, the words, the menus and the music were made for this game.")
	_say("The rest is [b]%d works by %d people[/b] who put them on the internet and let anybody use them. They are all in here, with their names on." % [works.size(), people.size()])
	_sheet.add_child(UI.spacer(6))
	_sheet.add_child(UI.button("Look for updates", UpdateWindow.check_now))
	_sheet.add_child(UI.spacer(6))
	_sheet.add_child(UI.label("Made for this game", 26, UI.INK, "bold"))
	for title: String in CreditFiles.own_titles():
		_say(title, 22)
	_sheet.add_child(UI.spacer(6))
	_say("Any likeness to a real building, a real operating system or a real Tuesday is an accident. The tea is real.", 22, UI.INK_SOFT)


func _works(area: String) -> void:
	var works := CreditFiles.works(area)
	_say("%d works. Choose one to see where it came from and what was changed." % works.size(), 22, UI.INK_SOFT)
	if works.is_empty():
		_say("The list is missing from this copy of the game. It is also in the folder [b]LastKnownGood-licenses[/b] next to the program.")
		return
	var author := ""
	for work: Dictionary in works:
		if work.author != author:
			author = work.author
			_sheet.add_child(UI.spacer(4))
			_sheet.add_child(UI.label(author, 25, UI.INK, "bold"))
		_sheet.add_child(_work_row(work))


static func _work_row(work: Dictionary) -> Button:
	var row := UI.row(14)
	var title := UI.label(work.title, 22, UI.INK, "medium")
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	row.add_child(title)
	row.add_child(UI.label(work.license, 22, UI.INK_SOFT, "mono"))
	return Apps.list_button(row, _open_work.bind(work))


static func _open_work(work: Dictionary) -> void:
	var win := Apps.window("CREDIT", Vector2(860, 0), "ui/app_credits")
	var sheet := Printout.make(60, 24)
	win.body.add_child(sheet)
	var column := UI.column(8)
	sheet.add_child(column)
	column.add_child(Apps.wrapped(work.title, 32, UI.INK, "bold", 700))
	column.add_child(UI.label("by %s" % work.author, 25, UI.INK, "medium"))
	column.add_child(UI.spacer(4))
	for fact: Array in [["Licence", work.license], ["From", "\n".join(work.links)], ["Changes", "\n".join(work.changes) if not work.changes.is_empty() else "none"], ["Used in", _file_line(work.files)]]:
		var row := UI.row(16)
		var name := UI.label(fact[0], 21, UI.INK_SOFT)
		name.custom_minimum_size.x = 100
		name.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		row.add_child(name)
		var value := Apps.wrapped(fact[1], 21, UI.INK, "regular", 580)
		value.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		row.add_child(value)
		column.add_child(row)
	var buttons := UI.row(12)
	buttons.alignment = BoxContainer.ALIGNMENT_END
	if not work.links.is_empty() and is_web(work.links[0]):
		buttons.add_child(UI.button("Open the web page", func() -> void: OS.shell_open(work.links[0])))
	buttons.add_child(UI.button("Close", win.close_window, "primary"))
	win.body.add_child(buttons)
	win.open_modal()


## Only real web addresses are handed to the system.
static func is_web(link: String) -> bool:
	return link.begins_with("https://") or link.begins_with("http://")


static func _file_line(files: Array) -> String:
	var names := files.map(func(f: String) -> String: return f.trim_prefix("assets/"))
	return ", ".join(names.slice(0, 4)) + (" and %d more files" % (names.size() - 4) if names.size() > 4 else "")


func _engine() -> void:
	var version := Engine.get_version_info()
	_say("Runs on the [b]Godot Engine %d.%d[/b], by Juan Linietsky, Ariel Manzur and everybody who has sent them a fix. MIT licence." % [version.major, version.minor])
	_say("The engine itself stands on these:", 22, UI.INK_SOFT)
	for part: Dictionary in Engine.get_copyright_info():
		var holders := []
		var licenses := []
		for piece: Dictionary in part.parts:
			for holder: String in piece.copyright:
				if not (holder in holders):
					holders.append(holder)
			if not (piece.license in licenses):
				licenses.append(piece.license)
		_sheet.add_child(_part_row(part.name, holders, licenses))


static func _part_row(name: String, holders: Array, licenses: Array) -> Control:
	var words := UI.column(0)
	words.add_child(Apps.wrapped(name, 22, UI.INK, "bold", WIDE - 24))
	words.add_child(Apps.wrapped("%s. %s" % [", ".join(licenses), "; ".join(holders)], 19, UI.INK_SOFT, "regular", WIDE - 24))
	return Apps.list_button(words, func() -> void: _open_text(licenses[0], _engine_text(licenses[0])))


static func _engine_text(license: String) -> String:
	var info := Engine.get_license_info()
	for name: String in license.replace(" and ", "|").replace(" or ", "|").split("|"):
		if info.has(name.strip_edges()):
			return info[name.strip_edges()]
	return Engine.get_license_text()


func _texts() -> void:
	for group: Array in [["For this game", CreditFiles.texts()], ["For the engine and its parts", CreditFiles.engine_texts()]]:
		_sheet.add_child(UI.label(group[0], 25, UI.INK, "bold"))
		for pair: Array in group[1]:
			_sheet.add_child(Apps.list_button(UI.label(pair[0], 22, UI.INK, "medium"), _open_text.bind(pair[0], pair[1])))
		_sheet.add_child(UI.spacer(8))


static func _open_text(name: String, text: String) -> void:
	TextWindow.open(name.to_upper(), text)
