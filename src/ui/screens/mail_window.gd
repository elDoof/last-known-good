class_name MailWindow
extends RefCounted
## Post for the night desk. Messages arrive as the profile grows; nothing ever has to be answered.

const PATH := "res://data/mail.json"

static var _extra: Array = []

var _list: VBoxContainer
var _page: VBoxContainer
var _open_id := ""


## Every message, oldest first: {id, from, subject, body, and a condition}.
static func all() -> Array:
	Content.ensure()
	if _extra.is_empty():
		var data: Variant = Content.read_json(PATH)
		_extra = data.get("items", []) if data is Dictionary else []
	var story: Array = Content.story.get("desktop_mail", []).map(func(m: Dictionary) -> Dictionary:
		return m.merged({"id": "after_%d" % int(m.after_runs), "stat": "runs", "gte": int(m.after_runs)}))
	return story + _extra


static func has_arrived(message: Dictionary) -> bool:
	if message.has("flag"):
		return Profile.flags.has(message.flag)
	return Profile.stat(message.stat) >= int(message.gte)


static func arrived() -> Array:
	return all().filter(has_arrived)


static func unread() -> int:
	return arrived().filter(func(m: Dictionary) -> bool: return not (m.id in Profile.mail_read)).size()


static func open() -> OsWindow:
	return Apps.present(MailWindow.new()._build(), "mail")


func _build() -> OsWindow:
	var win := Apps.window("MAIL", Vector2(Apps.roomy(1260), 800), "ui/app_mail")
	win.set_meta("owner", self)
	var row := UI.row(16)
	row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	win.body.add_child(row)
	var well := UI.panel("sunken")
	well.custom_minimum_size.x = 440
	row.add_child(well)
	_list = Apps.scroll_column(well, 6)
	var paper := UI.panel("paper")
	paper.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(paper)
	_page = Apps.scroll_column(paper, 14, true)
	_page.add_child(UI.label("Choose a message.", 24, UI.INK_SOFT))
	_refresh()
	var fresh := arrived().filter(func(m: Dictionary) -> bool: return not (m.id in Profile.mail_read))
	if not fresh.is_empty():
		_read(fresh[-1])
	return win


func _refresh() -> void:
	Apps.refill(_list, _fill)


func _fill() -> void:
	var messages := arrived()
	messages.reverse()
	for message: Dictionary in messages:
		var is_unread: bool = not (message.id in Profile.mail_read)
		var row := UI.row(10)
		var words := UI.column(0)
		words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		for spec: Array in [[message.subject, 22, UI.INK, "bold" if is_unread else "medium"], [message.from, 19, UI.INK_SOFT, "regular"]]:
			var line := UI.label(spec[0], spec[1], spec[2], spec[3])
			line.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
			words.add_child(line)
		row.add_child(words)
		if is_unread:
			row.add_child(FilesWindow.new_tag())
		_list.add_child(Apps.list_button(row, _read.bind(message), message.id == _open_id))


func _read(message: Dictionary) -> void:
	_open_id = message.id
	FilesWindow.mark_read(message.id)
	UI.clear(_page)
	for field: Array in [["From", message.from], ["To", "night.desk"], ["Subject", message.subject]]:
		var row := UI.row(16)
		var key := UI.label(field[0], 21, UI.INK_SOFT)
		key.custom_minimum_size.x = 84
		row.add_child(key)
		var value := UI.label(field[1], 23, UI.INK, "bold")
		value.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		value.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(value)
		_page.add_child(row)
	var rule := ColorRect.new()
	rule.color = UI.PUTTY_DARK
	rule.custom_minimum_size.y = 2
	_page.add_child(rule)
	var body := UI.label(message.body, 25)
	body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_page.add_child(body)
	_refresh.call_deferred()
