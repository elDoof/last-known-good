class_name VendorTalk
extends RefCounted
## Picks what the Vendor says from data/vendor.json, by moment and region, without repeating itself.
## Only words: nothing here touches the run or its random streams.

const PATH := "res://data/vendor.json"
const MEMORY := 30
const LOCAL_SHARE := 0.6  ## How often a greeting is about the place, when there is one for it.
const HURT := 0.35
const RICH := 260

static var _items: Array = []
static var _said: Array[String] = []


static func items() -> Array:
	if _items.is_empty():
		var raw: Variant = Content.read_json(PATH)
		if raw is Dictionary:
			_items = raw.get("items", [])
	return _items


## A line for a moment, or "" when there is none.
static func line(when: String, region := "") -> String:
	var pool := items().filter(func(i: Dictionary) -> bool: return i.when == when)
	var local := pool.filter(func(i: Dictionary) -> bool: return i.get("region", "") == region and region != "")
	var general := pool.filter(func(i: Dictionary) -> bool: return not i.has("region"))
	var first := local if not local.is_empty() and (general.is_empty() or randf() < LOCAL_SHARE) else general
	var options: Array = first.map(func(i: Dictionary) -> String: return i.text)
	if when == "browse":
		options.append_array(Content.story.get("vendor", []).map(func(t: String) -> String: return t.trim_prefix("\"").trim_suffix("\"")))
	return _fresh(options)


## What to say when somebody comes in.
static func greeting(run: RunState) -> String:
	var visits := run.history.filter(func(h: Dictionary) -> bool: return h.type == "shop").size()
	if float(run.hp) / run.max_hp <= HURT:
		return line("hurt")
	if run.mod("shop_discount") > run.rule("shop_discount") and randf() < 0.5:
		return line("loyal")
	if run.scrap >= RICH and randf() < 0.6:
		return line("rich")
	if visits > 1 and randf() < 0.4:
		return line("again")
	return line("greet", run.region)


static func _fresh(options: Array) -> String:
	if options.is_empty():
		return ""
	var unsaid := options.filter(func(t: String) -> bool: return not (t in _said))
	var picked: String = (options if unsaid.is_empty() else unsaid).pick_random()
	_said.erase(picked)
	_said.append(picked)
	if _said.size() > MEMORY:
		_said.pop_front()
	return picked
