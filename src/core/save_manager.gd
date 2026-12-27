extends Node
## File access for saves (autoload "SaveManager"). Writes go to a temporary file first and keep one backup,
## so a crash or power cut never costs more than the last step.

signal write_failed

const RUN_PATH := "user://run.json"
const ASIDE := ".kept"  ## Ending of files this version cannot use. They are never deleted.
const TEST_ROOT := "user://test/"


func _exit_tree() -> void:
	if _is_scratch():
		_remove_scratch()


static func _is_scratch() -> bool:
	return OS.has_environment("LKG_SHOT") or DisplayServer.get_name() == "headless"


## One folder per process, so test runs side by side cannot disturb each other.
static func _scratch_dir() -> String:
	return "%s%d/" % [TEST_ROOT, OS.get_process_id()]


static func _remove_scratch() -> void:
	var dir := _scratch_dir()
	for file in DirAccess.get_files_at(dir):
		DirAccess.remove_absolute(dir + file)
	DirAccess.remove_absolute(dir)


## Screenshot and test runs keep their files apart from the player's saves.
static func located(path: String) -> String:
	if not _is_scratch():
		return path
	DirAccess.make_dir_recursive_absolute(_scratch_dir())
	return path.replace("user://", _scratch_dir())


func write_json(target: String, data: Dictionary) -> bool:
	var path := located(target)
	var temp := path + ".tmp"
	var text := JSON.stringify(data)
	var file := FileAccess.open(temp, FileAccess.WRITE)
	if file == null:
		return _give_up(path, FileAccess.get_open_error())
	file.store_string(text)
	file.close()
	# Read back before the old copies are touched. A full disk cuts files short without another sign.
	if FileAccess.get_file_as_string(temp) != text:
		DirAccess.remove_absolute(temp)
		return _give_up(path, ERR_FILE_CANT_WRITE)
	if FileAccess.file_exists(path):
		DirAccess.rename_absolute(path, path + ".bak")
	var result := DirAccess.rename_absolute(temp, path)
	return true if result == OK else _give_up(path, result)


func _give_up(path: String, problem: Error) -> bool:
	push_warning("Cannot save %s: %s" % [path, error_string(problem)])
	write_failed.emit()
	return false


## Returns {} when neither the file nor its backup can be read.
func read_json(target: String) -> Dictionary:
	var copies := _readable_copies(target)
	return {} if copies.is_empty() else copies[0]


## The file and its backup, newest first, without those that cannot be read.
func _readable_copies(target: String) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var path := located(target)
	for candidate: String in [path, path + ".bak"]:
		if not FileAccess.file_exists(candidate):
			continue
		var parser := JSON.new()
		if parser.parse(FileAccess.get_file_as_string(candidate)) == OK and parser.data is Dictionary:
			out.append(Content._tidy(parser.data))
		else:
			push_warning("Unreadable save %s." % candidate)
	return out


## Moves a file this version cannot use out of the way, for a later version or a repair by hand.
func put_aside(target: String) -> void:
	var path := located(target)
	for candidate: String in [path, path + ".bak"]:
		if FileAccess.file_exists(candidate):
			DirAccess.rename_absolute(candidate, path + ASIDE)
			break
	remove(target)


func remove(target: String) -> void:
	var path := located(target)
	for candidate: String in [path, path + ".bak", path + ".tmp"]:
		if FileAccess.file_exists(candidate):
			DirAccess.remove_absolute(candidate)


func save_run(run: RunState) -> void:
	write_json(RUN_PATH, run.to_dict())


func has_run() -> bool:
	return FileAccess.file_exists(located(RUN_PATH)) or FileAccess.file_exists(located(RUN_PATH) + ".bak")


## Null when there is no run, or when neither the save nor its backup fits this version.
func load_run() -> RunState:
	for data in _readable_copies(RUN_PATH):
		var run := RunState.from_dict(data)
		if run != null:
			return run
	return null


func delete_run() -> void:
	remove(RUN_PATH)
