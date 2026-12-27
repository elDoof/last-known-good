extends RefCounted
## Compares two saved runs. Used to check that quitting and continuing gives back the same run.

const KEEPS_COUNTING := ["seconds"]  ## The clock of the run goes on while the save is being loaded.
const PRECISION := 0.0001            ## JSON rounds the last digits.
const SHOWN := 160


## One line for every field that differs, as "field: before -> after".
static func changed(before: Dictionary, after: Dictionary) -> Array[String]:
	var out: Array[String] = []
	for key: String in before:
		if key in KEEPS_COUNTING:
			continue
		var was := JSON.stringify(_rounded(before[key]))
		var now := JSON.stringify(_rounded(after.get(key)))
		if was != now:
			var at := _first_difference(was, now)
			out.append("%s: ..%s -> ..%s" % [key, was.substr(at, SHOWN), now.substr(at, SHOWN)])
	return out


static func _first_difference(a: String, b: String) -> int:
	var at := 0
	while at < mini(a.length(), b.length()) and a[at] == b[at]:
		at += 1
	return maxi(0, at - 24)


static func _rounded(value: Variant) -> Variant:
	if value is float or value is int:  # A save turns 0.0 into 0.
		return snappedf(float(value), PRECISION)
	if value is Array:
		return value.map(_rounded)
	if value is Dictionary:
		var out := {}
		for key: Variant in value:
			out[key] = _rounded(value[key])
		return out
	return value
