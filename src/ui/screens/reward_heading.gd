class_name RewardHeading
extends RefCounted
## The paper label over the place where it happened: what has ended, and what to think of it.

const PADDING := Vector2(22, 10)
const AT := Vector2(48, RunScreen.TOP + 20.0)

const PLAIN := ["Process ended", "Whatever it was holding is yours now."]
const ELITE := ["Elite process ended", "It had better things than most. It will not be needing them."]
const EVENT := ["Settled", "That could have been a conversation. You did try."]
const BOSS_LINE := "It is very quiet. Take what you need."


## `room` is the width there is beside the tray. Longer titles take a second line.
static func make(tier: String, boss: Array, room: float) -> Control:
	var words := _words(tier, boss)
	var col := UI.column(0)
	col.add_child(_line(words[0], 42, UI.INK, "heavy", room - PADDING.x * 2.0))
	col.add_child(_line(words[1], 22, UI.INK_SOFT, "italic", room - PADDING.x * 2.0))
	var plate := PanelContainer.new()
	plate.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.FLAT, UI.PAPER, 0.0, PADDING, 8.0))
	plate.position = AT
	plate.add_child(col)
	return plate


static func _line(text: String, px: int, color: Color, weight: String, room: float) -> Label:
	var out := UI.label(text, px, color, weight)
	# Measured with the font, because a label does not know its width before it is on the screen.
	if UI.font(weight).get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, UI.fs(px)).x > room:
		out.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		out.custom_minimum_size.x = room
	return out


static func _words(tier: String, boss: Array) -> Array:
	match tier:
		"elite":
			return ELITE
		"event":
			return EVENT
		"boss":
			var who: String = "The boss" if boss.is_empty() else Content.enemy(boss[0]).name.capitalize()
			return ["%s has stopped responding" % who, BOSS_LINE]
	return PLAIN


## A strip of label tape, for what a part of the tray is about.
static func tape(text: String) -> Control:
	var strip := PanelContainer.new()
	strip.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.FLAT, UI.OXBLOOD, 0.0, Vector2(12, 3)))
	strip.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	strip.add_child(UI.label(text.to_upper(), 22, UI.PUTTY_LIGHT, "mono"))
	return strip
