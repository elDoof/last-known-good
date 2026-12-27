class_name RunBar
extends PanelContainer
## The strip along the top during a run: who you are, Integrity, scrap, disks, hardware, deck, map, menu.

## How to tell machines of one kind apart, by how many of them there are.
const PLACES := {2: ["left", "right"], 3: ["left", "middle", "right"], 4: ["first", "second", "third", "last"]}

var _name: Label
var _hp: Label
var _scrap: Label
var _disks: HBoxContainer
var _hardware: HBoxContainer
var _deck: Button
var _floor: Label
var _icons := {}  ## Hardware id: PartIcon.
var _buttons: Array[Button] = []
var _came_from: Control  ## What was selected before the top bar was.


func _init() -> void:
	set_anchors_preset(Control.PRESET_TOP_WIDE)
	add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.RAISED, UI.PUTTY, 3.0, Vector2(16, 6)))


func _ready() -> void:
	var row := UI.row(16)
	add_child(row)
	_name = UI.label("", 24, UI.INK, "mono")
	row.add_child(_name)
	_hp = _counter(row, "ui/integrity", "Integrity")
	_scrap = _counter(row, "ui/scrap", "")
	Tips.attach(_scrap.get_parent(), Tips.simple("Scrap", "Money. Vendors take it. So do some other people.", "ui/scrap"))
	KeyCap.attach(row, "top_bar").size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_disks = UI.row(4)
	row.add_child(_disks)
	var scroll := ScrollContainer.new()
	scroll.follow_focus = true
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	scroll.custom_minimum_size.y = 50
	_hardware = UI.row(4)
	scroll.add_child(_hardware)
	row.add_child(scroll)
	_floor = UI.label("", 20, UI.INK_SOFT, "mono")
	row.add_child(_floor)
	_deck = UI.button("0", _show_deck, "normal", "ui/deck")
	Tips.attach(_deck, func() -> Array: return Tips.simple("Your deck (%s)" % Controls.key_name("view_deck"), "Every card you own on this run."))
	row.add_child(_deck)
	var map := UI.button("", _show_map, "normal", "ui/node_event")
	Tips.attach(map, func() -> Array: return Tips.simple("Network map (%s)" % Controls.key_name("view_map"), "See what is ahead."))
	row.add_child(map)
	var menu := UI.button("", _show_menu, "normal", "ui/app_settings")
	Tips.attach(menu, Tips.simple("Menu", "Settings, save and quit."))
	row.add_child(menu)
	_buttons = [_deck, map, menu]
	Game.run_changed.connect(refresh)
	Game.screen_changed.connect(func(_n: String) -> void: refresh())
	refresh()


func _counter(row: HBoxContainer, icon: String, term: String) -> Label:
	var box := UI.row(6)
	box.add_child(UI.icon_rect(icon, 32))
	var label := UI.label("", 25, UI.INK, "bold")
	box.add_child(label)
	row.add_child(box)
	if term != "":
		Tips.attach(box, [Glossary.entry(term)])
	return label


func refresh() -> void:
	var run := Game.run
	if run == null or not is_inside_tree():
		return
	_name.text = str(Content.character(run.character).name)
	refresh_hp()
	_scrap.text = str(run.scrap)
	_deck.text = str(run.deck.size())
	_floor.text = "ACT %d%s" % [mini(run.act, 3), "  DL %d" % run.level if run.level > 0 else ""]
	var selected := stops().find(get_viewport().gui_get_focus_owner())
	_refresh_disks(run)
	_refresh_hardware(run)
	if selected >= 0:
		(stops()[mini(selected, stops().size() - 1)] as Control).grab_focus(Controls.last_was_mouse)


## In a fight this follows what has been shown so far. The rules are already ahead of the animation.
func refresh_hp() -> void:
	var hp := Game.run.hp
	var battle := Game.main.current as BattleScreen
	if battle != null and battle.plates.has(0):
		hp = (battle.plates[0] as UnitPlate).hp
	_hp.text = "%d/%d" % [maxi(0, hp), Game.run.max_hp]


func _refresh_disks(run: RunState) -> void:
	UI.clear(_disks)
	for i in run.disk_slots():
		var button := Button.new()
		button.custom_minimum_size = Vector2(46, 46)
		button.disabled = i >= run.disks.size()
		button.add_theme_stylebox_override("disabled", BevelBox.make(BevelBox.Look.SUNKEN, UI.PUTTY.darkened(0.2), 2.0, Vector2(4, 4)))
		button.add_theme_stylebox_override("normal", BevelBox.make(BevelBox.Look.RAISED, UI.PUTTY, 2.0, Vector2(3, 3)))
		button.expand_icon = true
		if i < run.disks.size():
			var disk := Content.disk(run.disks[i])
			button.icon = UI.icon("disks/" + disk.id)
			button.pressed.connect(_on_disk.bind(i))
			Tips.attach(button, Tips.simple(disk.name, CardText.describe_disk(disk) + "\nSingle use. Select for options."))
		else:
			Tips.attach(button, Tips.simple("Empty drive", "Holds a single-use floppy disk."))
		_disks.add_child(button)


func _refresh_hardware(run: RunState) -> void:
	var shown := {}
	for id: String in _icons:
		shown[id] = int((_icons[id] as PartIcon).count_text())
	UI.clear(_hardware)
	_icons.clear()
	for id: String in run.hardware:
		var icon := PartIcon.make(id)
		_hardware.add_child(icon)
		_icons[id] = icon
		icon.show_count(shown.get(id, run.counted(id)))
	var battle := Game.main.current as BattleScreen
	if battle == null or battle.is_up_to_date():
		refresh_counts()


## Like Integrity, the counters of the parts wait for the animation.
func refresh_counts() -> void:
	for id: String in _icons:
		(_icons[id] as PartIcon).show_count(Game.run.counted(id))


## A piece of hardware did something.
func pulse(id: String) -> void:
	if _icons.has(id):
		(_icons[id] as PartIcon).pulse()


func _on_disk(slot: int) -> void:
	var run := Game.run
	var disk := Content.disk(run.disks[slot])
	var battle := Game.main.current as BattleScreen
	var options := []
	if battle != null and disk.target == "enemy":
		var foes := battle._target_list().map(battle.combat.unit)
		for i in foes.size():
			options.append(["Use on " + _target_name(foes, i), _use.bind(battle, slot, foes[i].uid), "primary"])
	elif battle != null:
		options.append(["Use", _use.bind(battle, slot), "primary"])
	options.append(["Throw away", _throw_disk.bind(slot)])
	options.append(["Keep", Callable()])
	OsWindow.ask(disk.name, CardText.describe_disk(disk), options, "disks/" + disk.id)


## Back to the cards after that, for everyone who does not simply point at one.
func _use(battle: BattleScreen, slot: int, target := -1) -> void:
	battle.use_disk(slot, target)
	if not Controls.last_was_mouse:
		_give_back()


static func _target_name(foes: Array, i: int) -> String:
	var foe: Unit = foes[i]
	var same := foes.filter(func(other: Unit) -> bool: return other.name == foe.name)
	return "%s, %s" % [foe.name, PLACES[same.size()][same.find(foe)]] if PLACES.has(same.size()) else foe.name


func _throw_disk(slot: int) -> void:
	if slot < Game.run.disks.size():
		Game.run.disks.remove_at(slot)
		Game.save()


func _show_deck() -> void:
	DeckView.open("YOUR DECK", Game.run.deck)


func _show_map() -> void:
	if Game.main.current.has_method("is_map"):
		return
	if ResourceLoader.exists("res://src/ui/screens/map_view.gd"):
		(load("res://src/ui/screens/map_view.gd") as GDScript).call("open_window")


func _show_menu() -> void:
	if ResourceLoader.exists("res://src/ui/screens/pause_menu.gd"):
		(load("res://src/ui/screens/pause_menu.gd") as GDScript).call("open")


# --- Keyboard and controller ------------------------------------------------------------------------

## Everything up here that can be selected, from left to right.
func stops() -> Array:
	var full := _disks.get_children().filter(func(drive: Button) -> bool: return not drive.disabled)
	return full + _hardware.get_children() + _buttons


func enter() -> void:
	_came_from = get_viewport().gui_get_focus_owner()
	(stops()[0] as Control).grab_focus()


func _give_back() -> void:
	if is_instance_valid(_came_from) and _came_from.is_visible_in_tree():
		_came_from.grab_focus()
	else:
		Game.main.current.grab_first_focus()


func _input(event: InputEvent) -> void:
	if not visible or OsWindow.any_open():
		return
	var all := stops()
	var selected := get_viewport().gui_get_focus_owner()
	var at := all.find(selected)
	if at < 0:
		return
	var step := Controls.direction(event)
	# After a click up here nothing looks selected, so Escape is meant for the menu.
	var is_leaving := event.is_action_pressed("ui_cancel") and selected.has_focus(true)
	if step.x != 0:
		(all[posmod(at + step.x, all.size())] as Control).grab_focus()
	elif step == Vector2i.DOWN or is_leaving or event.is_action_pressed("top_bar"):
		_give_back()
	else:
		return
	get_viewport().set_input_as_handled()


## On a screen with nothing left above, up leads here.
func _is_way_up(event: InputEvent) -> bool:
	var at := get_viewport().gui_get_focus_owner()
	return Controls.direction(event) == Vector2i.UP and at != null and Game.main.current.is_ancestor_of(at)


func _unhandled_input(event: InputEvent) -> void:
	if not visible or Game.run == null:
		return
	if event.is_action_pressed("pause"):
		_show_menu()
	elif OsWindow.any_open():
		return
	elif event.is_action_pressed("view_deck"):
		_show_deck()
	elif event.is_action_pressed("view_map"):
		_show_map()
	elif event.is_action_pressed("top_bar") or _is_way_up(event):
		enter()
	else:
		return
	get_viewport().set_input_as_handled()
