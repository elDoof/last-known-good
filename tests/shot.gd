extends Node
## Opens the real game at a given place and saves screenshots. Run through tools/shot.sh.
## Args: scenario, output prefix, then key=value options (char, region, foes, tier, seed, time).

const SETTLE := 1.6

var _options := {}
var _prefix := ""
var _box: SubViewport


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var scenario := args[0] if args.size() > 0 else "fight"
	_prefix = args[1] if args.size() > 1 else "docs/shots/ui/shot"
	for arg in args.slice(2):
		var pair := arg.split("=", true, 1)
		_options[pair[0]] = pair[1]
	_add_game()
	await get_tree().process_frame
	for pair in _option("set", "").split(",", false):  # For example set=text_scale:1.2,high_contrast:true
		Settings.put(pair.split(":")[0], JSON.parse_string(pair.split(":")[1]))
	match scenario:
		"fight": await _fight()
		"screen": await _screen()
		"cards": await _cards()
		"meta": await _meta()
	get_tree().quit()


## boxed=1 puts the game into a viewport of its own. Code that asks where the mouse is then gets the simulated position,
## so dragging can be tried without touching the real pointer. (Inside a SubViewportContainer it would still ask the system.)
func _add_game() -> void:
	var game := (load("res://src/main.tscn") as PackedScene).instantiate()
	if not _options.has("boxed"):
		add_child(game)
		return
	_box = SubViewport.new()
	_box.size = Vector2i(get_viewport().get_visible_rect().size)
	_box.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_box.positional_shadow_atlas_size = 4096
	add_child(_box)
	_box.add_child(game)
	var picture := TextureRect.new()
	picture.texture = _box.get_texture()
	picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(picture)


func _input(event: InputEvent) -> void:
	if _box != null:
		_box.push_input(event)
		get_viewport().set_input_as_handled()


func _option(key: String, fallback: String) -> String:
	return str(_options.get(key, fallback))


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _snap(tag: String) -> void:
	await RenderingServer.frame_post_draw
	var path := "%s_%s.png" % [_prefix, tag]
	get_viewport().get_texture().get_image().save_png(path)
	print("saved ", path)


func _make_run() -> void:
	var run := RunState.create(_option("char", "redline"), int(_option("seed", "7")), int(_option("level", "0")), {"region": _option("region", "motherboard")})
	for id in _option("hardware", "").split(",", false):
		run.hardware.append(id)
	for id in _option("disks", "").split(",", false):
		run.gain_disk(id)
	if _options.has("cards"):
		run.deck.clear()
		for id in _option("cards", "").split(",", false):
			run.add_card(id)
	Game.run = run


## foes=, tier=boss, cards= (the whole deck), disks=, hardware=. do="..." plays a script after time= seconds, see shot_steps.gd.
func _fight() -> void:
	_make_run()
	RunFlow.start_fight(Game.run, _option("tier", "combat"), Array(_option("foes", "popup,popup").split(",")))
	Game.show_run()
	await _wait(float(_option("time", "2.2")))
	if _options.has("do"):
		await _script(_option("do", ""))
		return
	await _snap("start")
	var battle: BattleScreen = Game.main.current
	for turn in int(_option("turns", "1")):
		await _play_a_turn(battle, turn)


func _play_a_turn(battle: BattleScreen, turn: int) -> void:
	for step in 4:
		if not is_instance_valid(battle) or not battle.can_act():
			return
		var uid := _playable(battle)
		if uid < 0:
			break
		var view: CardView = battle.hand.views.get(uid)
		if view == null:
			break
		battle.hand.press_index(battle.hand.order.find(uid))
		await _wait(0.4)
		if step == 0 and turn == 0:
			await _snap("aim")
		battle.hand._try_play()
		await _wait(0.22)
		if step == 0 and turn == 0:
			await _snap("impact")
		await _wait(0.6)
	await _snap("turn%d" % (turn + 1))
	if is_instance_valid(battle):
		battle.end_turn()
	await _wait(0.75)
	await _snap("enemy%d" % (turn + 1))
	await _wait(2.4)


func _playable(battle: BattleScreen) -> int:
	for uid: int in battle.hand.order:
		if battle.combat.can_play(uid) == "":
			return uid
	return -1


## Any other screen: name=map, or name=shop with a run in that state.
func _screen() -> void:
	var name := _option("name", "desktop")
	if name in Game.SCREENS and name not in ["boot", "desktop", "select", "report"]:
		_make_run()
		ShotStops.prepare(Game.run, name, _options)
	Game.goto(name)
	await _wait(float(_option("time", str(SETTLE))))
	if _options.has("do"):
		await _script(_option("do", ""))
	else:
		await _snap(name)


## A sheet of cards to judge the printing.
func _cards() -> void:
	var grid := GridContainer.new()
	grid.columns = 6
	Game.main.run_bar.hide()
	grid.position = Vector2(40, 30)
	grid.add_theme_constant_override("h_separation", 26)
	grid.add_theme_constant_override("v_separation", 26)
	Game.main.screens.add_child(grid)
	var ids := _option("ids", "redline_strike,redline_block,redline_sig1,redline_sig2,orphan_process,nag_screen").split(",")
	for i in ids.size():
		grid.add_child(CardView.make_def(ids[i], i % 5 == 4, i % 6 == 3, 0.88))
	await _wait(1.0)
	await _snap("cards")


## Menus: name=desktop app=settings profile=rich saved=1 set=text_scale:1.2,high_contrast:true call=method arg=value.
## name=ending ending=end_restore, name=report won=1. `call` runs a method of the screen before the picture; `steps` takes several.
## do="open mail; key DOWN; snap mail" plays a script instead, see shot_steps.gd.
func _meta() -> void:
	if _option("profile", "empty") == "rich":
		MetaProfile.fill_rich()
	if _option("saved", "") != "":
		MetaProfile.save_a_run()
	var name := _option("name", "desktop")
	var data := {"open": _option("app", "")} if _options.has("app") else {}
	if name in ["ending", "report"]:
		Game.run = MetaProfile.finished_run(_option("won", "1") == "1")
		Game.run.screen = {"type": "ending", "id": _option("ending", "end_shutdown")}
	if name == "report":
		Game.finish_run(_option("won", "1") == "1", _option("ending", "end_shutdown") if _option("won", "1") == "1" else "")
	else:
		Game.goto(name, data)
	await _wait(float(_option("time", "2.0")))
	if _options.has("do"):
		await _script(_option("do", ""))
		return
	for step in int(_option("steps", "1")):
		if _options.has("call"):
			var target: Object = Game.main.current
			for part in _option("on", "").split(".", false):
				target = target.get(part)
			target.callv(_option("call", ""), [str_to_var(_option("arg", ""))] if _options.has("arg") else [])
			await _wait(float(_option("after", "0.8")))
		await _snap(_option("tag", _option("app", name)) + ("" if step == 0 else str(step)))


func _script(steps: String) -> void:
	var player := ShotSteps.new()
	player.snap = _snap
	add_child(player)
	await player.play(steps)
