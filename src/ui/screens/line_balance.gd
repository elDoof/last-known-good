class_name LineBalance
extends RefCounted
## Breaks centred text so that its lines come out about equally long, the way a printer would set a card.
## Without it the last line is often a single word. Indents are dropped: they would push a line off its middle.

const CLOSE_ENOUGH := 6.0   ## Pixels.

static var _tags := RegEx.create_from_string("\\[/?[a-z_]+[^\\]]*\\]")  ## Lower case only: [Y/N] is text.


static func apply(text: String, font: Font, px: int, width: float) -> String:
	var out: PackedStringArray = []
	for paragraph in text.split("\n"):
		out.append("\n".join(_break(paragraph, font, px, _narrowest(paragraph, font, px, width))))
	return "\n".join(out)


## The narrowest measure that needs no more lines than the full one.
static func _narrowest(paragraph: String, font: Font, px: int, width: float) -> float:
	var lines := _break(paragraph, font, px, width).size()
	var too_narrow := 0.0
	var fits := width
	while fits - too_narrow > CLOSE_ENOUGH:
		var middle := (fits + too_narrow) * 0.5
		if _break(paragraph, font, px, middle).size() > lines:
			too_narrow = middle
		else:
			fits = middle
	return fits


static func _break(paragraph: String, font: Font, px: int, width: float) -> PackedStringArray:
	var lines: PackedStringArray = []
	var line := ""
	for word in paragraph.split(" "):
		var longer := word if line == "" else line + " " + word
		if line != "" and _width(longer, font, px) > width:
			lines.append(line)
			line = word
		else:
			line = longer
	lines.append(line)
	return lines


## Markup takes no room.
static func _width(text: String, font: Font, px: int) -> float:
	return font.get_string_size(_tags.sub(text, "", true), HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
