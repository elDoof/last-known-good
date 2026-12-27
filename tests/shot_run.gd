extends Node
## Screenshots of the screens between fights, for judging them by eye. Run through tools/shot_run.sh.
## Args: output prefix, then key=value: name (a screen, "scenes", "install", "lore", "pause"), region, char, seed, act, and more below.

const SETTLE := 1.4

var _options := {}
var _prefix := ""


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	_prefix = args[0]
	for arg in args.slice(1):
		var pair := arg.split("=")
		_options[pair[0]] = pair[1]
	add_child((load("res://src/main.tscn") as PackedScene).instantiate())
	await get_tree().process_frame
	Settings._values["text_scale"] = float(_option("text_scale", "1.0"))
	for key in _option("set", "").split(",", false):
		Settings._values[key] = true
	var name := _option("name", "map")
	if name == "props":
		var grid := GridContainer.new()
		grid.columns = 5
		Game.main.run_bar.hide()
		Game.main.overlay.add_child(MapDesk.make("motherboard"))
		Game.main.overlay.add_child(grid)
		for id in _option("ids", "").split(","):
			grid.add_child(DeskProp.make(id, 350, 20))
		await _wait(1.0)
		await _snap("props")
	elif name == "scenes":
		await _scenes()
	else:
		await _screen(name)
	get_tree().quit()


func _option(key: String, fallback: String) -> String:
	return str(_options.get(key, fallback))


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _snap(tag: String) -> void:
	await RenderingServer.frame_post_draw
	var path := "%s_%s.png" % [_prefix, tag]
	get_viewport().get_texture().get_image().save_png(path)
	print("saved ", path)


func _scenes() -> void:
	Game.main.run_bar.hide()
	for id in _option("ids", "terminal,alley,shrine,archive,machine,crowd,signal,office,garden,void,water,door").split(","):
		var place := EventScenes.make(id, _option("char", "redline"))
		Game.main.world.add_child(place)
		await _wait(0.7)
		await _snap(id)
		place.queue_free()
		await get_tree().process_frame


func _make_run() -> RunState:
	var run := RunState.create(_option("char", "redline"), int(_option("seed", "7")), int(_option("level", "0")), {"region": _option("region", "motherboard")})
	var act := int(_option("act", "1"))
	if act > 1:
		run.enter_act(act, _option("region", "cooling"))
	for id in _option("hardware", "").split(",", false):
		run.gain_hardware(id)
	for id in _option("disks", "").split(",", false):
		run.disks.append(id)
	for i in int(_option("steps", "0")):
		var open := run.reachable()
		run.travel(open[(i * 7 + 3) % open.size()])
	for i in int(_option("corrupt", "0")):
		run.deck[i % run.deck.size()].corrupted = true
	run.screen = {"type": "map", "shown": _option("arrive", "0") == "0"}
	run.fragments = int(_option("fragments", "0"))
	run.scrap = int(_option("scrap", str(run.scrap)))
	run.hp = int(_option("hp", str(run.hp)))
	Game.run = run
	return run


func _screen(name: String) -> void:
	var run := _make_run()
	match name:
		"reward":
			run.screen = {"type": "reward", "loot": Rewards.for_fight(run, _option("tier", "combat"))}
			if _option("disk", "") != "":
				run.screen.loot.disk = _option("disk", "")
		"route": run.screen = {"type": "route", "options": _option("options", "cooling,blackmarket").split(",")}
		"event": run.screen = {"type": "event", "id": _option("id", "ticket_four"), "page": _option("page", "start")}
	match name:
		"view":
			run.screen = {"type": "event", "id": "ticket_four", "page": "start"}
			Game.goto("event")
			await _wait(0.4)
			MapView.open_window()
		"lore", "pause", "install", "patch", "offer":
			run.screen = {"type": "event", "id": "ticket_four", "page": "start"}
			Game.goto("event")
			await _wait(0.4)
			_window(name, run)
		_: Game.goto(name)
	await _wait(float(_option("time", str(SETTLE))))
	if _options.has("travel"):
		var board: MapBoard = (Game.main.current as MapScreen)._board
		board._press(run.reachable()[0])
		await _wait(float(_option("travel", "0.15")))
	if _options.has("hover"):
		await _hover(_option("hover", ""))
	if _options.has("card"):  # Picks the nth card of the window, as in the patch picker.
		var cards: Array = Game.main.overlay.find_children("*", "CardView", true, false)
		cards[int(_option("card", "0"))].pressed.emit(cards[int(_option("card", "0"))])
		await _wait(0.6)
	if _options.has("keys"):  # The way it looks for somebody without a mouse, after n presses of "down".
		await _use_keys(int(_option("keys", "0")))
	await _snap(_option("tag", name))
	if _options.has("press"):
		for step in _option("press", "").split(","):
			_press(int(step))
			await _wait(1.2)
			await _snap("%s_%s" % [_option("tag", name), step])


func _window(name: String, run: RunState) -> void:
	match name:
		"lore": LoreWindow.open(_option("id", "ticket_four"))
		"pause": PauseMenu.open()
		"install": HardwareInstall.play(_option("id", "screen_wipes"))
		"patch": PatchPicker.open(run.deck, func(_u: Array) -> void: pass)
		"offer": CardOffer.open_window(Rewards.card_offer(run, "elite"), func(_i: int) -> void: pass)


## Points at a map stop by id, the way the mouse does.
func _hover(id: String) -> void:
	var board: MapBoard = Game.main.current.find_children("*", "MapBoard", true, false)[0]
	var stop: Control = board._nodes.get(id, board._boss)
	stop.mouse_entered.emit()
	await _wait(0.4)


func _use_keys(presses: int) -> void:
	Controls.uses_keys = true
	(Game.main.current as Screen).grab_first_focus()
	for i in presses:
		var press := InputEventAction.new()
		press.action = "ui_down"
		press.pressed = true
		Input.parse_input_event(press)
		await _wait(0.1)
	await _wait(0.5)


## Presses the nth visible, enabled button of the top window or the screen.
func _press(index: int) -> void:
	var modals: Array = Game.main.overlay.get_children().filter(func(n: Node) -> bool: return n.has_meta("modal"))
	var root: Node = modals.back() if not modals.is_empty() else Game.main.current
	var list := root.find_children("*", "Button", true, false).filter(func(b: Button) -> bool: return b.is_visible_in_tree() and not b.disabled)
	if index < list.size():
		(list[index] as Button).pressed.emit()
