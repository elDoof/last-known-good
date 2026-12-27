class_name BootLog
extends RefCounted
## What the machine says while it starts. The device list is the player's profile, read out as hardware.

const MEMORY := "<memory>"
const FAST := 0.10
const SLOW := 0.22
const DOTS := 31
## Lines from the story file that vary from one start to the next.
const CHATTER := ["Keyboard", "Mouse", "Fan 12", "Secondary drive", "Floppy drive", "Printer", "Clock", "Uptime"]


static func is_first() -> bool:
	return Profile.stat("runs") == 0 and not SaveManager.has_run()


## True when the log ends in the question instead of the desktop.
static func asks() -> bool:
	return is_first() or SaveManager.has_run()


static func lines() -> Array:
	Content.ensure()
	var story: Array = Content.story.get("boot", [])
	var out := [[str(story[0]) if not story.is_empty() else "PRUITT & LYLE BIOS 4.06", "beep", SLOW], ["This copy is licensed to: NIGHT DESK", "dim", SLOW], ["", "text", FAST],
		[MEMORY, "text", 0.0]]
	out.append_array(_chatter(story))
	out.append(["", "text", FAST])
	out.append_array(_devices())
	out.append(["", "text", FAST])
	out.append(_row("Operator", "stepped away", SLOW))
	out.append(_row("Last known good configuration", "found", SLOW))
	out.append(_row("Loading DIAG", "already running", 0.35))
	return out


static func _row(name: String, value: String, pause := FAST, color := "text") -> Array:
	return ["%s %s %s" % [name, ".".repeat(maxi(2, DOTS - name.length())), value], color, pause]


static func memory_line(kilobytes: int, done: bool) -> String:
	return str(_row("Memory", "%dK%s" % [kilobytes, " OK. That is a lot" if done else ""])[0])


## Four different remarks per start, always the same ones for the same number of runs.
static func _chatter(story: Array) -> Array:
	var pool := story.filter(func(line: String) -> bool:
		return CHATTER.any(func(key: String) -> bool: return line.begins_with(key + " ..")))
	var out := []
	var first := Profile.stat("runs") * 3
	for i in mini(4, pool.size()):
		var parts := (pool[(first + i) % pool.size()] as String).split(" .......... ")
		out.append(_row(parts[0], parts[1] if parts.size() > 1 else "OK"))
	return out


static func _devices() -> Array:
	var out := [["Detecting devices", "bright", SLOW]]
	if is_first():
		out.append(_row("  REDLINE", "present, warm", FAST))
		out.append(_row("  Others", "not answering yet", FAST, "dim"))
		out.append(_row("  Last login", "never logged out", SLOW))
		return out
	for id: String in Content.characters:
		var info := Content.character(id)
		if Profile.is_unlocked(id):
			var wins := Profile.stat("won_" + id)
			out.append(_row("  " + info.name, "rank %d%s" % [Profile.rank(id), ", %d won" % wins if wins > 0 else ""]))
		else:
			out.append(_row("  Unknown device", "no driver", FAST, "dim"))
	out.append(_row("  Last login", _last_login(), FAST))
	if not Profile.history.is_empty():
		var last: Dictionary = Profile.history[0]
		if last.won:
			out.append(_row("  Last failure", "none. Logged as unusual", SLOW))
		else:
			out.append(_row("  Last failure", "%s, act %d" % [DeskText.killer_name(last.killer), int(last.act)], SLOW, "warn"))
	return out


static func _last_login() -> String:
	var days := DeskText.days_away()
	if days <= 0:
		return "today"
	if days == 1:
		return "yesterday"
	return "%d days ago. We kept the desk warm" % days if days < 60 else "%d days ago. We had started to wonder" % days


static func question() -> Array:
	var out := [["", "text"]]
	if SaveManager.has_run() and not is_first():
		var run := SaveManager.load_run()
		if run != null:
			out.append(["%s, act %d, Integrity %d/%d, %d cards" % [Content.character(run.character).name, mini(run.act, 3), run.hp, run.max_hp, run.deck.size()], "text"])
	out.append(["Last session ended unexpectedly. Restore? [Y/N]", "bright"])
	return out
