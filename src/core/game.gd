extends Node
## Scene flow (autoload "Game"). Screens ask Game to move on; Game saves, then shows the right screen.

signal screen_changed(name: String)
signal run_changed

const SCREENS := {
	"boot": "res://src/ui/screens/boot_screen.gd",
	"desktop": "res://src/ui/screens/desktop_screen.gd",
	"select": "res://src/ui/screens/select_screen.gd",
	"map": "res://src/ui/screens/map_screen.gd",
	"fight": "res://src/ui/battle/battle_screen.gd",
	"reward": "res://src/ui/screens/reward_screen.gd",
	"event": "res://src/ui/screens/event_screen.gd",
	"shop": "res://src/ui/screens/shop_screen.gd",
	"rest": "res://src/ui/screens/rest_screen.gd",
	"cache": "res://src/ui/screens/cache_screen.gd",
	"route": "res://src/ui/screens/route_screen.gd",
	"ending": "res://src/ui/screens/ending_screen.gd",
	"report": "res://src/ui/screens/report_screen.gd",
}

var run: RunState
var main: Node  ## The Main scene. Set by main.gd.
var screen_name := ""
var _outcome := {}  ## How the run ended, from the moment the rules know until the report is shown.


func _ready() -> void:
	get_tree().auto_accept_quit = false


## Closing the window saves first.
func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		quit()


func _process(delta: float) -> void:
	if run != null and screen_name not in ["desktop", "report", "boot", ""]:
		run.seconds += delta


## Shows a screen by name. `data` is passed to its enter().
func goto(name: String, data := {}) -> void:
	screen_name = name
	main.show_screen(name, data)
	screen_changed.emit(name)


func new_run(character: String, options := {}) -> void:
	if SaveManager.has_run() and SaveManager.load_run() == null:
		SaveManager.put_aside(SaveManager.RUN_PATH)  # Another version may still be able to read it.
	var seed_value: int = options.get("seed", 0)
	if seed_value == 0:
		seed_value = randi() + (randi() << 20)
	# A Daily Job has to be the same for everybody, so it ignores what this player has unlocked.
	options["locked"] = [] if str(options.get("daily_date", "")) != "" else Profile.locked_ids()
	run = RunState.create(character, seed_value, int(options.get("level", 0)), options)
	for inst in run.deck:
		Profile.see("cards", inst.def.id)
	for id: String in run.hardware:
		Profile.see("hardware", id)
	commit()


func continue_run() -> bool:
	run = SaveManager.load_run()
	if run == null:
		SaveManager.put_aside(SaveManager.RUN_PATH)
		return false
	show_run()
	return true


# Screens call the functions below at the end of an animation. A player who has quit to the desktop by then has no run
# any more, and nothing may happen to the one on file.

## Saves the run and shows whatever screen it is on.
func commit() -> void:
	if run == null:
		return
	SaveManager.save_run(run)
	Profile.save()
	run_changed.emit()
	show_run()


func save() -> void:
	_keep_run()
	run_changed.emit()


## A fight is saved when it starts and when it is decided, never in between: leaving halfway means fighting it again.
func _keep_run() -> void:
	if run != null and _outcome.is_empty() and str(run.screen.type) != "fight":
		SaveManager.save_run(run)


func show_run() -> void:
	if run == null:
		return
	goto(str(run.screen.type))


func enter_node(id: String) -> void:
	if run == null:
		return
	RunFlow.enter(run, id)
	commit()


func leave_node() -> void:
	if run == null:
		return
	RunFlow.leave(run)
	commit()


## Counts the run as over at once, so that quitting during the last animation changes nothing.
func close_run(won: bool, ending := "") -> void:
	if run != null and _outcome.is_empty():
		_outcome = {"run": run, "won": won, "ending": ending, "result": Profile.finish_run(run, won, ending)}
		SaveManager.delete_run()


## Books a run that was left on file, so that another can take its place. Whoever reached the ending has won.
func close_saved(old: RunState) -> void:
	var is_won := is_at_ending(old)
	if not is_won:
		old.killer = "abandoned"
	Profile.finish_run(old, is_won, str(old.screen.get("id", "")) if is_won else "")
	SaveManager.delete_run()


func is_at_ending(saved: RunState) -> bool:
	return str(saved.screen.get("type", "")) == "ending"


func finish_run(won: bool, ending := "") -> void:
	if run == null:
		return
	close_run(won, ending)
	var outcome := _outcome
	_outcome = {}
	run = null
	goto("report", outcome)


func quit_to_desktop() -> void:
	_keep_run()
	_outcome = {}
	run = null
	Profile.save()
	goto("desktop")


func quit() -> void:
	_keep_run()
	Profile.save()
	get_tree().quit()
