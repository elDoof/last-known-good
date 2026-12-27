class_name SelectOrder
extends PanelContainer
## The order form: where the run starts, at which Deprecation Level, how long it goes on, and the start button.
## The Deprecation rules are the small print.

signal start_requested

const PAD := Vector2(22, 18)
const SEED_LETTERS := 24
const SAMPLES := {"motherboard": "pcb", "junkyard": "rust"}  ## What each region is made of.
const SAMPLE_HEIGHT := 54.0
const START_TEXT_MAX := 36   ## Larger letters would push the form off the page.

var region := "motherboard"
var level := 0
var _wanted := 0  ## The level that was asked for. A machine may allow less, and the next one more again.
var endless := false
var start_button: Button
var _character := ""
var _width := 420.0
var _rule_text: RichTextLabel
var _level_glass: Label
var _level_name: Label
var _down: Button
var _up: Button
var _print: VBoxContainer
var _scroll: ScrollContainer
var _regions := {}  ## Region id to its button.
var _length: ChoiceRow
var _length_text: RichTextLabel
var _seed: LineEdit


static func make(width: float, choices := {}) -> SelectOrder:
	var out := SelectOrder.new()
	out._width = width
	out.region = str(choices.get("region", "motherboard"))
	out._wanted = int(choices.get("level", 0))
	out.endless = bool(choices.get("endless", false)) and endless_open()
	out.custom_minimum_size.x = width
	out.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.FLAT, UI.tone(UI.PAPER).lerp(UI.YELLOWED, 0.20), 0.0, PAD))
	out._build()
	return out


## Endless mode needs somebody who has seen where a run normally stops.
static func endless_open() -> bool:
	return Profile.stat("runs_won") > 0 or Profile.flags.has("unlock_all")


func _inner() -> float:
	return _width - PAD.x * 2.0


func _build() -> void:
	(get_theme_stylebox("panel") as BevelBox).outline = 0.0
	var col := UI.column(8)
	add_child(col)
	var head := UI.row(8)
	head.add_child(UI.label("ORDER FORM", 22, UI.INK, "mono"))
	head.add_child(UI.spacer())
	head.add_child(UI.label("No. %04d" % (Profile.stat("runs") + 1), 22, UI.OXBLOOD, "mono"))
	col.add_child(head)
	_build_regions(col)
	_build_level(col)
	_build_length(col)
	_build_seed(col)
	start_button = UI.button("START THE RUN", func() -> void: start_requested.emit(), "primary", "ui/app_run")
	start_button.custom_minimum_size.y = 88
	start_button.add_theme_font_size_override("font_size", mini(UI.fs(34), START_TEXT_MAX))
	start_button.add_theme_constant_override("icon_max_width", 48)
	start_button.add_theme_constant_override("h_separation", 14)
	col.add_child(UI.spacer(2))
	col.add_child(start_button)


static func _heading(text: String) -> Label:
	return UI.label(text, 24, UI.INK, "bold")


# --- Start in ---------------------------------------------------------------------------------------

## Two samples of material, as for a sofa.
func _build_regions(col: VBoxContainer) -> void:
	col.add_child(_heading("Start in"))
	var row := UI.row(8)
	for id: String in RunFlow.ACT1_REGIONS:
		var button := Apps.list_button(_sample(id), _set_region.bind(id))
		button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_regions[id] = button
		row.add_child(button)
	col.add_child(row)
	_rule_text = UI.rich("", 20, UI.INK_SOFT, _inner())
	_rule_text.custom_minimum_size.y = UI.fs(20) * 2.7
	col.add_child(_rule_text)
	_set_region(region if _regions.has(region) else str(RunFlow.ACT1_REGIONS[0]))


func _sample(id: String) -> Control:
	var col := UI.column(2)
	var cloth := TextureRect.new()
	cloth.texture = load("res://assets/textures/%s_albedo.webp" % SAMPLES.get(id, "plastic"))
	cloth.custom_minimum_size.y = SAMPLE_HEIGHT
	cloth.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	cloth.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	cloth.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.add_child(cloth)
	var label := UI.label(str(Content.region(id).name).capitalize().trim_prefix("The "), 22, UI.INK, "bold")
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.clip_text = true
	col.add_child(label)
	return col


func _set_region(id: String) -> void:
	region = id
	var info := Content.region(id)
	_rule_text.text = "[b]%s.[/b] %s" % [info.rule, info.rule_text]
	for other: String in _regions:
		var is_on := other == id
		var pad := Vector2(12, 8)
		var idle := BevelBox.make(BevelBox.Look.SUNKEN if is_on else BevelBox.Look.RAISED, UI.AMBER.lerp(UI.PAPER, 0.25) if is_on else UI.tone(UI.PUTTY), 3.0, pad)
		Apps.skin(_regions[other], idle, idle if is_on else BevelBox.make(BevelBox.Look.RAISED, UI.PUTTY_LIGHT, 3.0, pad))


# --- Deprecation Level ------------------------------------------------------------------------------

func _build_level(col: VBoxContainer) -> void:
	col.add_child(_heading("Deprecation Level"))
	var row := UI.row(8)
	_down = _arrow("ui/arrow_left", -1)
	row.add_child(_down)
	var glass := UI.panel("glass")
	glass.custom_minimum_size = Vector2(76, 52)
	_level_glass = UI.label("0", 33, UI.AMBER, "mono")
	_level_glass.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	glass.add_child(_level_glass)
	row.add_child(glass)
	_up = _arrow("ui/arrow_right", 1)
	row.add_child(_up)
	_level_name = UI.label("", 23, UI.INK, "bold")
	_level_name.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_level_name.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_level_name.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_level_name.custom_minimum_size.x = 90
	_level_name.add_theme_constant_override("line_spacing", -4)
	row.add_child(_level_name)
	col.add_child(row)
	_scroll = ScrollContainer.new()
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.custom_minimum_size.y = 96
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_print = UI.column(3)
	_print.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scroll.add_child(_print)
	col.add_child(_scroll)


func _arrow(icon: String, by: int) -> Button:
	var out := UI.button("", func() -> void: set_level(level + by), "normal", icon)
	out.custom_minimum_size = Vector2(56, 52)
	return out


## Shows what this machine may be ordered with. A locked one cannot be ordered at all.
func show_machine(id: String) -> void:
	_character = id
	var is_open := Profile.is_unlocked(id)
	start_button.disabled = not is_open
	start_button.text = "START THE RUN" if is_open else "NOT IN STOCK"
	start_button.icon = UI.icon("ui/app_run" if is_open else "ui/lock")
	_show_level()


func set_level(value: int) -> void:
	_wanted = clampi(value, 0, Profile.max_level(_character))
	_show_level()


func _show_level() -> void:
	var top := Profile.max_level(_character)
	level = clampi(_wanted, 0, top)
	_down.disabled = level == 0
	_up.disabled = level >= top
	_level_glass.text = str(level)
	_level_name.text = str(Content.levels[level - 1].name) if level > 0 else "As supplied"
	UI.clear(_print)
	for entry: Dictionary in Content.levels:
		_print.add_child(_clause(entry, top))
	_show_newest.call_deferred()


## Scrolls the small print so that the rule just added can be read.
func _show_newest() -> void:
	if level > 0 and _print.get_child_count() >= level:
		_scroll.ensure_control_visible(_print.get_child(level - 1))


## One rule: in full when it applies, by name when it does not, and with a lock when it cannot yet.
func _clause(entry: Dictionary, top: int) -> Control:
	var number := int(entry.level)
	var row := UI.row(8)
	var mark := UI.label(str(number), 22, UI.OXBLOOD if number <= level else UI.INK_SOFT, "mono")
	mark.custom_minimum_size.x = 26
	mark.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	row.add_child(mark)
	var text := str(entry.desc) if number <= level else "%s" % entry.name
	if number == top + 1:
		text = "[i]%s. %s[/i]" % [entry.name, "Win on level %d first." % top if top > 0 else "Win a run first."]
	var body := UI.rich(text, 20, UI.INK if number <= level else UI.INK_SOFT)
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(body)
	if number > top:
		row.modulate.a = 0.75
		row.add_child(UI.icon_rect("ui/lock", 20))
		return row
	row.mouse_filter = Control.MOUSE_FILTER_STOP
	row.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	row.gui_input.connect(func(event: InputEvent) -> void:
		if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			Audio.play("ui_click")
			set_level(number - 1 if number == level else number))
	return row


# --- Length and seed --------------------------------------------------------------------------------

func _build_length(col: VBoxContainer) -> void:
	if not endless_open():
		col.add_child(UI.rich("[i]Endless runs open with your first win.[/i]", 20, UI.INK_SOFT, _inner()))
		return
	_length = ChoiceRow.make([[false, "Three acts"], [true, "Endless", "ui/app_endless"]], endless, (_inner() - 4.0) * 0.5, 22)
	_length.chosen.connect(_set_length)
	col.add_child(_length)
	_length_text = UI.rich("", 20, UI.INK_SOFT, _inner())
	col.add_child(_length_text)
	_set_length(endless)


func _set_length(on: bool) -> void:
	endless = on
	_length_text.visible = on
	_length_text.text = "After act 3 it starts again. Each time round, enemies have %d%% more Integrity and deal %d%% more damage." % [roundi(RunState.LOOP_HP * 100.0), roundi(RunState.LOOP_DAMAGE * 100.0)]


func _build_seed(col: VBoxContainer) -> void:
	var row := UI.row(10)
	var label := _heading("Seed")
	label.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(label)
	_seed = LineEdit.new()
	_seed.placeholder_text = "any"
	_seed.max_length = SEED_LETTERS
	_seed.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_seed.add_theme_font_size_override("font_size", UI.fs(22))
	_seed.select_all_on_focus = true
	Tips.attach(_seed, Tips.simple("Seed", "The same seed gives the same map, fights and finds. Numbers or words. Leave it empty for a new one."))
	row.add_child(_seed)
	col.add_child(row)


## 0 stands for a random seed. Words work too, and always give the same number.
static func seed_from(text: String) -> int:
	var clean := text.strip_edges()
	if clean == "":
		return 0
	return maxi(1, clean.to_int()) if clean.is_valid_int() and not clean.begins_with("-") else maxi(1, clean.to_lower().hash())


func options() -> Dictionary:
	return {"region": region, "level": level, "endless": endless, "seed": seed_from(_seed.text)}


# --- Drawing ----------------------------------------------------------------------------------------

## A dashed line to cut along, and the marks a hole punch would leave.
func _draw() -> void:
	var corners := [Vector2.ZERO, Vector2(size.x, 0), size, Vector2(0, size.y)]
	for i in 4:
		draw_dashed_line(corners[i], corners[(i + 1) % 4], UI.INK, 2.0, 9.0)
