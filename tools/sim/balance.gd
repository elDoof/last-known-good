extends Node
## Plays bot runs and prints one JSON line per run. Args: character first_seed runs [level].
## With BALANCE_PROBE set it measures single items instead: the same seeds are played with extra copies of one card
## (or one piece of hardware) from the start, and one line per item compares that with the plain runs.

const EXTRA_COPIES := 3
const COMMON_SHARE := 4  ## Items every character can get are split over the characters, so each needs fewer runs.

var _character := "redline"
var _first := 1
var _runs := 20
var _level := 0
var _out: FileAccess


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	_character = args[0] if args.size() > 0 else _character
	_first = int(args[1]) if args.size() > 1 else _first
	_runs = int(args[2]) if args.size() > 2 else _runs
	_level = int(args[3]) if args.size() > 3 else _level
	Content.ensure()
	_out = FileAccess.open(OS.get_environment("BALANCE_OUT"), FileAccess.WRITE)
	if OS.has_environment("BALANCE_PROBE"):
		_probe()
	else:
		for i in _runs:
			_out.store_line(JSON.stringify(RunBot.new(_new_run(i)).play()))
	_out.close()
	get_tree().quit()


func _new_run(index: int) -> RunState:
	var region: String = RunFlow.ACT1_REGIONS[(_first + index) % 2]
	return RunState.create(_character, _first + index, _level, {"region": region})


func _probe() -> void:
	var plain := []
	for i in _runs:
		plain.append(_progress(RunBot.new(_new_run(i)).play()))
	var few := maxi(4, _runs / COMMON_SHARE)
	for def: CardDef in Content.cards.values():
		if def.char == _character:
			_measure("card", def.id, _runs, plain)
		elif def.char in ["shared", "anomaly"]:
			_measure("card", def.id, few, plain)
	for id: String in Content.hardware_defs:
		_measure("hardware", id, few, plain)


func _measure(kind: String, id: String, runs: int, plain: Array) -> void:
	var gain := 0.0
	var started := Time.get_ticks_msec()
	var overflow := 0
	for i in runs:
		var run := _new_run(i)
		if kind == "hardware":
			run.gain_hardware(id)
		else:
			for copy in _copies(id):
				run.add_card(id)
		var result := RunBot.new(run).play()
		gain += _progress(result) - plain[i]
		overflow += int(int(run.stats.get("stack_overflow", 0)) > 0)
	_out.store_line(JSON.stringify({"char": _character, "kind": kind, "id": id, "runs": runs, "gain": gain, "overflow": overflow,
		"ms": Time.get_ticks_msec() - started}))
	_out.flush()


## Tasks fill RAM, so several copies of one only measure how much they get in each other's way.
func _copies(id: String) -> int:
	return 1 if Content.card(id).type in ["process", "peripheral"] else EXTRA_COPIES


## Floors reached; a win counts as a few more.
func _progress(result: Dictionary) -> float:
	return float(result.floor) + (6.0 if result.won else 0.0)
