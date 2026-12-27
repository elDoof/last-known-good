class_name DeskText
extends RefCounted
## Words for the desktop that depend on how far the player has come.

const PAGE := [
	"................", "..##########....", "..#oooooooo##...", "..#oooooooo#o#..", "..#oooooooo####.", "..#ooooooooooo#.",
	"..#oIIIIIIIIoo#.", "..#ooooooooooo#.", "..#oIIIIIIIoo.#.", "..#ooooooooooo#.", "..#oIIIIIIIIoo#.", "..#ooooooooooo#.",
	"..#oRRRRRoooo.#.", "..#ooooooooooo#.", "..#############.", "................"]
const README := """LAST KNOWN GOOD
README.TXT, revision 41

THANK YOU for installing this operating system. You did not install it. It was here.

SYSTEM REQUIREMENTS
  1 (one) operator, seated
  1 (one) chair, blue
  Tea

GETTING STARTED
  Press the orange button. It is always the orange button.

IF SOMETHING GOES WRONG
  Restore the last configuration that worked, and carry on from there. You do lose a bit. Whatever you did after tea will be gone.

KNOWN ISSUES
  - A box comes up and asks if you are still there. This is not a fault. (See: fault.)
  - The step into the machine hall. There isn't one.
  - Something keeps breaking the configuration. If you find out what, there is a form.

This file was last opened by: you, just now. Before that: also you."""


## A small text file in the style of the other icons, which has none of its own.
static func page_icon() -> Texture2D:
	var colors := {".": Color.TRANSPARENT, "#": UI.INK, "o": UI.PAPER, "I": UI.PUTTY_DARK, "R": UI.ORANGE}
	var image := Image.create_empty(16, 16, false, Image.FORMAT_RGBA8)
	for y in 16:
		for x in 16:
			image.set_pixel(x, y, colors.get((PAGE[y] as String)[x], UI.PAPER))
	return ImageTexture.create_from_image(image)


static func readme() -> String:
	return README


static func clock_line() -> String:
	var hour := int(Time.get_time_dict_from_system().hour)
	if hour < 5:
		return "It is the middle of the night. The night desk knows."
	if hour < 12:
		return "Good morning. The coffee machine says it is 1904."
	return "It is either this year or a hundred years ago." if hour < 18 else "Evening all."


## Days since the last finished run, or -1 when there is none.
static func days_away() -> int:
	if Profile.history.is_empty():
		return -1
	var then := Time.get_unix_time_from_datetime_string(str(Profile.history[0].date) + "T00:00:00")
	var now := Time.get_unix_time_from_datetime_string(Time.get_date_string_from_system() + "T00:00:00")
	return maxi(0, int((now - then) / 86400))


static func killer_name(id: String) -> String:
	if Content.enemies.has(id):
		return Content.enemy(id).name
	return "unknown"


## The locked character closest to being unlocked: {id, have, need}, or {}.
static func next_unlock() -> Dictionary:
	var best := {}
	var best_share := -1.0
	for id: String in Content.characters:
		if Profile.is_unlocked(id):
			continue
		var progress := unlock_progress(id)
		var share := float(progress.have) / maxf(1.0, progress.need)
		if share > best_share:
			best_share = share
			best = progress
	return best


## How far a character's unlock condition is. With several ways in, the one that is furthest along.
static func unlock_progress(id: String) -> Dictionary:
	var need: Dictionary = Content.character(id).get("unlock", {})
	var best := {"id": id, "have": 0, "need": 1}
	var best_share := -1.0
	for option: Dictionary in need.get("any", [need] if not need.is_empty() else []):
		var have := mini(Profile.stat(option.stat), int(option.gte))
		var share := float(have) / float(option.gte)
		if share > best_share:
			best_share = share
			best = {"id": id, "have": have, "need": int(option.gte)}
	return best


## The sticky note: something useful in the operator's handwriting. Returns [text, signature].
static func sticky() -> String:
	if Profile.stat("runs") == 0:
		return "New here?\nPress the orange button.\nIt is always the orange button."
	if not Content.daily_mods.is_empty() and Profile.stat("runs") >= 3 and Profile.stat("daily_runs") == 0:
		return "There is a Daily Job on the calendar. Same for everybody. No hurry. It goes at midnight."
	var next := next_unlock()
	if not next.is_empty() and Profile.stat("runs") % 2 == 1:
		var info := Content.character(next.id)
		return "%s wants a go.\n%s\n%s" % [info.name, info.unlock_text, "(%d of %d)" % [next.have, next.need] if next.need > 1 else ""]
	if Profile.flags.has("end_restore"):
		return "Back at six.\nMind the step.\n\nD."
	if Profile.stat("runs_won") > 0 and not Profile.flags.has("end_restore"):
		return "Three pieces of a key. The first elite in each act has one, if you leave its hardware behind."
	return after_run()


static func after_run() -> String:
	if Profile.history.is_empty():
		return "Mind the step.\nThere isn't one."
	var last: Dictionary = Profile.history[0]
	if last.won:
		return "It worked once.\nWrite down what you did."
	if str(last.killer) != "":
		return "Watch out for %s.\n\nIt is nothing personal. It never is." % killer_name(last.killer)
	return "You look under everything.\nHave a sit down."


## Recycle bin entries: [file name, what it says].
static func recycled() -> Array:
	var out := [
		["STAPLER.EXE", "Answers for the operator when she is out of the room. Removed by Internal Audit, finding 31. It never missed a shift."],
		["SANDWICH.BAK", "Egg. Destroyed on 8 November 1999. Somebody has kept the label."],
		["MANUAL.DOC", "The manual has been removed. Please see the manual."],
		["VOLCANO_LAST_PICTURE.BMP", "A volcano in crayon. The file has been restored once already. It was not its fault."],
		["WONT_FIX.STATUS", "A ticket status. Never used. She said that she wouldn't."],
		["SECOND_CHAIR_REQUEST.TXT", "Scored. Likelihood: low. Impact: see appendix. There is no appendix."]]
	for run: Dictionary in Profile.history.slice(0, 4):
		if not run.won:
			out.append(["%s_ACT%d.TMP" % [str(run.character).to_upper(), int(run.act)],
				"A configuration that did not work. %d cards, %d stops, stopped by %s. You went back to the last one that did." % [int(run.deck), int(run.floor), killer_name(run.killer)]])
	return out
