class_name RegionLooks
extends RefCounted
## The look of each region as plain data: air, lights, ground and weather. RegionSet turns it into nodes.
## Values are tuned by eye with tools/blender/env/view.sh; change one region at a time and look at it.

## Order must match PALETTE in tools/blender/env/envkit.py.
const PALETTE := ["putty", "putty_dark", "yellowed", "bone", "graphite", "black_glass", "smoke", "clear_tint", "pcb_green", "pcb_navy",
	"copper", "brass", "gold_pin", "steel", "dark_steel", "rust", "rubber", "orange", "oxblood", "teal", "paper", "card_stock", "ribbon",
	"cloth_dark", "tarp", "frost", "ice", "dust", "fur", "keycap", "keycap_dark", "label", "screen_amber", "screen_green", "screen_white",
	"led_red", "led_amber", "led_green", "led_white", "lavender", "sepia", "glass", "toner", "magenta", "case", "window", "window_cold",
	"shade", "trace", "silk", "snow", "soil", "blink_red", "blink_amber", "blink_green",
	"office_blue", "lamp_warm"]
## Colours that only region sets use: [colour, roughness, metal, wear, grime, glow, kind]. Kind 1 blinks, 2 is a window.
const EXTRA := {
	"screen_amber": ["#FFB347", 0.2, 0.0, 0.0, 0.0, 1.1, 0], "screen_green": ["#A7D98A", 0.2, 0.0, 0.0, 0.0, 1.0, 0],
	"screen_white": ["#E9EEDF", 0.2, 0.0, 0.0, 0.0, 1.0, 0], "led_red": ["#FF2A12", 0.3, 0.0, 0.0, 0.0, 3.0, 0],
	"led_amber": ["#FFA030", 0.3, 0.0, 0.0, 0.0, 2.6, 0], "led_green": ["#7FE055", 0.3, 0.0, 0.0, 0.0, 2.2, 0],
	"led_white": ["#FFF3DC", 0.3, 0.0, 0.0, 0.0, 2.6, 0], "blink_red": ["#FF2A12", 0.3, 0.0, 0.0, 0.0, 3.2, 1],
	"blink_amber": ["#FFA030", 0.3, 0.0, 0.0, 0.0, 2.8, 1], "blink_green": ["#7FE055", 0.3, 0.0, 0.0, 0.0, 2.4, 1],
	"window": ["#FFB56A", 0.5, 0.0, 0.0, 0.0, 1.0, 2], "window_cold": ["#CFE4EA", 0.5, 0.0, 0.0, 0.0, 0.9, 2],
	"case": ["#D8CDB4", 0.55, 0.0, 0.6, 0.8, 0.0, 0], "shade": ["#0D0C0B", 0.9, 0.0, 0.0, 0.0, 0.0, 0],
	"trace": ["#3E8A6A", 0.35, 0.2, 0.2, 0.5, 0.0, 0], "silk": ["#C9CDBE", 0.7, 0.0, 0.0, 0.7, 0.0, 0],
	"snow": ["#DCE8EC", 0.9, 0.0, 0.0, 0.05, 0.0, 0], "soil": ["#5A4632", 0.95, 0.0, 0.0, 0.5, 0.0, 0],
	"ice": ["#A9CBD6", 0.12, 0.0, 0.5, 0.05, 0.05, 0], "glass": ["#8FA19E", 0.06, 0.0, 0.0, 0.2, 0.0, 0],
	"rust": ["#5E3B2A", 0.9, 0.05, 0.4, 0.9, 0.0, 0], "smoke": ["#2E2821", 0.12, 0.0, 0.0, 0.2, 0.0, 0], "clear_tint": ["#9FB6B2", 0.1, 0.0, 0.0, 0.2, 0.0, 0],
	"office_blue": ["#4A6FA5", 0.85, 0.0, 0.5, 0.25, 0.0, 0], "lamp_warm": ["#FFC27A", 0.4, 0.0, 0.0, 0.0, 2.2, 0],
}
const CASES := ["#CDBF9F", "#B9AA88", "#C2A05A", "#8E8672", "#D8CDB4"]

## A plain dark studio for any region without a finished look, and the source of every value a look leaves out.
const NEUTRAL := {
	"air": {"fog": "#23211E", "from": 16.0, "to": 70.0, "curve": 1.0, "amount": 0.9, "ambient": "#7E7A72", "ambient_energy": 0.45, "reflect": 0.35, "exposure": 1.05},
	"back": {"low": "#3A352E", "middle": "#24211E", "high": "#121110", "middle_at": 0.2},
	"key": ["#FFE2BC", 2.6, Vector2(-38, 38), 20.0],
	"rim": ["#A9C0C4", 2.2, Vector3(-18, 160, 0)], "fill": ["#8E97A0", 0.35, Vector3(-20, -25, 0)],
	"world": ["#B9AE9C", 0.6, Vector3(-30, 205, 0)],
	"set": {"value": 0.75, "soil": "#26221C", "soil_height": 0.6, "settle": "#6B6355", "settle_amount": 0.25},
	"ground": {"base": "concrete", "over": "dust", "base_tint": "#6E6A62", "over_tint": "#5A554B", "base_scale": 0.16, "over_scale": 0.22, "over_amount": 0.4, "falloff": 0.6},
	"lights": {}, "weather": ["dust"], "mote": "#FFE9C8", "shaft": ["#FFF0D8", 0.12],
}
## Key light: [colour, energy, (degrees left of the camera are negative, degrees up), cone angle]. Others: [colour, energy, angles].
const LOOKS := {
	"motherboard": {
		"air": {"fog": "#263E35", "from": 16.0, "to": 84.0, "curve": 0.9, "amount": 0.9, "ambient": "#6E8C80", "ambient_energy": 0.40, "reflect": 0.35, "exposure": 1.05},
		"back": {"low": "#93AA8A", "middle": "#557466", "high": "#182622", "middle_at": 0.2, "glow": "#6E7848", "glow_at": Vector2(-0.16, 0.04), "glow_size": Vector2(0.5, 0.08),
			"cloud": 0.35, "cloud_color": "#12241F", "cloud_scale": Vector2(0.8, 7.0)},
		"key": ["#FFDDAE", 2.7, Vector2(-40, 40), 20.0],
		"rim": ["#8FD8B6", 2.4, Vector3(-18, 158, 0)], "fill": ["#7FA39A", 0.35, Vector3(-20, -25, 0)],
		"world": ["#6FA88E", 0.8, Vector3(-24, 214, 0)],
		"set": {"value": 0.72, "soil": "#12281F", "soil_height": 0.5, "settle": "#4E5F50", "settle_amount": 0.22},
		"ground": {"base": "pcb", "over": "dust", "wash": "#3A5A4C", "wash_amount": 0.94, "base_tint": "#B8B8B0", "over_tint": "#3E5146", "base_scale": 0.14, "over_scale": 0.3, "over_amount": 0.22, "rough_add": 0.12, "bump": 0.5, "metal": 0.4, "falloff": 0.55},
		"lights": {"booth": ["#FFB56A", 1.6, 4.0], "signal": ["#FF3A20", 1.2, 4.0], "street": ["#FFC07A", 2.2, 6.0], "hall": ["#FFB56A", 5.0, 12.0]},
		"weather": ["dust"], "mote": "#E6EBC8", "shaft": ["#CFE6C8", 0.14], "sweep": 0.16,
	},
	"junkyard": {
		"air": {"fog": "#523829", "from": 14.0, "to": 95.0, "curve": 1.0, "amount": 0.86, "ambient": "#74768A", "ambient_energy": 0.56, "reflect": 0.35, "exposure": 1.05},
		"back": {"low": "#BF7A48", "middle": "#74504A", "high": "#2A2833", "middle_at": 0.13, "glow": "#FF9A4A", "glow_at": Vector2(-0.20, 0.03), "glow_size": Vector2(0.42, 0.09),
			"cloud": 0.75, "cloud_color": "#3A2A2C", "cloud_scale": Vector2(0.7, 6.0)},
		"key": ["#FFC58A", 2.6, Vector2(-52, 26), 21.0],
		"rim": ["#FF9A5C", 2.4, Vector3(-16, 160, 0)], "fill": ["#8E97B0", 0.35, Vector3(-20, -25, 0)],
		"world": ["#FF9C5E", 0.8, Vector3(-9, 205, 0)],
		"set": {"value": 0.72, "soil": "#2E2118", "soil_height": 0.7, "settle": "#7A6248", "settle_amount": 0.35},
		"ground": {"base": "concrete", "over": "rust", "base_tint": "#8A6E52", "over_tint": "#5E4A3E", "base_scale": 0.16, "over_scale": 0.22, "over_amount": 0.5, "falloff": 0.5},
		"lights": {"screen": ["#FFB347", 1.6, 3.6], "fire": ["#FF7A2C", 4.0, 8.0]},
		"weather": ["dust"], "mote": "#FFD2A0", "steam": "#4A3A32",
	},
	"cooling": {
		"air": {"fog": "#3F5863", "from": 15.0, "to": 75.0, "curve": 1.0, "amount": 0.86, "ambient": "#7D95A2", "ambient_energy": 0.46, "reflect": 0.4, "exposure": 1.02},
		"back": {"low": "#7E9CA8", "middle": "#4E6975", "high": "#1C2A32", "middle_at": 0.15, "glow": "#7F969C", "glow_at": Vector2(-0.10, 0.10), "glow_size": Vector2(0.30, 0.12)},
		"key": ["#DCEAF2", 2.4, Vector2(-46, 46), 21.0],
		"rim": ["#9ED6EA", 2.3, Vector3(-20, 162, 0)], "fill": ["#8AA0B4", 0.4, Vector3(-20, -25, 0)],
		"world": ["#A9CBDA", 0.9, Vector3(-34, 222, 0)],
		"set": {"value": 0.66, "soil": "#8FA6AE", "soil_height": 0.45, "settle": "#C9D9DF", "settle_amount": 0.85},
		"ground": {"base": "dark_steel", "over": "frost", "base_tint": "#8FA0AA", "over_tint": "#5E737E", "base_scale": 0.22, "over_scale": 0.18, "over_amount": 0.48, "rough_mul": 0.8, "over_rough": 0.9, "tile": 1.6, "joint": 0.03, "joint_color": "#0C1418", "falloff": 0.45},
		"lights": {"ice": ["#BFE6F2", 5.0, 8.0], "heater": ["#FF8A3C", 1.6, 3.4]},
		"weather": ["snow"], "mote": "#EAF4F8", "steam": "#A9C0C8", "shaft": ["#DCEEF4", 0.16],
	},
	"blackmarket": {
		"air": {"fog": "#232233", "from": 15.0, "to": 66.0, "curve": 0.9, "amount": 0.86, "ambient": "#70769A", "ambient_energy": 0.46, "reflect": 0.3, "exposure": 1.08},
		"back": {"low": "#3C3850", "middle": "#1E1D2C", "high": "#0C0B12", "middle_at": 0.16, "glow": "#5A3E2A", "glow_at": Vector2(-0.12, 0.03), "glow_size": Vector2(0.4, 0.12)},
		"key": ["#FFD9A2", 2.7, Vector2(-30, 46), 20.0],
		"rim": ["#8FA4E0", 2.4, Vector3(-22, 162, 0)], "fill": ["#7C86A8", 0.45, Vector3(-16, -28, 0)],
		"world": ["#8490BC", 0.6, Vector3(-42, 214, 0)],
		"set": {"value": 0.8, "soil": "#1B1A20", "soil_height": 0.4, "settle": "#4A4650", "settle_amount": 0.18},
		"ground": {"base": "dark_steel", "over": "rubber", "base_tint": "#8E8E9A", "over_tint": "#54545E", "base_scale": 0.2, "over_scale": 0.25, "over_amount": 0.5, "rough_mul": 0.85, "over_rough": 0.75, "tile": 2.4, "joint": 0.03, "falloff": 0.55},
		"lights": {"stall": ["#FFC070", 3.6, 5.5], "alley": ["#FFB868", 4.6, 8.0]},
		"weather": ["dust"], "mote": "#FFCF96", "steam": "#6E6A78",
	},
	"deadinternet": {
		"air": {"fog": "#68627A", "from": 14.0, "to": 85.0, "curve": 1.0, "amount": 0.84, "ambient": "#8C889C", "ambient_energy": 0.50, "reflect": 0.35, "exposure": 1.0},
		"back": {"low": "#A8957F", "middle": "#746B8A", "high": "#39344A", "middle_at": 0.12, "glow": "#5A4C40", "glow_at": Vector2(-0.16, 0.02), "glow_size": Vector2(0.5, 0.07),
			"cloud": 0.6, "cloud_color": "#544D68", "cloud_scale": Vector2(0.9, 5.0), "dither": 0.9},
		"key": ["#F2E8EE", 2.2, Vector2(-40, 50), 22.0],
		"rim": ["#C9BEEA", 2.4, Vector3(-22, 160, 0)], "fill": ["#A8A0BC", 0.4, Vector3(-20, -25, 0)],
		"world": ["#B9B0C8", 0.75, Vector3(-32, 212, 0)],
		"set": {"value": 0.5, "soil": "#4E485C", "soil_height": 0.6, "settle": "#8A8294", "settle_amount": 0.4},
		"ground": {"base": "concrete", "over": "paper_crumpled", "base_tint": "#837F92", "over_tint": "#7A7484", "base_scale": 0.18, "over_scale": 0.2, "over_amount": 0.35, "tile": 2.0, "joint": 0.025, "checker": 0.16, "joint_color": "#1C1A24", "falloff": 0.4},
		"lights": {"counter": ["#FF5A3A", 0.8, 3.0]},
		"weather": ["ash"], "mote": "#D8D0E0", "panorama": "deadinternet",
	},
	"mainframe": {
		"air": {"fog": "#2E2A26", "from": 15.0, "to": 78.0, "curve": 0.85, "amount": 0.86, "ambient": "#85838C", "ambient_energy": 0.42, "reflect": 0.35, "exposure": 1.08},
		"back": {"low": "#2E2A26", "middle": "#191715", "high": "#0A0909", "middle_at": 0.2},
		"key": ["#FFF3DE", 2.8, Vector2(-26, 50), 20.0],
		"rim": ["#FFE2BC", 1.6, Vector3(-18, 164, 0)], "fill": ["#8E94A6", 0.35, Vector3(-16, -28, 0)],
		"world": ["#C9BFAE", 0.55, Vector3(-46, 206, 0)],
		"set": {"value": 0.72, "soil": "#1A1815", "soil_height": 0.4, "settle": "#5A544A", "settle_amount": 0.2},
		"ground": {"base": "concrete", "over": "dust", "base_tint": "#8C867C", "over_tint": "#5A544A", "base_scale": 0.12, "over_scale": 0.3, "over_amount": 0.12, "rough_mul": 0.35, "tile": 1.8, "joint": 0.02, "checker": 0.45, "joint_color": "#050505", "bump": 0.15, "falloff": 0.4},
		"lights": {"votive": ["#FF3A22", 1.6, 4.0], "pool": ["#FFF0D8", 3.0, 6.0], "rose": ["#FFC98A", 8.0, 20.0]},
		"weather": ["dust"], "mote": "#FFF4DC", "shaft": ["#FFF2DC", 0.26],
	},
	"secret": {
		"air": {"fog": "#403A32", "from": 14.0, "to": 70.0, "curve": 0.9, "amount": 0.9, "ambient": "#8E8674", "ambient_energy": 0.52, "reflect": 0.3, "exposure": 1.02},
		"back": {"low": "#5E5240", "middle": "#3A332A", "high": "#1A1713", "middle_at": 0.2},
		"key": ["#FFEFD2", 2.4, Vector2(-44, 42), 21.0],
		"rim": ["#E8DCC4", 2.2, Vector3(-20, 162, 0)], "fill": ["#A39C8C", 0.4, Vector3(-20, -25, 0)],
		"world": ["#D8C9A8", 0.6, Vector3(-38, 214, 0)],
		"set": {"value": 0.62, "soil": "#4A4234", "soil_height": 0.3, "settle": "#8A7E68", "settle_amount": 0.12},
		"ground": {"base": "paper", "over": "concrete", "base_tint": "#787264", "over_tint": "#68614F", "base_scale": 0.2, "over_scale": 0.15, "over_amount": 0.2, "tile": 2.0, "joint": 0.02, "joint_color": "#3A3226", "bump": 0.3, "falloff": 0.5},
		"lights": {"cursor": ["#E4E2D4", 6.0, 16.0], "lamp": ["#FFC27A", 3.4, 4.2]},
		"weather": ["dust"], "mote": "#FFF0CC", "panorama": "mainframe",
	},
}


## The look of a region, with anything it does not state filled in from NEUTRAL.
static func of(region: String) -> Dictionary:
	var out: Dictionary = NEUTRAL.duplicate(true)
	out.merge(LOOKS.get(region, {}), true)
	return out
