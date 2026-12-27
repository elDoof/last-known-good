class_name MapDesk
extends Control
## What the map is lying on, and what else somebody left there.

## Region: two props as [name, size, turn], left and right of the sheet.
const PROPS := {
	"motherboard": [["multimeter", 300, 24], ["circuit_board", 330, -18]],
	"junkyard": [["plastic_crate", 320, -20], ["crt_tv", 320, 16]],
	"cooling": [["scope_instrument", 310, 14], ["aircon_unit", 330, -24]],
	"blackmarket": [["boombox", 340, 12], ["pocket_cassette", 240, -26]],
	"deadinternet": [["laptop", 340, 16], ["cardboard_box", 300, -14]],
	"mainframe": [["security_camera", 270, 205], ["tape_recorder", 290, -20]],
}
const PROP_RISE := 196.0  ## Middle of a prop above the bottom of the screen.

var _look: Dictionary
var _top: Texture2D  ## Kept here: a texture only used inside _draw() is gone before it reaches the screen.


static func make(region: String) -> MapDesk:
	var out := MapDesk.new()
	out._look = MapLayout.style(region)
	out._top = load("res://assets/textures/%s_albedo.webp" % out._look.top)
	out.set_anchors_preset(Control.PRESET_FULL_RECT)
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	out.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	out.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	out.resized.connect(out.queue_redraw)
	return out


## Puts the region's objects on both sides, `reach` pixels from the middle.
func add_props(region: String, reach: float) -> void:
	var list: Array = PROPS.get(region, [])
	for i in list.size():
		var prop := DeskProp.make(list[i][0], list[i][1], list[i][2])
		var side := -1.0 if i == 0 else 1.0
		var half: float = list[i][1] * 0.5
		prop.anchor_left = 0.5
		prop.anchor_right = 0.5
		prop.anchor_top = 1.0
		prop.anchor_bottom = 1.0
		prop.offset_left = side * reach - half
		prop.offset_right = side * reach + half
		prop.offset_top = -PROP_RISE - half
		prop.offset_bottom = -PROP_RISE + half
		add_child(prop)


func _draw() -> void:
	draw_texture_rect(_top, Rect2(Vector2.ZERO, size), true, Color(_look.desk))
