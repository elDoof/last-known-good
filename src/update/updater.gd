extends Node
## Looks for a newer release on GitHub and installs it (autoload "Updater"). It asks once per start and sends nothing
## about the player. Only exported games update themselves. `-- --update-now` does it without a question, for tests.

signal checked  ## The answer is in: see `release` and `problem`.

const AGENT := ["User-Agent: LastKnownGood", "Accept: application/vnd.github+json"]
const PACKAGE := UpdateInstaller.WORK + "package"
const PATIENCE := 15.0  ## Seconds for the question. A download may take as long as it wants.
const NOW := "--update-now"

var release := {}        ## The newer version, see UpdateFeed. Empty when there is none.
var problem := ""        ## Why the last check or download failed.
var last_result := ""    ## How the update before this start went: "ok", "failed" or nothing.
var was_offered := false
var is_checking := false
var was_cancelled := false
var _download: HTTPRequest


func _ready() -> void:
	var is_forced := NOW in OS.get_cmdline_user_args()
	if not is_possible() or (SaveManager._is_scratch() and not is_forced):
		return
	last_result = UpdateInstaller.take_result()
	if is_forced:
		_update_now()
	elif Settings.val("check_updates"):
		check()


static func is_possible() -> bool:
	return OS.has_feature("template") and UpdateFeed.PACKAGES.has(OS.get_name())


static func version() -> String:
	return str(ProjectSettings.get_setting("application/config/version", ""))


func check() -> void:
	if is_checking:
		await checked
		return
	is_checking = true
	problem = ""
	var request := HTTPRequest.new()
	request.timeout = PATIENCE
	add_child(request)
	if request.request(UpdateFeed.LATEST, AGENT) == OK:
		var answer: Array = await request.request_completed
		_read(answer[0], answer[1], answer[3])
	else:
		problem = "The update server cannot be reached."
	request.queue_free()
	is_checking = false
	if problem != "":
		print("Update check: ", problem)
	checked.emit()


func _read(result: int, code: int, body: PackedByteArray) -> void:
	if result != HTTPRequest.RESULT_SUCCESS or code != 200:
		problem = "The update server cannot be reached."
		return
	release = UpdateFeed.newer_release(JSON.parse_string(body.get_string_from_utf8()), version(), OS.get_name())


## Downloads, checks and unpacks the new version. True when it only has to be installed.
func fetch() -> bool:
	was_cancelled = false
	problem = UpdateInstaller.obstacle()
	if problem != "":
		return false
	UpdateInstaller.remove_tree(UpdateInstaller.WORK)
	DirAccess.make_dir_recursive_absolute(UpdateInstaller.WORK)
	_download = HTTPRequest.new()
	_download.download_file = PACKAGE
	_download.use_threads = true
	add_child(_download)
	var is_complete := false
	if _download.request(release.url, AGENT.slice(0, 1)) == OK:
		var answer: Array = await _download.request_completed
		is_complete = answer[0] == HTTPRequest.RESULT_SUCCESS and answer[1] == 200
	_download.queue_free()
	_download = null
	if not is_complete:
		problem = "The download was interrupted."
		return false
	var outcome := [""]
	var sha: String = release.sha256
	var task := WorkerThreadPool.add_task(func() -> void: outcome[0] = UpdateInstaller.prepare(PACKAGE, sha))
	while not WorkerThreadPool.is_task_completed(task):
		await get_tree().process_frame
	WorkerThreadPool.wait_for_task_completion(task)
	problem = outcome[0]
	return problem == ""


## From 0 to 1. Stays at 1 while the download is being checked.
func progress() -> float:
	if _download == null:
		return 1.0
	return clampf(float(_download.get_downloaded_bytes()) / maxf(1.0, release.size), 0.0, 1.0)


func cancel() -> void:
	if _download != null:
		was_cancelled = true
		_download.cancel_request()
		_download.request_completed.emit(HTTPRequest.RESULT_REQUEST_FAILED, 0, PackedStringArray(), PackedByteArray())


## Closes the game. The helper starts the new version.
func install() -> bool:
	if not UpdateInstaller.hand_over():
		problem = "The update could not be started."
		return false
	Game.quit()
	return true


func _update_now() -> void:
	await get_tree().process_frame
	await check()
	if release.is_empty():
		print("Update: nothing newer than ", version(), ". ", problem)
		get_tree().quit(1 if problem != "" else 0)
		return
	print("Update: ", version(), " to ", release.version)
	if not await fetch() or not install():
		print("Update failed: ", problem)
		get_tree().quit(1)
