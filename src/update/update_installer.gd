class_name UpdateInstaller
extends RefCounted
## Checks and unpacks a downloaded package, then leaves the exchange of the files to a helper script: a running game
## cannot replace itself. The helper waits for the game to close, swaps the files, puts them back if that fails, and
## starts the game again.

const WORK := "user://update/"
const RESULT := WORK + "result.txt"
const STAGE := WORK + "new"
const CHUNK := 4 << 20
const MAC_TEAM := "DPLC4BD7ST"
const PREFIX := "LastKnownGood"  ## Only files of this name are ever replaced.
const PROGRAMS := {"macOS": "LastKnownGood.app", "Windows": "LastKnownGood.exe", "Linux": "LastKnownGood.x86_64"}

## Arguments: process id of the game, folder of the game, folder with the new files, what to start, file for the result.
const SHELL := """#!/bin/sh
game=$1; dir=$2; stage=$3; start=$4; result=$5
say() { printf '%s' "$1" > "$result"; }
launch() {
	case "$start" in
		*.app) open -n "$start" ;;
		*) cd "$dir" && nohup "$start" > /dev/null 2>&1 & ;;
	esac
}
undo() {
	for item in "$stage"/*; do
		name=$(basename "$item")
		rm -rf "$dir/$name.lkg-new"
		if [ -e "$dir/$name.lkg-old" ]; then rm -rf "$dir/$name"; mv "$dir/$name.lkg-old" "$dir/$name"; fi
	done
	say failed; launch; exit 1
}
tries=0
while kill -0 "$game" 2> /dev/null; do
	tries=$((tries + 1)); [ $tries -gt 300 ] && { say failed; exit 1; }
	sleep 0.2
done
for item in "$stage"/*; do
	name=$(basename "$item")
	rm -rf "$dir/$name.lkg-new" "$dir/$name.lkg-old"
done
for item in "$stage"/*; do
	[ -e "$item" ] || undo
	name=$(basename "$item")
	cp -Rp "$item" "$dir/$name.lkg-new" || undo
done
for item in "$stage"/*; do
	name=$(basename "$item")
	if [ -e "$dir/$name" ]; then mv "$dir/$name" "$dir/$name.lkg-old" || undo; fi
	mv "$dir/$name.lkg-new" "$dir/$name" || undo
done
for item in "$stage"/*; do rm -rf "$dir/$(basename "$item").lkg-old"; done
say ok; launch
"""
const POWERSHELL := """param([int]$Game, [string]$Dir, [string]$Stage, [string]$Start, [string]$Result)
$ErrorActionPreference = 'Stop'
function Move-Patiently($From, $To) {  # Virus scanners hold on to new files for a moment.
	for ($i = 0; ; $i++) {
		try { Move-Item -LiteralPath $From -Destination $To; return } catch { if ($i -ge 40) { throw }; Start-Sleep -Milliseconds 250 }
	}
}
function Remove-Any($Path) { if (Test-Path -LiteralPath $Path) { Remove-Item -LiteralPath $Path -Recurse -Force } }
Wait-Process -Id $Game -Timeout 60 -ErrorAction SilentlyContinue
if (Get-Process -Id $Game -ErrorAction SilentlyContinue) { Set-Content -LiteralPath $Result 'failed' -NoNewline; exit 1 }
$names = @(Get-ChildItem -LiteralPath $Stage | ForEach-Object { $_.Name })
$word = 'ok'
try {
	if ($names.Count -eq 0) { throw 'Nothing to install.' }
	foreach ($n in $names) { Remove-Any "$Dir\\$n.lkg-new"; Remove-Any "$Dir\\$n.lkg-old" }
	foreach ($n in $names) { Copy-Item -LiteralPath "$Stage\\$n" -Destination "$Dir\\$n.lkg-new" -Recurse }
	foreach ($n in $names) {
		if (Test-Path -LiteralPath "$Dir\\$n") { Move-Patiently "$Dir\\$n" "$Dir\\$n.lkg-old" }
		Move-Patiently "$Dir\\$n.lkg-new" "$Dir\\$n"
	}
	foreach ($n in $names) { try { Remove-Any "$Dir\\$n.lkg-old" } catch { } }
} catch {
	$word = 'failed'
	foreach ($n in $names) {
		try {  # One stubborn file must not keep the others from coming back.
			if (Test-Path -LiteralPath "$Dir\\$n.lkg-old") {
				if (Test-Path -LiteralPath "$Dir\\$n") { Move-Patiently "$Dir\\$n" "$Dir\\$n.lkg-new" }
				Move-Patiently "$Dir\\$n.lkg-old" "$Dir\\$n"
			}
		} catch { }
		try { Remove-Any "$Dir\\$n.lkg-new" } catch { }
	}
}
Set-Content -LiteralPath $Result $word -NoNewline
Set-Location -LiteralPath $Dir
Start-Process -FilePath $Start
"""


## What the player starts: the .app on macOS, the program file elsewhere.
static func program() -> String:
	var path := OS.get_executable_path()
	return path.get_base_dir().get_base_dir().get_base_dir() if OS.get_name() == "macOS" else path


## Why this copy cannot replace itself, or nothing.
static func obstacle() -> String:
	var here := program()
	if "/AppTranslocation/" in here:
		return "macOS runs this copy from a protected place. Move the game to your Applications folder first."
	var probe := here.get_base_dir().path_join(".lkg-write-test")
	var file := FileAccess.open(probe, FileAccess.WRITE)
	if file == null:
		return "The game may not write to its own folder."
	file.close()
	DirAccess.remove_absolute(probe)
	return ""


static func sha256_of(path: String) -> String:
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		return ""
	var hash := HashingContext.new()
	hash.start(HashingContext.HASH_SHA256)
	while file.get_position() < file.get_length():
		hash.update(file.get_buffer(mini(CHUNK, file.get_length() - file.get_position())))
	return hash.finish().hex_encode()


## Checks and unpacks the package. Slow, so call it from a thread. Returns what went wrong, or nothing.
static func prepare(package: String, sha256: String) -> String:
	if sha256_of(package) != sha256:
		return "The download is damaged."
	remove_tree(STAGE)
	DirAccess.make_dir_recursive_absolute(STAGE)
	var from := ProjectSettings.globalize_path(package)
	var to := ProjectSettings.globalize_path(STAGE)
	var code := -1
	match OS.get_name():
		"macOS": code = OS.execute("/usr/bin/ditto", ["-x", "-k", from, to])
		"Windows": code = OS.execute(OS.get_environment("SystemRoot").path_join("System32/tar.exe"), ["-xf", from, "-C", to])
		"Linux": code = OS.execute("tar", ["-xzf", from, "-C", to])
	var fresh := to.path_join(PROGRAMS.get(OS.get_name(), "?"))
	if code != 0 or not (FileAccess.file_exists(fresh) or DirAccess.dir_exists_absolute(fresh)):
		return "The download could not be unpacked."
	if not holds_only_ours(STAGE):
		return "The download contains files that do not belong to the game."
	if OS.get_name() == "macOS" and not _is_signed_by_us(fresh):
		return "The download does not carry the right signature."
	return ""


## Players unpack the game next to their own files. A package may only replace what is certainly ours.
static func holds_only_ours(folder: String) -> bool:
	var names := Array(DirAccess.get_files_at(folder)) + Array(DirAccess.get_directories_at(folder))
	return not names.is_empty() and names.all(func(name: String) -> bool: return name.begins_with(PREFIX))


static func _is_signed_by_us(app: String) -> bool:
	var rule := "=anchor apple generic and certificate leaf[subject.OU] = \"%s\"" % MAC_TEAM
	return OS.execute("/usr/bin/codesign", ["--verify", "--deep", "--strict", "-R", rule, app]) == 0


## Starts the helper. The game has to close right after this.
static func hand_over() -> bool:
	var here := program()
	var start := here
	var stage := ProjectSettings.globalize_path(STAGE)
	if OS.get_name() == "macOS":  # The player may have renamed the app.
		var fresh := stage.path_join(PROGRAMS.macOS)
		if fresh.get_file() != here.get_file() and DirAccess.rename_absolute(fresh, stage.path_join(here.get_file())) != OK:
			return false
	else:
		start = here.get_base_dir().path_join(PROGRAMS[OS.get_name()])
	return run_helper(OS.get_process_id(), here.get_base_dir(), stage, start, ProjectSettings.globalize_path(RESULT)) > 0


## Returns the process id of the helper, or -1.
static func run_helper(game: int, folder: String, stage: String, start: String, result: String) -> int:
	var is_windows := OS.get_name() == "Windows"
	var script := result.get_base_dir().path_join("install.ps1" if is_windows else "install.sh")
	var file := FileAccess.open(script, FileAccess.WRITE)
	if file == null:
		return -1
	file.store_string(POWERSHELL if is_windows else SHELL)
	file.close()
	var words := [str(game), folder, stage, start, result]
	if not is_windows:
		return OS.create_process("/bin/sh", [script] + words)
	words = words.map(func(word: String) -> String: return word.replace("/", "\\"))
	return OS.create_process("powershell.exe", ["-NoProfile", "-ExecutionPolicy", "Bypass", "-WindowStyle", "Hidden", "-File", script.replace("/", "\\")] + words)


## What the helper reported since the last start: "ok", "failed" or nothing. Clears up behind it.
static func take_result() -> String:
	var word := FileAccess.get_file_as_string(RESULT).strip_edges() if FileAccess.file_exists(RESULT) else ""
	remove_tree(WORK)
	return word


## Deletes a folder of ours with everything in it. Links are removed, not followed.
static func remove_tree(path: String) -> void:
	var dir := DirAccess.open(path)
	if dir == null:
		return
	dir.include_hidden = true
	for file in dir.get_files():
		dir.remove(file)
	for child in dir.get_directories():
		if dir.is_link(child):
			dir.remove(child)
		else:
			remove_tree(path.path_join(child))
	DirAccess.remove_absolute(path)
