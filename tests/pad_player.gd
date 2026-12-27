class_name PadPlayer
extends Node
## Plays the way somebody without a mouse does: goes in the direction of a thing until it is selected, then says yes.
## Used by tests/play_through.gd with input=pad or input=key.

const PATIENCE := 90  ## Presses before something counts as out of reach.
const WAYS := {"LEFT": Vector2.LEFT, "RIGHT": Vector2.RIGHT, "UP": Vector2.UP, "DOWN": Vector2.DOWN}
const BUTTONS := {
	"pad": {"yes": "A", "overclock": "X", "end_turn": "Y", "top_bar": "R3"},
	"key": {"yes": "ENTER", "overclock": "Q", "end_turn": "E", "top_bar": "T"},
}

var presses := 0
var _device := ""
var _steps: ShotSteps
var _rng := RandomNumberGenerator.new()


func _init(device: String, steps: ShotSteps) -> void:
	_device = device
	_steps = steps


## name is a direction or one of BUTTONS.
func press(name: String) -> void:
	presses += 1
	await _steps._step(_device, [BUTTONS[_device].get(name, name)])


## False when there seems to be no way to it.
func choose(target: Control) -> bool:
	if not await go_to(target):
		return false
	await press("yes")
	return true


func go_to(target: Control) -> bool:
	var tried := {}
	for i in PATIENCE:
		if not is_instance_valid(target):
			return false
		var at := get_viewport().gui_get_focus_owner()
		if at == target:
			return true
		await press(_way(at, target, tried))
	return false


## The direction that promises most. One that has led nowhere from here is not tried again until all four have been.
func _way(at: Control, target: Control, tried: Dictionary) -> String:
	if at == null:
		return "DOWN"
	var there := (target.get_global_rect().get_center() - at.get_global_rect().get_center()).normalized()
	var ways := WAYS.keys()
	ways.sort_custom(func(a: String, b: String) -> bool: return there.dot(WAYS[a]) > there.dot(WAYS[b]))
	for way: String in ways:
		var key := "%d %s" % [at.get_instance_id(), way]
		if not tried.has(key):
			tried[key] = true
			return way
	return ways[_rng.randi() % ways.size()]


# --- In a fight -------------------------------------------------------------------------------------

## Returns what went wrong, or nothing.
func play_card(screen: BattleScreen, uid: int, target: int) -> String:
	var view: CardView = screen.hand.views.get(uid)
	if view == null or not await choose(view):
		return "a card in hand"
	if screen.hand.held == null:
		return "holding a card"
	if screen.hand.needs_target(screen.hand.held):
		for i in screen.combat.living().size():
			if screen.hand._aim_target != target:
				await press("RIGHT")
		if screen.hand._aim_target != target:
			return "aiming at an enemy"
	await press("yes")
	return ""


## Opens the choices for a disk. The window that appears is dealt with like any other.
func open_disk(slot: int) -> String:
	await press("top_bar")
	return "" if await choose(Game.main.run_bar._disks.get_child(slot)) else "a disk"
