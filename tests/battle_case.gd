class_name BattleCase
extends TestCase
## Helpers for tests that play a real fight with mouse, keyboard and controller events, the way a player would.

const PATIENCE := 400  ## Frames to wait for something before giving up.
const SPEED := 8.0
const FAR_LEFT := 0
const FAR_RIGHT := 1

var _steps: ShotSteps

var screen: BattleScreen:
	get: return Game.main.current as BattleScreen


func _tree() -> SceneTree:
	return Engine.get_main_loop() as SceneTree


## A fight against two pop-ups, unless told otherwise, with a hand of one kind of card. Returns when the first turn is on.
func _fight(card_id: String, character := "redline", foes := ["popup", "popup"], disks := []) -> void:
	await _open_fight(card_id, character, foes, disks)
	await _until(func() -> bool: return screen != null and screen.can_act() and not screen._events.is_playing and screen.hand.order.size() == 5)
	await _steps._wait(0.8)


## The same without waiting for anything. A boss still has its introduction ahead of it.
func _open_fight(card_id: String, character: String, foes: Array, disks := [], tier := "combat") -> void:
	Content.ensure()
	if Game.main == null:
		OS.set_environment("LKG_SHOT", "1")  # Keeps Main from opening the boot screen.
		_tree().current_scene.add_child((load("res://src/main.tscn") as PackedScene).instantiate())
	_tree().root.size = Vector2i(1920, 1080)
	Engine.time_scale = SPEED
	_steps = ShotSteps.new()
	_tree().current_scene.add_child(_steps)
	Settings._values["confirm_end_turn"] = false
	Controls.last_was_mouse = false
	Controls.last_was_pad = false
	Game.new_run(character, {"seed": 4, "region": "motherboard"})
	Game.run.deck.clear()
	for i in 10:
		Game.run.add_card(card_id)
	for id: String in disks:
		Game.run.gain_disk(id)
	RunFlow.start_fight(Game.run, tier, foes)
	Game.show_run()
	await _until(func() -> bool: return screen != null)


func _done() -> void:
	_steps.queue_free()
	Engine.time_scale = 1.0
	Settings._values["confirm_end_turn"] = Settings.DEFAULTS["confirm_end_turn"]


func _until(check: Callable) -> bool:
	for i in PATIENCE:
		if check.call():
			return true
		await _tree().process_frame
	return check.call()


func _enemy(side: int) -> Unit:
	return screen.combat.unit(screen._target_list()[side])


func _foe_at(side: int) -> Vector2:
	return screen.unit_center(_enemy(side).uid)


func _card_at(index: int) -> Vector2:
	return (screen.hand.views[screen.hand.order[index]] as CardView).get_global_rect().get_center()


func _hurt(side: int) -> bool:
	return _enemy(side).hp < _enemy(side).max_hp


func _focus() -> Control:
	return _tree().root.gui_get_focus_owner()


func _pad(name: String) -> void:
	await _steps._step("pad", [name])


func _key(name: String) -> void:
	await _steps._step("key", [name])


## Everything the tooltip on screen says, or nothing when there is none.
func _tip_text() -> String:
	if not Game.main.tips.visible:
		return ""
	var words := ""
	for part: Control in Game.main.tips.find_children("*", "Control", true, false):
		if part is Label:
			words += (part as Label).text + "\n"
		elif part is RichTextLabel:
			words += (part as RichTextLabel).get_parsed_text() + "\n"
	return words
