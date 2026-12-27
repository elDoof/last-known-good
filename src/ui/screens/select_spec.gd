class_name SelectSpec
extends VBoxContainer
## The catalogue text for one machine: what it is, what it does, what comes in the box and its service record.

signal peek(card: String, from: Control)
signal unpeek

const THUMB := Vector2(68, 40)
const UNLOCK_WORDS := {"best_act": "Furthest act", "elites": "Elites defeated", "tasks_started": "Installed so far", "runs_won": "Runs won",
	"max_corrupted": "Most corrupted cards held at once"}

var _width := 500.0


static func make(width: float) -> SelectSpec:
	var out := SelectSpec.new()
	out._width = width
	out.custom_minimum_size.x = width
	out.add_theme_constant_override("separation", 8)
	return out


func show_machine(id: String) -> void:
	UI.clear(self)
	var info := Content.character(id)
	var story: Dictionary = Content.story.get("characters", {}).get(id, {})
	var is_open := Profile.is_unlocked(id)
	_heading(info, story, is_open)
	if not is_open:
		_how_to_get(info)
	_does(info)
	if is_open:
		_in_the_box(id, info)
		_record(id)
	else:
		_stamped()


func _heading(info: Dictionary, story: Dictionary, is_open: bool) -> void:
	var top := UI.row(10)
	top.add_child(UI.label(str(info.title), 46, UI.INK, "heavy"))
	top.add_child(UI.spacer())
	var health := UI.row(8)
	health.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	health.add_child(UI.icon_rect("ui/integrity", 30))
	health.add_child(UI.label(str(int(info.hp)), 32, UI.INK, "bold"))
	Tips.attach(health, [Glossary.entry("Integrity")])
	top.add_child(health)
	add_child(top)
	if not is_open:
		add_child(_censored())
		return
	add_child(UI.rich("[i]%s[/i]" % story.get("select_line", ""), 22, UI.TEAL.darkened(0.38), _width))
	add_child(UI.rich(str(story.get("bio", "")), 21, UI.INK_SOFT, _width))


## Where the description would be.
func _censored() -> Control:
	var out := Control.new()
	out.custom_minimum_size = Vector2(_width, 116)
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	out.draw.connect(func() -> void:
		for i in 4:
			out.draw_rect(Rect2(0, 6 + i * 28, _width * [0.96, 0.90, 0.98, 0.52][i], 19), UI.INK))
	return out


func _rule(title: String) -> void:
	var out := Control.new()
	out.custom_minimum_size = Vector2(_width, 30)
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	out.draw.connect(func() -> void:
		out.draw_line(Vector2(0, 3), Vector2(out.size.x, 3), UI.INK, 2.0)
		out.draw_string(UI.font("mono"), Vector2(0, 27), title, HORIZONTAL_ALIGNMENT_LEFT, -1, UI.fs(22), UI.tone(UI.INK_SOFT)))
	add_child(out)


func _does(info: Dictionary) -> void:
	_rule("WHAT IT DOES")
	add_child(UI.rich("[b]%s.[/b] %s" % [info.passive, info.passive_text], 23, UI.INK, _width))


# --- In the box -------------------------------------------------------------------------------------

func _in_the_box(id: String, info: Dictionary) -> void:
	_rule("IN THE BOX")
	var list := UI.column(4)
	for card: String in info.deck:
		var def := Content.card(card)
		var text := CardText.describe(CardInst.create(def, -1)).replace("[/b]\n", "[/b]. ").replace("\n", " ")
		var row := _item(int(info.deck[card]), _art(def), def.name, text, _show_deck.bind(info))
		_peeks(row, card)
		list.add_child(row)
	var part := Content.hardware("starter_" + id) if Content.hardware_defs.has("starter_" + id) else null
	if part != null:
		var row := _item(1, _part_picture(part), part.name, CardText.describe_hardware(part), Callable())
		Tips.attach(row, [{"title": part.name, "body": CardText.describe_hardware(part), "flavor": part.flavor, "icon": "hardware/" + part.id}])
		list.add_child(row)
	add_child(list)


func _peeks(control: Control, card: String) -> void:
	for on: Signal in [control.mouse_entered, control.focus_entered]:
		on.connect(func() -> void: peek.emit(card, control))
	for off: Signal in [control.mouse_exited, control.focus_exited]:
		off.connect(func() -> void: unpeek.emit())


func _item(count: int, picture: Control, title: String, text: String, action: Callable) -> Button:
	var row := UI.row(12)
	var many := UI.label("%d x" % count, 22, UI.INK if count > 1 else UI.INK_SOFT, "mono")
	many.custom_minimum_size.x = 40
	many.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(many)
	row.add_child(picture)
	var words := UI.column(-3)
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	words.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	words.mouse_filter = Control.MOUSE_FILTER_IGNORE
	words.add_child(UI.label(title, 22, UI.INK, "bold"))
	words.add_child(UI.rich(text, 19, UI.INK_SOFT))
	row.add_child(words)
	var out := Apps.list_button(row, action if action.is_valid() else func() -> void: pass)
	(out.get_theme_stylebox("normal") as BevelBox).outline = 1.6  # Thinner lines come and go at 1280x720.
	return out


static func _art(def: CardDef) -> Control:
	var frame := PanelContainer.new()
	var edge := BevelBox.make(BevelBox.Look.FLAT, UI.TYPE_COLORS.get(def.type, UI.PUTTY_DARK), 0.0, Vector2(4, 4))
	frame.add_theme_stylebox_override("panel", edge)
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var picture := TextureRect.new()
	picture.texture = CardFace.art_for(def.id)
	if picture.texture == null:
		picture.texture = UI.icon("ui/type_" + def.type)
	picture.custom_minimum_size = THUMB
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	picture.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.add_child(picture)
	return frame


static func _part_picture(part: HardwareDef) -> Control:
	var icon := UI.icon_rect("hardware/" + part.id, THUMB.y + 8.0)
	icon.custom_minimum_size.x = THUMB.x + 8.0
	icon.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return icon


func _show_deck(info: Dictionary) -> void:
	var cards := []
	for card: String in info.deck:
		for i in int(info.deck[card]):
			cards.append(CardInst.create(Content.card(card), -1))
	unpeek.emit()
	DeckView.open("STARTING DECK", cards, {"sort": false})


func _record(id: String) -> void:
	_rule("SERVICE RECORD")
	var track := RankTrack.make(id, int(Profile.xp.get(id, 0)), _width, 40.0)
	track.peek.connect(func(card: String, from: Control) -> void: peek.emit(card, from))
	track.unpeek.connect(func() -> void: unpeek.emit())
	add_child(track)


# --- Not found yet ----------------------------------------------------------------------------------

func _how_to_get(info: Dictionary) -> void:
	_rule("NOT IN STOCK. TO GET IT")
	add_child(UI.rich("[b]%s[/b]" % info.unlock_text, 26, UI.INK, _width))
	var need: Dictionary = info.get("unlock", {})
	for option: Dictionary in need.get("any", [need]):
		add_child(_progress(option))


func _stamped() -> void:
	var room := Control.new()
	room.custom_minimum_size = Vector2(_width, 300)
	room.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var stamp := RubberStamp.make("OUT OF STOCK", 48)
	stamp.position = (room.custom_minimum_size - stamp.size) * 0.5 + Vector2(0, 20)
	room.add_child(stamp)
	add_child(room)


func _progress(option: Dictionary) -> Control:
	var goal := int(option.gte)
	var have := mini(goal, maxi(Profile.stat(option.stat), 1 if option.stat == "best_act" else 0))
	var col := UI.column(3)
	var line := UI.row(8)
	line.add_child(UI.label(UNLOCK_WORDS.get(option.stat, "So far"), 21, UI.INK_SOFT))
	line.add_child(UI.spacer())
	line.add_child(UI.label("%d of %d" % [have, goal], 22, UI.INK, "mono"))
	col.add_child(line)
	var bar := ProgressBar.new()
	bar.max_value = goal
	bar.value = have
	bar.show_percentage = false
	bar.custom_minimum_size = Vector2(_width, 22)
	bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.add_child(bar)
	return col
