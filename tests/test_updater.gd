extends TestCase
## The updater: which releases count, and that the helper swaps files, or puts them back. Runs without a network.

const SHA := "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
const FOLDER := "user://test/updater"
const PATIENCE := 100


func test_versions_are_compared_by_number() -> void:
	for pair: Array in [["1.1.0", "1.0.0"], ["1.10.0", "1.9.9"], ["2.0.0", "1.99.99"]]:
		ok(UpdateFeed.is_newer(pair[0], pair[1]), "%s is newer than %s" % pair)
		ok(not UpdateFeed.is_newer(pair[1], pair[0]), "and not the other way round")
	for odd: String in ["1.1.0", "", "2.0", "2.0.x", "2.0.0-beta", "-2.0.0"]:
		ok(not UpdateFeed.is_newer(odd, "1.1.0"), "'%s' is not newer than 1.1.0" % odd)


func _answer(changes := {}, asset_changes := {}) -> Dictionary:
	var asset := {"name": "LastKnownGood-windows.zip", "browser_download_url": UpdateFeed.DOWNLOADS + "v1.2.0/LastKnownGood-windows.zip",
		"digest": "sha256:" + SHA, "size": 5}.merged(asset_changes, true)
	return {"tag_name": "v1.2.0", "draft": false, "prerelease": false, "assets": [asset]}.merged(changes, true)


func test_only_a_complete_release_of_ours_counts() -> void:
	var found := UpdateFeed.newer_release(_answer(), "1.1.0", "Windows")
	eq(found.get("version"), "1.2.0", "the new version is found")
	eq(found.get("sha256"), SHA, "with its checksum")
	eq(UpdateFeed.newer_release(_answer(), "1.2.0", "Windows"), {}, "the same version is no news")
	eq(UpdateFeed.newer_release(_answer(), "1.1.0", "Linux"), {}, "no package for this system")
	for bad: Variant in [null, [], "text", {}, _answer({"prerelease": true}), _answer({"draft": true}), _answer({"assets": null}), _answer({"assets": [3]}),
			_answer({}, {"digest": null}), _answer({}, {"digest": "sha256:12"}), _answer({}, {"browser_download_url": "https://example.com/x.zip"})]:
		eq(UpdateFeed.newer_release(bad, "1.1.0", "Windows"), {}, "refused: %s" % str(bad).left(60))


func test_checksums() -> void:
	_write(FOLDER + "/abc", "abc")
	eq(UpdateInstaller.sha256_of(FOLDER + "/abc"), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad", "SHA-256 of abc")
	ok(UpdateInstaller.prepare(FOLDER + "/abc", SHA) != "", "a damaged download is refused")
	UpdateInstaller.remove_tree(FOLDER)


func test_only_files_of_the_game_may_be_replaced() -> void:
	ok(not UpdateInstaller.holds_only_ours(FOLDER + "/none"), "an empty package is refused")
	_write(FOLDER + "/pack/LastKnownGood.pck", "x")
	_write(FOLDER + "/pack/LastKnownGood-licenses/a.txt", "x")
	ok(UpdateInstaller.holds_only_ours(FOLDER + "/pack"), "our own names are fine")
	_write(FOLDER + "/pack/licenses/a.txt", "x")
	ok(not UpdateInstaller.holds_only_ours(FOLDER + "/pack"), "a folder the player may have too is refused")
	UpdateInstaller.remove_tree(FOLDER)


func _write(path: String, text: String) -> void:
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var file := FileAccess.open(path, FileAccess.WRITE)
	file.store_string(text)
	file.close()


func _help(root: String) -> String:
	var full := ProjectSettings.globalize_path(root)
	var result := full.path_join("work/result.txt")
	DirAccess.make_dir_recursive_absolute(full.path_join("work"))
	var gone := OS.create_process("/usr/bin/true", [])
	while OS.is_process_running(gone):
		await (Engine.get_main_loop() as SceneTree).process_frame
	UpdateInstaller.run_helper(gone, full.path_join("the game"), full.path_join("new"), "/usr/bin/true", result)
	for i in PATIENCE:
		if FileAccess.file_exists(result) and FileAccess.get_file_as_string(result) != "":
			break
		await (Engine.get_main_loop() as SceneTree).create_timer(0.1).timeout
	return FileAccess.get_file_as_string(result)


func test_the_helper_swaps_the_files_and_leaves_others_alone() -> void:
	if OS.get_name() == "Windows":
		return
	_write(FOLDER + "/the game/game.pck", "old")
	_write(FOLDER + "/the game/licenses/a.txt", "old")
	_write(FOLDER + "/the game/mine.txt", "mine")
	_write(FOLDER + "/new/game.pck", "new")
	_write(FOLDER + "/new/licenses/b.txt", "new")
	eq(await _help(FOLDER), "ok", "it works")
	eq(FileAccess.get_file_as_string(FOLDER + "/the game/game.pck"), "new", "the new file is in place")
	ok(not FileAccess.file_exists(FOLDER + "/the game/licenses/a.txt"), "folders are replaced as a whole")
	eq(FileAccess.get_file_as_string(FOLDER + "/the game/mine.txt"), "mine", "the player's own file is untouched")
	eq(Array(DirAccess.get_files_at(FOLDER + "/the game")), ["game.pck", "mine.txt"], "nothing is left over")
	UpdateInstaller.remove_tree(FOLDER)


func test_the_helper_puts_everything_back_when_it_fails() -> void:
	if OS.get_name() == "Windows":
		return
	_write(FOLDER + "/the game/game.pck", "old")
	DirAccess.make_dir_recursive_absolute(FOLDER + "/new")
	eq(await _help(FOLDER), "failed", "nothing to install is a failure")
	eq(FileAccess.get_file_as_string(FOLDER + "/the game/game.pck"), "old", "the game is still there")
	UpdateInstaller.remove_tree(FOLDER)
