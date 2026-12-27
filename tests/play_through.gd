extends Node
## Plays a whole run through the real interface and reports dead ends. Run through tools/play_through.sh.
## It clicks with the mouse, or with input=pad or input=key uses nothing but a controller or the keyboard.
## Args are key=value: char, seed, region, level, hp (extra Integrity, to see every act), speed, limit (seconds of real time),
## reload (chance per step to quit to the desktop and continue), res (window size when there is no real window),
## snaps (prefix for one picture per kind of screen, needs a real window), ending (starts right at that ending).

const RunDiff := preload("res://tests/run_diff.gd")
const PATIENCE := 26.0  ## Game seconds without any change before the run counts as stuck.
const LEAVE_ALONE := ["abandon", "quit", "desktop", "settings", "control panel", "save and"]
const SETTLE := 0.25
const RELOADS := 2         ## Per screen. An ending starts again from its first page every time.

var _options := {}
var _rng := RandomNumberGenerator.new()
var _clicker := ShotSteps.new()
var _pad: PadPlayer  ## Only with input=pad or input=key.
var _state := ""
var _since := 0.0
var _clock := 0.0
var _tried := {}
var _reloads := 0
var _visits := {}
var _notes := {}
var _deadline := 0


func _ready() -> void:
	for arg in OS.get_cmdline_user_args():
		var pair := arg.split("=")
		_options[pair[0]] = pair[1]
	_rng.seed = int(_option("seed", "1"))
	_deadline = Time.get_ticks_msec() + int(float(_option("limit", "240")) * 1000.0)
	var size := _option("res", "1920x1080").split("x")
	if DisplayServer.get_name() == "headless":
		get_window().size = Vector2i(int(size[0]), int(size[1]))
	add_child((load("res://src/main.tscn") as PackedScene).instantiate())
	add_child(_clicker)
	if _options.has("input"):
		_pad = PadPlayer.new(_option("input", "pad"), _clicker)
		add_child(_pad)
	await get_tree().process_frame
	Engine.time_scale = float(_option("speed", "5"))
	Game.new_run(_option("char", "redline"), {"seed": int(_option("seed", "1")), "region": _option("region", "motherboard"), "level": int(_option("level", "0"))})
	if _options.has("hp"):
		Game.run.max_hp = int(_option("hp", "76"))
		Game.run.hp = Game.run.max_hp
	if _options.has("ending"):
		Game.run.screen = {"type": "ending", "id": _option("ending", "")}
		Game.commit()
	await _play()


func _option(key: String, fallback: String) -> String:
	return str(_options.get(key, fallback))


## A script error inside a step ends the loop in _play, so the limits are watched from here.
func _process(delta: float) -> void:
	_clock += delta
	if Time.get_ticks_msec() > _deadline:
		_finish("TIME UP", 1)
	elif _clock - _since > PATIENCE:
		_finish("STUCK", 1)


func _play() -> void:
	while Game.screen_name != "report":
		_look()
		await _step()
	set_process(false)
	await _pause(1.5)
	await _snap_once("report")
	_finish("DONE", 0)


func _finish(verdict: String, code: int) -> void:
	set_process(false)
	print("%s on %s | seen %s" % [verdict, Game.screen_name, _visits])
	if code != 0:
		print("  state: ", _state.left(600))
		print("  windows: ", _modals().map(func(shade: Node) -> String: return ShotSteps.describe(shade).left(300)))
		print("  can be clicked: ", _targets().map(func(c: Control) -> String: return ShotSteps.describe(c)))
	if _pad != null:
		print("  presses: ", _pad.presses)
	for note: String in _notes:
		print("  note x%d: %s" % [_notes[note], note])
	get_tree().quit(code)


## Notices any change in the run, the fight or the open windows.
func _look() -> void:
	var run := Game.run
	var now := "%s %d " % [Game.screen_name, _modals().size()]
	if run != null:
		now += JSON.stringify([run.screen, run.act, run.node, run.hp, run.scrap, run.deck.size(), run.hardware, run.disks])
	if Game.main.current is BattleScreen:
		var c: Combat = (Game.main.current as BattleScreen).combat
		now += "%d %d %d %d %s" % [c.turn, c.cpu, c.hand.size(), c.player.hp, c.phase]
	if Game.main.current is EndingScreen:
		var ending := Game.main.current as EndingScreen
		now += "page %d %s" % [ending._at, ending._is_title]
	if now == _state:
		return
	if _state.get_slice(" ", 0) != Game.screen_name:
		_visits[Game.screen_name] = int(_visits.get(Game.screen_name, 0)) + 1
	_state = now
	_since = _clock
	_tried.clear()
	_reloads = 0


func _step() -> void:
	if _modals().is_empty() and Game.screen_name == "fight":
		await _fight()
		return
	await _pause(SETTLE)
	if _modals().is_empty() and Game.screen_name == "fight":
		return  # A fight has opened in the meantime. It is played, not clicked through.
	if not _visits.has(Game.screen_name + " snap"):
		await _snap_once(Game.screen_name)
	if _modals().is_empty() and _reloads < RELOADS and _rng.randf() < float(_option("reload", "0")):
		_reloads += 1
		await _reload()
		return
	await _click_something()


## Quits to the desktop and continues. The run has to come back exactly as it was.
func _reload() -> void:
	var before := Game.run.to_dict()
	var was := Game.screen_name
	Game.quit_to_desktop()
	await _pause(0.4)
	if not Game.continue_run():
		return _finish("SAVE LOST", 1)
	await _pause(0.4)
	if Game.screen_name != was:
		_note("continuing went from '%s' to '%s'" % [was, Game.screen_name])
	for line: String in RunDiff.changed(before, Game.run.to_dict()):
		_note("continuing changed the run on '%s', %s" % [was, line])


func _fight() -> void:
	var screen := Game.main.current as BattleScreen
	if not screen.can_act() or screen._events.is_playing:
		await _pause(0.08)
		return
	await _snap_once("fight")
	var bot := Bot.new(screen.combat)
	screen.combat.record = true  # The bot switches events off, but this screen needs them.
	if _pad != null:
		await _fight_without_mouse(screen, bot)
		return
	if not Game.run.disks.is_empty() and _rng.randf() < 0.15:
		var foe := screen.combat.random_enemy()
		return screen.use_disk(0, foe.uid if foe != null else -1)
	var pick := bot.best_play()
	if not pick.is_empty():
		screen._play(pick.card, pick.target)
	elif bot.wants_overclock():
		screen._overclock()
	else:
		screen.end_turn()
	await _pause(0.05)


## The same decisions, made with buttons only.
func _fight_without_mouse(screen: BattleScreen, bot: Bot) -> void:
	var trouble := ""
	var pick := bot.best_play()
	if not Game.run.disks.is_empty() and _rng.randf() < 0.1:
		trouble = await _pad.open_disk(0)
	elif not pick.is_empty():
		trouble = await _pad.play_card(screen, pick.card, pick.target)
	else:
		await _pad.press("overclock" if bot.wants_overclock() else "end_turn")
	if trouble != "":
		_note("no way to do this without a mouse: " + trouble)
		if is_instance_valid(screen):
			screen.hand.cancel()


# --- Clicking ---------------------------------------------------------------------------------------

func _modals() -> Array:
	return Game.main.overlay.get_children().filter(func(n: Node) -> bool: return n.has_meta("modal") and not n.is_queued_for_deletion())


## Everything in the top window (or the screen) that a controller could focus, so anything missing here is a finding too.
func _targets() -> Array:
	var modals := _modals()
	var root: Node = modals.back() if not modals.is_empty() else Game.main.current
	if root == null:
		return []
	return root.find_children("*", "Control", true, false).filter(func(c: Control) -> bool:
		return c.focus_mode == Control.FOCUS_ALL and c.is_visible_in_tree() and not ("disabled" in c and c.get("disabled")) \
			and not c is ScrollContainer and not c is RichTextLabel)


func _click_something() -> void:
	var options := _targets()
	if options.is_empty():
		await _pause(0.3)
		return
	var pick: Control = _next_stop() if Game.screen_name == "map" and _modals().is_empty() else null
	if pick == null:
		pick = options[_rng.rand_weighted(options.map(_appeal))]
	_tried[pick.get_instance_id()] = int(_tried.get(pick.get_instance_id(), 0)) + 1
	if _pad != null:
		var what := "%s in %s on '%s'" % [ShotSteps.describe(pick).left(70), _home_of(pick), Game.screen_name]
		if not await _pad.choose(pick) and is_instance_valid(pick) and pick.is_visible_in_tree():
			_note("no way to this without a mouse: " + what)
		return
	_bring_into_view(pick)
	await _pause(0.4)
	if not is_instance_valid(pick) or not pick.is_visible_in_tree():
		return
	var at := pick.get_global_rect().get_center()
	if not get_viewport().get_visible_rect().has_point(at):
		_note("outside the screen: %s in %s on '%s'" % [ShotSteps.describe(pick).left(70), _home_of(pick), Game.screen_name])
		return
	await _clicker.click(at)


## A stop on the map that can be reached from here. Most of the other stops cannot, so guessing would take forever.
func _next_stop() -> Control:
	var boards: Array = Game.main.current.find_children("*", "MapBoard", true, false)
	var open: Array = Game.run.reachable()
	if boards.is_empty() or open.is_empty() or _rng.randf() < 0.1:
		return null
	var board: MapBoard = boards[0]
	return board._nodes.get(open[_rng.randi() % open.size()], board._boss)


## New things first, what the game itself suggests before that, and never the ways out of the run.
func _appeal(control: Control) -> float:
	var words := ShotSteps.describe(control).to_lower()
	if LEAVE_ALONE.any(func(word: String) -> bool: return word in words):
		return 0.0001
	var liking := 4.0 if control.theme_type_variation == "PrimaryButton" else 1.0
	if liking > 1.0 and control.has_focus():
		liking = 40.0
	return liking / pow(2.0, int(_tried.get(control.get_instance_id(), 0)))


## The nearest class of ours that a control sits in, to tell one nameless button from another.
func _home_of(control: Node) -> String:
	var node := control
	while node != null:
		var script: Script = node.get_script()
		if script != null and script.get_global_name() != &"":
			return script.get_global_name()
		node = node.get_parent()
	return "?"


func _bring_into_view(control: Control) -> void:
	Controls.uses_keys = true  # Screens that scroll by themselves follow the focus of the keys.
	control.grab_focus()
	var parent := control.get_parent()
	while parent != null:
		if parent is ScrollContainer:
			(parent as ScrollContainer).ensure_control_visible(control)
		parent = parent.get_parent()


# --- Notes and pictures -----------------------------------------------------------------------------

func _note(text: String) -> void:
	_notes[text] = int(_notes.get(text, 0)) + 1


func _pause(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _snap_once(tag: String) -> void:
	if not _options.has("snaps") or _visits.has(tag + " snap"):
		return
	_visits[tag + " snap"] = 1
	await _pause(1.2)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s_%s.png" % [_options.snaps, tag])
