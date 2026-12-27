extends Node
## Sound and music (autoload "Audio"). Everything is addressed by the names in assets/audio/audio.json.

const MANIFEST := "res://assets/audio/audio.json"
const VOICES := 24
const FADE := 1.6
const SILENT := -60.0

var _sounds := {}
var _tracks := {}
var _voices: Array[AudioStreamPlayer] = []
var _next_voice := 0
var _last_played := {}
var _music := ""
var _player: AudioStreamPlayer
var _layers: AudioStreamSynchronized  ## Calm stem, then the combat stem that plays on top. Null for single files.
var _layer_fade: Tween
var _drive := 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for bus_name: String in ["Music", "SFX", "UI"]:
		if AudioServer.get_bus_index(bus_name) < 0:
			AudioServer.add_bus()
			AudioServer.set_bus_name(AudioServer.bus_count - 1, bus_name)
	var manifest: Variant = Content.read_json(MANIFEST)
	if manifest is Dictionary:
		_sounds = manifest.get("sfx", {})
		_tracks = manifest.get("music", {})
	for i in VOICES:
		var voice := AudioStreamPlayer.new()
		add_child(voice)
		_voices.append(voice)
	Settings.changed.connect(func(key: String) -> void:
		if key.begins_with("vol_"):
			_apply_volumes())
	_apply_volumes()


func _notification(what: int) -> void:
	if not is_node_ready():
		return
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and Settings.val("mute_unfocused"):
		AudioServer.set_bus_mute(0, true)
	elif what == NOTIFICATION_APPLICATION_FOCUS_IN:
		AudioServer.set_bus_mute(0, false)


func _apply_volumes() -> void:
	for pair: Array in [["Master", "vol_master"], ["Music", "vol_music"], ["SFX", "vol_sfx"], ["UI", "vol_ui"]]:
		var linear := float(Settings.val(pair[1]))
		AudioServer.set_bus_volume_db(AudioServer.get_bus_index(pair[0]), linear_to_db(maxf(0.0001, linear * linear)))


func play(sound: String, pitch := 1.0, volume_db := 0.0) -> void:
	var entry: Dictionary = _sounds.get(sound, {})
	var files: Array = entry.get("files", [])
	if files.is_empty() or DisplayServer.get_name() == "headless":
		return
	# The same sound twice within a frame or two only gets louder, so skip it.
	var now := Time.get_ticks_msec()
	if now - int(_last_played.get(sound, -1000)) < 28:
		return
	_last_played[sound] = now
	var stream := _stream(str(files.pick_random()), "sfx")
	if stream == null:
		return
	var voice := _voices[_next_voice]
	_next_voice = (_next_voice + 1) % VOICES
	voice.stream = stream
	voice.bus = str(entry.get("bus", "SFX"))
	voice.volume_db = float(entry.get("volume_db", 0.0)) + volume_db
	var spread := float(entry.get("pitch_var", 0.0))
	voice.pitch_scale = clampf(pitch * randf_range(1.0 - spread, 1.0 + spread), 0.2, 4.0)
	voice.play()


## Crossfades to a track. `drive` 0-1 adds the combat stem on top of the calm one.
func music(track: String, drive := 0.0) -> void:
	if track == _music:
		set_drive(drive)
		return
	_music = track
	_drive = drive
	_retire_player()
	var stream := _music_stream(track)
	if stream == null:
		return
	_player = AudioStreamPlayer.new()
	_player.stream = stream
	_player.bus = "Music"
	_player.volume_db = SILENT
	add_child(_player)
	_player.play()
	var level := float(_tracks[track].get("volume_db", 0.0))
	_player.create_tween().tween_property(_player, "volume_db", level, FADE)


func set_drive(amount: float) -> void:
	if is_equal_approx(amount, _drive):
		return
	var from := _drive
	_drive = amount
	if _layers == null:
		return
	if _layer_fade != null:
		_layer_fade.kill()
	_layer_fade = create_tween()
	_layer_fade.tween_method(_set_combat_level.bind(_layers), from, amount, FADE)


func _set_combat_level(share: float, layers: AudioStreamSynchronized) -> void:
	layers.set_sync_stream_volume(1, maxf(SILENT, linear_to_db(maxf(0.001, share))))


func _retire_player() -> void:
	if _layer_fade != null:
		_layer_fade.kill()
	_layers = null
	if _player == null:
		return
	var fade := _player.create_tween()
	fade.tween_property(_player, "volume_db", SILENT, FADE)
	fade.tween_callback(_player.queue_free)
	_player = null


## Region music has two stems. One synchronized stream keeps them locked together sample for sample.
func _music_stream(track: String) -> AudioStream:
	var stems: Array[AudioStream] = []
	for file: String in _files_for(track):
		var stem := _stream(file, "music")
		if stem == null:
			push_warning("Music file missing: %s" % file)
			return null
		if "loop" in stem:
			stem.set("loop", bool(_tracks[track].get("loop", true)))
		stems.append(stem)
	if stems.size() < 2:
		return null if stems.is_empty() else stems[0]
	_layers = AudioStreamSynchronized.new()
	_layers.stream_count = stems.size()
	for i in stems.size():
		_layers.set_sync_stream(i, stems[i])
	_set_combat_level(_drive, _layers)
	return _layers


func _files_for(track: String) -> Array:
	var entry: Dictionary = _tracks.get(track, {})
	if entry.has("files"):
		return [entry.files.calm, entry.files.combat]
	return [entry.file] if entry.has("file") else []


func _stream(file: String, kind: String) -> AudioStream:
	for path: String in [file, "res://assets/audio/" + file, "res://assets/audio/%s/%s" % [kind, file]]:
		if ResourceLoader.exists(path):
			return load(path)
	return null
