extends Node
## Headless test runner. Exit code is the number of failures (capped at 100).

const FOLDER := "res://tests/"
const FIRST := "test_content.gd"
const BASE_CLASS := "test_case.gd"
const TIME_LIMIT := 600.0  ## Seconds. A test that waits for something that never happens must not hang the run.

var _content: Object = load("res://src/core/content.gd")  ## As an object, so that a table can be read by its name.
var _running := ""
var _crashes := CrashLog.new()


## Collects script errors. Without this, a test that breaks off in the middle would count as passed.
class CrashLog extends Logger:
	var _lines: Array[String] = []
	var _lock := Mutex.new()

	func _log_error(_function: String, file: String, line: int, code: String, rationale: String, _notify: bool, type: int, _traces: Array[ScriptBacktrace]) -> void:
		if type != Logger.ERROR_TYPE_SCRIPT:
			return
		_lock.lock()
		_lines.append("%s (%s:%d)" % [code if rationale == "" else rationale, file.get_file(), line])
		_lock.unlock()

	## The errors since the last call, each different one once.
	func take() -> Array[String]:
		_lock.lock()
		var out: Array[String] = []
		for line in _lines:
			if not (line in out):
				out.append(line)
		_lines = []
		_lock.unlock()
		return out


func _ready() -> void:
	var filter := ""
	for arg in OS.get_cmdline_user_args():
		filter = arg
	if filter == "validate_only":
		_validate()
		return
	OS.add_logger(_crashes)
	var checks := 0
	var failures: Array[String] = []
	for path in _suites():
		var script := load(path) as GDScript
		if script == null or not script.can_instantiate():
			failures.append("%s does not load" % path)
			continue
		var suite: TestCase = script.new()
		Content.ensure()
		var tables := [Content.cards, Content.enemies, Content.characters, Content.hardware_defs]
		var real := tables.map(func(table: Dictionary) -> Array: return table.keys())
		for method in suite.get_method_list():
			var name := str(method.name)
			if name.begins_with("test_") and (filter == "" or filter in name or filter in path):
				suite.current = name
				_running = "%s in %s" % [name, path]
				_crashes.take()
				await suite.call(name)  # Tests may wait for frames; most do not.
				for line in _crashes.take():
					suite.failures.append("%s: script error, %s" % [name, line])
		for i in tables.size():
			_forget_made_up(tables[i], real[i])
		checks += suite.checks
		failures.append_array(suite.failures)
	for line in failures:
		print("FAIL  ", line)
	print("%d checks, %d failures" % [checks, failures.size()])
	get_tree().quit(mini(failures.size(), 100))


func _process(_delta: float) -> void:
	if Time.get_ticks_msec() > TIME_LIMIT * 1000.0:
		print("FAIL  %s never finished" % _running)
		get_tree().quit(100)


## Throwaway cards and characters of one suite must not turn up in the menus that the next one opens.
func _forget_made_up(table: Dictionary, real: Array) -> void:
	for id: String in table.keys():
		if not id in real:
			table.erase(id)


## Every test_*.gd file in the folder is a suite.
func _suites() -> Array[String]:
	var out: Array[String] = []
	for file in DirAccess.get_files_at(FOLDER):
		if file.begins_with("test_") and file.ends_with(".gd") and file != BASE_CLASS:
			out.append(FOLDER + file)
	# Other suites register made-up cards, so the real content is checked before they run.
	out.sort_custom(func(a: String, b: String) -> bool: return a.ends_with(FIRST) and not b.ends_with(FIRST))
	return out


func _validate() -> void:
	var errors := ContentValidator.new().run()
	for line in errors:
		print("ERROR  ", line)
	print("cards %d, enemies %d, hardware %d, disks %d, events %d, lore %d, encounters %d, achievements %d" % [
		Content.cards.size(), Content.enemies.size(), Content.hardware_defs.size(), Content.disks.size(),
		Content.events.size(), Content.lore.size(), Content.encounters.size(), Content.achievements.size()])
	print("%d errors" % errors.size())
	get_tree().quit(mini(errors.size(), 100))
