class_name LoreWindow
extends RefCounted
## Opens a recovered file the way it was meant to be read. `LoreWindow.open(id)` works from any screen.

const WIDTH := 980.0
const BODY_MAX := 680.0
const FIND_CHANCE := 0.15  ## After an ordinary fight. Elites and bosses always have a file, while there are unread ones.
const CHROME := 320.0  ## Title bar, headers and buttons around the page.
const ICONS := {"email": "ui/app_mail", "log": "ui/app_stats", "readme": "ui/app_files", "chat": "ui/app_help", "memo": "ui/app_files", "audio": "ui/storage"}
const PROGRAMS := {"email": "POST", "log": "LOG VIEWER", "readme": "NOTES", "chat": "TALK", "memo": "SCANNED PAPER", "audio": "TAPE PLAYER"}


static func open(id: String) -> OsWindow:
	Profile.see("lore", id)
	var item: Dictionary = Content.lore[id]
	var kind := str(item.kind)
	var win := OsWindow.make("%s - %s" % [PROGRAMS.get(kind, "FILE"), item.title], Vector2(WIDTH, 0), ICONS.get(kind, "ui/app_files"))
	win.title_label.clip_text = true
	win.title_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	win.title_label.size_flags_stretch_ratio = 6.0
	match kind:
		"email": _email(win.body, item)
		"log": _log(win.body, item)
		"memo": _memo(win.body, item)
		"audio": _audio(win.body, item)
		"chat": _chat(win.body, item)
		_: _readme(win.body, item)
	var row := UI.row()
	row.alignment = BoxContainer.ALIGNMENT_END
	row.add_child(UI.button("Close", win.close_window, "primary"))
	win.body.add_child(row)
	win.open_modal()
	RunScreen.focus_in_window(win.find_children("*", "KeyScroll", true, false)[0])
	Audio.play("lore_found")
	return win


## A file nobody has read yet, for the loot of a fight, or "". Files change nothing in the run, so they may depend on
## the player's profile.
static func find_unread(run: RunState, tier: String) -> String:
	var rng := run.rng("lore")
	if tier == "event" or (tier == "combat" and rng.randf() > FIND_CHANCE):
		return ""
	var source := tier if tier in ["elite", "boss"] else "random"
	var unread := Content.lore.values().filter(func(item: Dictionary) -> bool:
		return item.get("source", "") == source and not Profile.has_seen("lore", item.id))
	return "" if unread.is_empty() else str(unread[rng.randi() % unread.size()].id)


## A scrolling area that is only as tall as its content needs, up to BODY_MAX.
static func _scroll(content: Control, into: Control, kind := "") -> void:
	var scroll := KeyScroll.new()
	scroll.is_reading = true
	content.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(content)
	# Larger text makes everything around the page taller too.
	var tallest := BODY_MAX - CHROME * maxf(0.0, float(Settings.val("text_scale")) - 1.0)
	var fit := func() -> void: scroll.custom_minimum_size.y = minf(tallest, content.get_combined_minimum_size().y)
	content.minimum_size_changed.connect(fit)
	content.resized.connect(fit)
	if kind == "":
		into.add_child(scroll)
		return
	var frame := UI.panel(kind)
	frame.add_child(scroll)
	into.add_child(frame)


static func _pretty_date(iso: String) -> String:
	const MONTHS := ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
	var parts := iso.split("-")
	if parts.size() != 3:
		return iso
	return "%d %s %s" % [parts[2].to_int(), MONTHS[clampi(parts[1].to_int() - 1, 0, 11)], parts[0]]


static func _plain(text: String, size: int, color := UI.INK, weight := "regular") -> Label:
	var out := UI.label(text, size, color, weight)
	out.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	out.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return out


# --- Email: a header block, then the thread, oldest first --------------------------------------------

static func _email(body: VBoxContainer, item: Dictionary) -> void:
	var text := str(item.body)
	var fields := [["From", str(item.from)], ["Date", _pretty_date(item.date)], ["Subject", str(item.title)]]
	for line in text.split("\n").slice(0, 2):
		if line.begins_with("To: "):
			fields.insert(1, ["To", line.substr(4)])
			text = text.trim_prefix(line + "\n")
		elif line.begins_with("Subject: "):
			fields[-1][1] = line.substr(9)
			text = text.trim_prefix(line + "\n")
	var head := GridContainer.new()
	head.columns = 2
	head.add_theme_constant_override("h_separation", 18)
	head.add_theme_constant_override("v_separation", 2)
	for field: Array in fields:
		var key := UI.label(field[0], 22, UI.INK_SOFT, "mono")
		key.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		key.custom_minimum_size.x = 100
		head.add_child(key)
		head.add_child(UI.label(field[1], 23, UI.INK, "bold"))
	var bar := UI.panel("sunken")
	bar.add_child(head)
	body.add_child(bar)
	var thread := UI.column(18)
	var letters := text.strip_edges().split("\n----\n")
	for i in letters.size():
		var letter := _plain(letters[i].strip_edges(), 25)
		if i == 0:
			thread.add_child(letter)
			continue
		var rule := ColorRect.new()
		rule.color = UI.PUTTY_DARK
		rule.custom_minimum_size.y = 2
		thread.add_child(rule)
		var row := UI.row(16)
		var edge := ColorRect.new()
		edge.color = UI.TEAL if i % 2 else UI.YELLOWED
		edge.custom_minimum_size.x = 6
		row.add_child(edge)
		row.add_child(letter)
		thread.add_child(row)
	_scroll(UI.margin(thread, 14, 10), body, "paper")


# --- Log: amber on glass, times in their own column --------------------------------------------------

static func _log(body: VBoxContainer, item: Dictionary) -> void:
	var lines := UI.column(5)
	lines.add_child(_plain("%s  /  %s" % [item.from, item.date], 22, Color(UI.AMBER, 0.6), "mono"))
	lines.add_child(UI.spacer(6))
	var stamp := RegEx.create_from_string("^(\\d{2}:\\d{2}|\\d{4}-\\d{2}-\\d{2})\\s+(.*)$")
	for line in str(item.body).split("\n"):
		var found := stamp.search(line)
		if found == null:
			var head := line == line.to_upper() and line.strip_edges() != ""
			lines.add_child(_plain(line, 22, UI.PUTTY_LIGHT if head else UI.AMBER, "mono"))
			continue
		var row := UI.row(20)
		var time := UI.label(found.get_string(1), 22, Color(UI.AMBER, 0.55), "mono")
		time.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		row.add_child(time)
		row.add_child(_plain(found.get_string(2), 22, UI.AMBER, "mono"))
		lines.add_child(row)
	_scroll(UI.margin(lines, 10, 8), body, "glass")


# --- Readme: a plain text editor ----------------------------------------------------------------------

static func _readme(body: VBoxContainer, item: Dictionary) -> void:
	var menu := UI.row(26)
	for word: String in ["File", "Edit", "Search", "Help"]:
		menu.add_child(UI.label(word, 22, UI.INK_SOFT))
	menu.add_child(UI.spacer())
	menu.add_child(UI.label("%s, %s" % [item.from, _pretty_date(item.date)], 21, UI.INK_SOFT, "italic"))
	body.add_child(menu)
	var lines := UI.column(4)
	for line in str(item.body).split("\n"):
		var clean := line.strip_edges()
		if clean == "":
			lines.add_child(UI.spacer(8))
		elif clean == clean.to_upper() and clean.length() > 2 and clean.to_lower() != clean:
			lines.add_child(_plain(clean, 22, UI.OXBLOOD, "mono"))
		elif clean.begins_with("- "):
			var row := UI.row(12)
			var dash := UI.label("-", 24, UI.INK_SOFT, "mono")
			dash.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
			row.add_child(dash)
			row.add_child(_plain(clean.substr(2), 24))
			lines.add_child(row)
		else:
			lines.add_child(_plain(line, 24))
	_scroll(UI.margin(lines, 14, 10), body, "paper")


# --- Memo: letterhead, punched holes, a rubber stamp --------------------------------------------------

static func _memo(body: VBoxContainer, item: Dictionary) -> void:
	var sheet := UI.column(12)
	var head := UI.row(20)
	var names := UI.column(0)
	names.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	names.add_child(UI.label("MEMORANDUM", 22, UI.INK_SOFT, "mono"))
	names.add_child(_plain(item.title, 36, UI.INK, "heavy"))
	names.add_child(_plain("%s, %s" % [item.from, _pretty_date(item.date)], 22, UI.INK_SOFT, "italic"))
	head.add_child(names)
	head.add_child(_stamp("FILED"))
	sheet.add_child(head)
	var rule := ColorRect.new()
	rule.color = UI.INK
	rule.custom_minimum_size.y = 3
	sheet.add_child(rule)
	sheet.add_child(_plain(item.body, 25))
	var pad := MarginContainer.new()
	pad.add_theme_constant_override("margin_left", 78)
	for side: String in ["right", "top", "bottom"]:
		pad.add_theme_constant_override("margin_" + side, 24)
	pad.add_child(sheet)
	pad.draw.connect(func() -> void:
		for y: float in [0.22, 0.78]:
			var at := Vector2(32, pad.size.y * y)
			pad.draw_circle(at, 13, Color("#8D836C"))
			pad.draw_circle(at + Vector2(1.5, 2), 11.5, Color("#3A352B"))
		pad.draw_line(Vector2(62, 0), Vector2(62, pad.size.y), Color(UI.OXBLOOD, 0.35), 2.0))
	_scroll(pad, body, "paper")


static func _stamp(text: String) -> Control:
	var out := Control.new()
	out.custom_minimum_size = Vector2(170, 90)
	out.draw.connect(func() -> void:
		out.draw_set_transform(Vector2(85, 45), -0.16)
		out.draw_rect(Rect2(-70, -28, 140, 56), Color(UI.OXBLOOD, 0.75), false, 4.0)
		var font := UI.font("mono")
		var wide := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 33).x
		out.draw_string(font, Vector2(-wide * 0.5, 12), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 33, Color(UI.OXBLOOD, 0.8)))
	return out


# --- Audio: a cassette whose reels turn while you read the transcript ---------------------------------

static func _audio(body: VBoxContainer, item: Dictionary) -> void:
	var deck := CassetteDeck.new()
	deck.label = item.title
	deck.note = _pretty_date(item.date)
	deck.source = item.from
	body.add_child(deck)
	_scroll(UI.margin(_speech(item.body), 14, 10), body, "paper")


## Lines of "NAME: words" with the names in their own column, and [stage directions] in italics.
static func _speech(text: String) -> VBoxContainer:
	const COLORS := [UI.OXBLOOD, UI.SOLDER, UI.TEAL, UI.COPPER]
	var lines := UI.column(9)
	var speakers := []
	var who := RegEx.create_from_string("^([A-Z][A-Z0-9 .']+): (.*)$")
	for line in text.split("\n"):
		if line.strip_edges() == "":
			continue
		var found := who.search(line)
		if found == null:
			lines.add_child(_plain(line, 23, UI.INK_SOFT, "italic" if line.begins_with("[") else "regular"))
			continue
		var name := found.get_string(1)
		if not (name in speakers):
			speakers.append(name)
		var row := UI.row(16)
		var tag := UI.label(name.capitalize(), 22, COLORS[speakers.find(name) % COLORS.size()], "bold")
		tag.custom_minimum_size.x = 150
		tag.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		tag.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		row.add_child(tag)
		row.add_child(_plain(found.get_string(2), 24))
		lines.add_child(row)
	return lines


# --- Chat: bubbles, the first speaker on the left -----------------------------------------------------

static func _chat(body: VBoxContainer, item: Dictionary) -> void:
	var lines := UI.column(10)
	var first := ""
	for line in str(item.body).split("\n"):
		var parts := line.split(": ", true, 1)
		if parts.size() < 2:
			if line.strip_edges() != "":
				lines.add_child(_plain(line, 21, UI.INK_SOFT, "italic"))
			continue
		first = parts[0] if first == "" else first
		var left := parts[0] == first
		var bubble := PanelContainer.new()
		bubble.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.FLAT, UI.PAPER if left else UI.FROST, 0.0, Vector2(16, 8), 4.0))
		var col := UI.column(0)
		col.add_child(UI.label(parts[0], 20, UI.OXBLOOD if left else UI.TEAL.darkened(0.2), "bold"))
		var words := _plain(parts[1], 24)
		words.custom_minimum_size.x = minf(620.0, 60.0 + parts[1].length() * 12.0)
		col.add_child(words)
		bubble.add_child(col)
		bubble.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN if left else Control.SIZE_SHRINK_END
		lines.add_child(bubble)
	_scroll(UI.margin(lines, 14, 12), body, "sunken")
