class_name RubberStamp
extends Control
## A word in a double frame, stamped by hand: tilted, unevenly inked, and it lands with a thump.

const PAD := Vector2(0.30, 0.17)   ## Room around the word, in letter heights.
const FRAME := 0.085
const LAND_SECONDS := 0.11

var text := ""
var ink := UI.OXBLOOD
var letter := 84


static func make(word: String, height := 84, color := UI.OXBLOOD, tilt := -7.0) -> RubberStamp:
	var out := RubberStamp.new()
	out.text = word
	out.letter = height
	out.ink = color
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	out.custom_minimum_size = out._word_size() + Vector2(PAD.x, PAD.y) * height * 2.0
	out.size = out.custom_minimum_size
	out.pivot_offset = out.size * 0.5
	out.rotation_degrees = tilt
	var press := ShaderMaterial.new()
	press.shader = load("res://src/ui/screens/stamp.gdshader")
	press.set_shader_parameter("seed", float(word.hash() % 97))
	out.material = press
	return out


func _word_size() -> Vector2:
	return Vector2(UI.font("display").get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, letter).x, letter * 0.98)


func _draw() -> void:
	var font := UI.font("display")
	var line := letter * FRAME
	draw_rect(Rect2(Vector2.ZERO, size).grow(-line * 0.5), ink, false, line)
	draw_rect(Rect2(Vector2.ZERO, size).grow(-line * 1.9), ink, false, line * 0.35)
	var box := _word_size()
	var base := (size.y - box.y) * 0.5 + letter * 0.86
	draw_string(font, Vector2((size.x - box.x) * 0.5, base), text, HORIZONTAL_ALIGNMENT_LEFT, -1, letter, ink)


## Comes down on the paper.
func land() -> void:
	Audio.play("hit_heavy", 0.8)
	if Settings.val("reduce_motion"):
		return
	scale = Vector2.ONE * 1.55
	modulate.a = 0.0
	var tween := create_tween().set_parallel()
	tween.tween_property(self, "scale", Vector2.ONE, LAND_SECONDS).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tween.tween_property(self, "modulate:a", 1.0, LAND_SECONDS * 0.6)
