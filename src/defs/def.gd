class_name Def
extends Resource
## Base for every content definition. Filled once from JSON by Content and read-only afterwards.

@export var id := ""
@export var name := ""
@export_multiline var flavor := ""


func fill(data: Dictionary) -> Def:
	for key: String in data:
		if key in self:
			set(key, data[key])
	return self
