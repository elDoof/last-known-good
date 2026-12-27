extends SceneTree
## Renders SVG files with Godot's own rasteriser, so contact sheets show exactly what the game shows.
## Usage: godot --headless --path . -s tools/icons/render.gd -- <job.json>
## Job file: {"jobs":[{"src":"/abs/in.svg","dst":"/abs/out.png","scale":0.375}, ...]}

func _init() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	if args.is_empty():
		printerr("render.gd: missing job file")
		quit(2)
		return
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	if not parsed is Dictionary:
		printerr("render.gd: cannot read job file ", args[0])
		quit(2)
		return
	var failures: int = 0
	for job: Dictionary in parsed["jobs"]:
		if not _render(job):
			failures += 1
	print("render.gd: %d jobs, %d failed" % [parsed["jobs"].size(), failures])
	quit(1 if failures > 0 else 0)


func _render(job: Dictionary) -> bool:
	var image := Image.new()
	var error: Error = image.load_svg_from_string(FileAccess.get_file_as_string(job["src"]), job["scale"])
	if error != OK or image.is_invisible():
		printerr("render.gd: bad svg ", job["src"], " error ", error)
		return false
	return image.save_png(job["dst"]) == OK
