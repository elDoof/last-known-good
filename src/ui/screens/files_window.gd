class_name FilesWindow
extends RefCounted
## Recovered files, sorted into folders. New ones are marked until they are opened here.

const READ := "file:"
const FOLDERS := [["", "Everything", "ui/app_files"], ["email", "Post", "ui/app_mail"], ["memo", "Scanned paper", "ui/app_files"], ["log", "Logs", "ui/app_stats"], ["readme", "Notes", "ui/app_files"], ["chat", "Talk", "ui/app_help"], ["audio", "Tapes", "ui/storage"]]

var _list: VBoxContainer
var _folder := ""
var _side: VBoxContainer


static func is_new(id: String) -> bool:
	return Profile.has_seen("lore", id) and not (READ + id in Profile.mail_read)


static func unread() -> int:
	Content.ensure()
	return Content.lore.keys().filter(is_new).size()


static func open() -> OsWindow:
	return Apps.present(FilesWindow.new()._build(), "files")


func _build() -> OsWindow:
	Content.ensure()
	var win := Apps.window("RECOVERED FILES", Vector2(Apps.roomy(1180), 820), "ui/app_files")
	win.set_meta("owner", self)
	var row := UI.row(16)
	row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	win.body.add_child(row)
	_side = UI.column(6)
	_side.custom_minimum_size.x = Apps.roomy(280)
	row.add_child(_side)
	var well := UI.panel("sunken")
	well.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(well)
	_list = Apps.scroll_column(well, 6)
	_refresh()
	return win


func _in_folder(kind: String) -> Array:
	return Content.lore.values().filter(func(item: Dictionary) -> bool: return kind == "" or item.kind == kind)


func _refresh() -> void:
	Apps.refill(_side, _fill_folders)
	Apps.refill(_list, _fill_files)


func _fill_folders() -> void:
	for folder: Array in FOLDERS:
		var items := _in_folder(folder[0])
		if items.is_empty():
			continue
		var found := items.filter(func(item: Dictionary) -> bool: return Profile.has_seen("lore", item.id)).size()
		var row := UI.row(12)
		row.add_child(UI.icon_rect(folder[2], 32))
		var name := UI.label(folder[1], 23, UI.INK, "bold")
		name.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(name)
		row.add_child(UI.label("%d/%d" % [found, items.size()], 20, UI.INK_SOFT))
		_side.add_child(Apps.list_button(row, _choose.bind(folder[0]), folder[0] == _folder))
	_side.add_child(UI.spacer())
	_side.add_child(UI.rich("Found in events, caches and the pockets of people who no longer have pockets.", 20, UI.INK_SOFT, 250))


func _fill_files() -> void:
	var items := _in_folder(_folder)
	items.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return str(a.date) < str(b.date))
	for item: Dictionary in items:
		_list.add_child(_entry(item))


func _choose(kind: String) -> void:
	_folder = kind
	_refresh()


func _entry(item: Dictionary) -> Control:
	var is_seen := Profile.has_seen("lore", item.id)
	var row := UI.row(16)
	var icon := UI.icon_rect(LoreWindow.ICONS.get(item.kind, "ui/app_files"), 40)
	icon.modulate.a = 1.0 if is_seen else 0.3
	row.add_child(icon)
	var words := UI.column(0)
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	words.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	if is_seen:
		words.add_child(UI.label(item.title, 23, UI.INK, "bold" if is_new(item.id) else "medium"))
		words.add_child(UI.label(str(item.from), 19, UI.INK_SOFT))
	else:
		words.add_child(RedactedCard.bar(str(item.title).length() * 9.0))
		words.add_child(UI.label("Not recovered", 19, UI.INK_SOFT))
	row.add_child(words)
	if is_new(item.id):
		row.add_child(new_tag())
	row.add_child(UI.label(str(item.date) if is_seen else str(item.date).left(4), 20, UI.INK_SOFT, "mono"))
	return Apps.list_button(row, _open.bind(item.id, is_seen))


static func new_tag() -> Control:
	var tag := PanelContainer.new()
	tag.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.FLAT, UI.AMBER, 0.0, Vector2(9, 1)))
	tag.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	tag.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tag.add_child(UI.label("NEW", 19, UI.INK, "bold"))
	return tag


func _open(id: String, is_seen: bool) -> void:
	if not is_seen:
		Audio.play("ui_error")
		Game.main.toast("Not recovered", "It is still down there somewhere.")
		return
	mark_read(READ + id)
	_refresh()  # Before the file opens, so that closing it returns to this row.
	LoreWindow.open(id)


static func mark_read(key: String) -> void:
	if key in Profile.mail_read:
		return
	Profile.mail_read = Profile.mail_read + [key]
	Profile.save()
	var desk := Game.main.current as DesktopScreen
	if desk != null:
		desk.refresh_badges()
