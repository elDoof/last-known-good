extends TestCase
## Loads every script once, so that a typing slip in a screen nobody opened today still shows up.
## Quick check after an edit: tools/test.sh every_script

const FOLDERS := ["res://src", "res://tests", "res://tools"]


func test_every_script_loads() -> void:
	var paths: Array[String] = []
	for folder: String in FOLDERS:
		_collect(folder, paths)
	ok(paths.size() > 100, "scripts are found")
	for path in paths:
		var script := load(path) as GDScript
		ok(script != null and (script.can_instantiate() or script.is_abstract()), "%s loads" % path.trim_prefix("res://"))


func _collect(folder: String, into: Array[String]) -> void:
	for file in DirAccess.get_files_at(folder):
		if file.ends_with(".gd"):
			into.append(folder.path_join(file))
	for child in DirAccess.get_directories_at(folder):
		_collect(folder.path_join(child), into)
