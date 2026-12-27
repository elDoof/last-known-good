class_name CreditFiles
extends RefCounted
## The licence lists in docs/licenses, read back into the game. Every *.csv there counts, so a new list needs no code.

const DIR := "res://docs/licenses"
const TEXTS := DIR + "/texts"
const FIELDS := ["file", "title", "author", "source_url", "license", "changes"]
const NAMES := {"CC0": "CC0 1.0", "OFL": "OFL 1.1", "CC-BY-4": "CC BY 4.0", "CC-BY-3": "CC BY 3.0", "MIT": "MIT"}
const OWN := "project original"
const TEXT_NAMES := {"CC0-1.0": "Creative Commons Zero 1.0", "OFL-DelaGothicOne": "Open Font License: Dela Gothic One",
	"OFL-DepartureMono": "Open Font License: Departure Mono", "OFL-IBMPlexSansCondensed": "Open Font License: IBM Plex Sans Condensed"}


## Every row of every list as a dictionary, plus "area", the name of its list.
static func rows() -> Array:
	var out := []
	for file in DirAccess.get_files_at(DIR):
		if file.get_extension() == "csv":
			out.append_array(_read(DIR.path_join(file)))
	return out


static func _read(path: String) -> Array:
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		push_error("Cannot read the licence list %s: %s" % [path, error_string(FileAccess.get_open_error())])
		return []
	var head := Array(file.get_csv_line())
	var out := []
	while not file.eof_reached():
		var cells := file.get_csv_line()
		if cells.size() < head.size():
			continue
		var row := {"area": path.get_file().get_basename()}
		for i in head.size():
			row[str(head[i])] = cells[i].strip_edges()
		out.append(row)
	return out


static func license_name(raw: String) -> String:
	for start: String in NAMES:
		if raw.to_upper().replace(" ", "-").begins_with(start):
			return NAMES[start]
	return raw


static func is_own(row: Dictionary) -> bool:
	return str(row.license).to_lower() == OWN


## Other people's work, one entry per title: {title, author, license, area, links, changes, files}. Sorted by author.
static func works(area := "") -> Array:
	var found := {}
	for row: Dictionary in rows():
		if is_own(row) or (area != "" and row.area != area):
			continue
		var key := "%s|%s|%s" % [row.author, row.title, license_name(row.license)]
		var old: Dictionary = found.get(key, {"title": row.title, "author": row.author, "license": license_name(row.license), "area": row.area, "links": [], "changes": [], "files": []})
		found[key] = old.merged({"links": _with(old.links, row.source_url), "changes": _with(old.changes, row.changes), "files": _with(old.files, row.file)}, true)
	var out := found.values()
	out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		return str(a.title).naturalnocasecmp_to(b.title) < 0 if a.author == b.author else str(a.author).naturalnocasecmp_to(b.author) < 0)
	return out


static func _with(list: Array, entry: String) -> Array:
	return list if entry in ["", "none"] or entry in list else list + [entry]


static func own_titles() -> Array:
	var out := []
	for row: Dictionary in rows().filter(is_own):
		out = _with(out, row.title)
	return out


## Licence texts as [name, text], the ones for this game first, then the engine and what it is built from.
static func texts() -> Array:
	var out := []
	for file in DirAccess.get_files_at(TEXTS):
		if file.get_extension() == "txt":
			out.append([TEXT_NAMES.get(file.get_basename(), file.get_basename()), FileAccess.get_file_as_string(TEXTS.path_join(file))])
	return out


static func engine_texts() -> Array:
	var out := [["Godot Engine", Engine.get_license_text()]]
	var info := Engine.get_license_info()
	for name: String in info:
		out.append([name, str(info[name])])
	return out
