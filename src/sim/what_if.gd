class_name WhatIf
extends RefCounted
## Lends out fields of a fight for a look ahead and puts every one of them back afterwards. Lists and
## dictionaries are lent as copies, so they can be changed freely in between.

var _before: Array = []


func borrow(owner: Object, fields: Array) -> void:
	for field: String in fields:
		var value: Variant = owner.get(field)
		_before.append([owner, field, value])
		if value is Array or value is Dictionary:
			owner.set(field, value.duplicate())


## The latest loan goes back first, so a field that was borrowed twice ends up as it was at the start.
func give_back() -> void:
	while not _before.is_empty():
		var entry: Array = _before.pop_back()
		(entry[0] as Object).set(entry[1], entry[2])
