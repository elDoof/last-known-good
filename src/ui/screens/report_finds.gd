class_name ReportFinds
extends Control
## What a run has added to the game, shown one window at a time: machines, cards and parts, new modes, certificates.

signal finished

const WIDTH := 580.0
const CARD_SCALE := 0.86
const CERTIFICATES_PER_PAGE := 4

var pages: Array = []       ## Dictionaries with a "kind" and what it needs.
var at := -1
var next_button: Button
var _window: OsWindow


static func make(data: Dictionary) -> ReportFinds:
	var out := ReportFinds.new()
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	out.pages = plan(data)
	return out


## Turns the result of Profile.finish_run into pages, the biggest news first.
static func plan(data: Dictionary) -> Array:
	var run: RunState = data.run
	var result: Dictionary = data.get("result", {})
	var out := []
	for id: String in result.get("characters", []):
		out.append({"kind": "machine", "id": id})
	for id: String in result.get("unlocked", []):
		out.append({"kind": "card" if Content.cards.has(id) else "part", "id": id})
	if bool(data.get("won", false)):
		if Profile.stat("runs_won") == 1:
			out.append({"kind": "endless"})
		var opened := opened_level(run)
		if opened > 0:
			out.append({"kind": "level", "level": opened})
	var earned: Array = result.get("achievements", [])
	for i in range(0, earned.size(), CERTIFICATES_PER_PAGE):
		out.append({"kind": "certificates", "list": earned.slice(i, i + CERTIFICATES_PER_PAGE)})
	return out


## The Deprecation Level that this win has made available, or 0 when it was there before.
static func opened_level(run: RunState) -> int:
	var next := run.level + 1
	if next > Content.levels.size() or Profile.max_level(run.character) != next:
		return 0
	var earlier := Profile.history.slice(1).any(func(old: Dictionary) -> bool: return old.won and old.character == run.character and int(old.level) >= run.level)
	return 0 if earlier else next


func start() -> void:
	at = -1
	advance()


func advance() -> void:
	at += 1
	if is_instance_valid(_window):
		remove_child(_window)
		_window.queue_free()
	_window = null
	if at >= pages.size():
		finished.emit()
		return
	_open(pages[at])


func skip_all() -> void:
	at = pages.size()
	advance()


func is_open() -> bool:
	return is_instance_valid(_window)


# --- One window -------------------------------------------------------------------------------------

func _open(page: Dictionary) -> void:
	var is_paper := str(page.kind) == "certificates"
	_window = OsWindow.make(_title_of(page), Vector2(WIDTH, 0), "ui/app_certificates" if is_paper else "ui/info_light", false)
	add_child(_window)
	call("_show_" + str(page.kind), _window.body, page)
	var row := UI.row(10)
	row.add_child(UI.label("%d of %d" % [at + 1, pages.size()], 22, UI.INK_SOFT, "mono"))
	row.add_child(UI.spacer())
	if at < pages.size() - 1:
		row.add_child(UI.button("Skip the rest", skip_all, "quiet"))
	next_button = UI.button("Next" if at < pages.size() - 1 else "Good", advance, "primary")
	next_button.custom_minimum_size.x = 130
	row.add_child(next_button)
	_window.body.add_child(row)
	_place.call_deferred()
	Audio.play("achievement" if is_paper else ("reward" if page.kind == "machine" else "hardware_get"))


func _place() -> void:
	if not is_instance_valid(_window):
		return
	_window.reset_size()
	_window.position = Vector2((size.x - _window.size.x) * 0.5, maxf(20.0, (size.y - _window.size.y) * 0.5))
	UI.snap_in(_window)
	if next_button.is_inside_tree():
		next_button.grab_focus()


static func _title_of(page: Dictionary) -> String:
	match str(page.kind):
		"machine": return "FOUND NEW HARDWARE"
		"card": return "NEW CARD IN CIRCULATION"
		"part": return "NEW PART IN CIRCULATION"
		"level": return "NEW DEPRECATION LEVEL"
		"endless": return "NEW MODE"
	return "CERTIFICATE" if page.list.size() == 1 else "CERTIFICATES"


static func _say(body: VBoxContainer, title: String, text: String) -> void:
	if title != "":
		body.add_child(UI.label(title, 34, UI.INK, "bold"))
	body.add_child(UI.rich(text, 23, UI.INK, WIDTH - 60.0))


func _show_machine(body: VBoxContainer, page: Dictionary) -> void:
	var info := Content.character(page.id)
	var frame := PanelContainer.new()
	frame.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.SUNKEN, UI.INK, 4.0, Vector2(4, 4)))
	var picture := MachineStudio.portrait(page.id, false)
	picture.custom_minimum_size = Vector2(0, 330)
	frame.add_child(picture)
	body.add_child(frame)
	body.add_child(UI.label(str(info.name), 46, UI.INK, "display"))
	var story: Dictionary = Content.story.get("characters", {}).get(page.id, {})
	_say(body, "", "%s. [i]%s[/i]\nA new machine, ready to start a run." % [info.title, story.get("select_line", "")])


func _show_card(body: VBoxContainer, page: Dictionary) -> void:
	var centre := CenterContainer.new()
	var card := CardView.make_def(page.id, false, false, CARD_SCALE)
	card.focus_mode = Control.FOCUS_NONE
	centre.add_child(card)
	body.add_child(centre)
	var def := Content.card(page.id)
	var whose: String = " for %s" % Content.character(def.char).name if Content.characters.has(def.char) else ""
	_say(body, "", "[b]%s[/b] can now turn up%s in rewards and shops." % [def.name, whose])


func _show_part(body: VBoxContainer, page: Dictionary) -> void:
	var def := Content.hardware(page.id)
	var row := UI.row(20)
	var icon := UI.icon_rect("hardware/" + def.id, 128)
	icon.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	row.add_child(icon)
	var words := UI.column(6)
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	words.add_child(UI.label(def.name, 32, UI.INK, "bold"))
	words.add_child(UI.rich(CardText.describe_hardware(def), 23, UI.INK, 370))
	if def.flavor != "":
		words.add_child(UI.rich("[i]%s[/i]" % def.flavor, 21, UI.INK_SOFT, 370))
	row.add_child(words)
	body.add_child(row)
	_say(body, "", "It can now turn up in crates, shops and with elites.")


func _show_level(body: VBoxContainer, page: Dictionary) -> void:
	var entry: Dictionary = Content.levels[int(page.level) - 1]
	var row := UI.row(20)
	var glass := UI.panel("glass")
	var number := UI.label(str(int(page.level)), 88, UI.AMBER, "mono")
	number.custom_minimum_size = Vector2(110, 0)
	number.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	glass.add_child(number)
	row.add_child(glass)
	var words := UI.column(6)
	words.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	words.add_child(UI.label(str(entry.name), 32, UI.INK, "bold"))
	words.add_child(UI.rich(str(entry.desc), 23, UI.INK, 370))
	row.add_child(words)
	body.add_child(row)


func _show_endless(body: VBoxContainer, _page: Dictionary) -> void:
	var row := UI.row(20)
	row.add_child(UI.icon_rect("ui/app_endless", 112))
	var words := UI.column(6)
	words.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	words.add_child(UI.label("Endless", 32, UI.INK, "bold"))
	words.add_child(UI.rich("After act 3 it starts again, and the enemies have been practising. It is on the order form when you choose a machine.", 23, UI.INK, 370))
	row.add_child(words)
	body.add_child(row)


func _show_certificates(body: VBoxContainer, page: Dictionary) -> void:
	for entry: Dictionary in page.list:
		var slip := UI.panel("paper")
		var row := UI.row(16)
		row.add_child(UI.icon_rect("ui/app_certificates", 56))
		var words := UI.column(0)
		words.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		words.add_child(UI.label(str(entry.name), 27, UI.INK, "bold"))
		words.add_child(UI.rich(str(entry.desc), 21, UI.INK_SOFT, WIDTH - 180.0))
		row.add_child(words)
		slip.add_child(row)
		body.add_child(slip)
