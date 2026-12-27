class_name StallLooks
extends RefCounted
## Air, materials and signs for the small places between fights, by region. Plain data; the places build with it.
## A material is a name from ART_BIBLE section 3, or [texture, repeat, tint] for a photographed surface.

const LOOKS := {
	"motherboard": {
		"light": {"sky": "#13221B", "ambient": ["#C0B998", 0.55], "key": ["#FFE4BA", 2.0, Vector3(-40, 32, 0)],
			"rim": ["#8FC0A6", 1.3, Vector3(-20, 205, 0)], "fog": ["#1D3128", 0.012], "env": "motherboard"},
		"wall": ["painted_metal", 0.35, "#6F8A74"], "trim": "putty_dark", "back": ["plastic", 0.5, "#BFB391"], "groove": "putty_dark", "board": "putty_dark", "rail": "putty",
		"counter": ["wood_bench", 0.4, "#E8D2B4"], "front": ["painted_metal", 0.4, "#2F5E4B"], "awning": ["pcb_green", "bone"], "floor": ["concrete", 0.3, "#5F6B5C"],
		"warm": "#FFD9A0", "plate": "pcb_green", "gloss": 0.08, "sign": "LICENSED VENDOR", "small": "No. 4 of 4. The others retired.",
	},
	"junkyard": {
		"light": {"sky": "#2A1A12", "ambient": ["#C09A78", 0.5], "key": ["#FFC48A", 2.1, Vector3(-32, 36, 0)],
			"rim": ["#FF9A5C", 1.5, Vector3(-16, 200, 0)], "fog": ["#4A2F1F", 0.014], "env": "junkyard"},
		"wall": ["rusty_enamel", 0.3, "#8A7460"], "trim": "rust", "back": ["plastic_worn", 0.5, "#B2925E"], "groove": "rust", "board": "dark_steel", "rail": "yellowed",
		"counter": ["wood_bench", 0.35, "#C99E74"], "front": ["rusty_enamel", 0.4, "#8A5A3C"], "awning": ["rust", "bone"], "floor": ["concrete", 0.3, "#7A6550"],
		"warm": "#FFB870", "plate": "rust", "sign": "AS SEEN", "small": "And mostly as is.",
	},
	"cooling": {
		"gloss": 0.06,
		"light": {"sky": "#2A363B", "ambient": ["#C4D4DA", 0.5], "key": ["#E8F2F4", 1.35, Vector3(-44, 30, 0)],
			"rim": ["#9FD0E0", 0.35, Vector3(-34, 205, 0)], "fog": ["#5C7079", 0.02], "env": "cooling"},
		"wall": ["painted_metal", 0.4, "#A9BCC0"], "trim": "steel", "back": ["painted_metal", 0.5, "#C6D3D4"], "groove": "teal", "board": "steel", "rail": "bone",
		"counter": ["painted_metal", 0.4, "#93A6AB"], "front": ["painted_metal", 0.4, "#6B8A92"], "awning": ["teal", "bone"], "floor": ["concrete", 0.3, "#8C9A9C"],
		"warm": "#FFE3BC", "plate": "oxblood", "sign": "WARM THINGS", "small": "None of them are food.",
	},
	"blackmarket": {
		"light": {"sky": "#160E09", "ambient": ["#A78358", 0.36], "key": ["#FFB458", 1.7, Vector3(-46, 30, 0)],
			"rim": ["#E07A32", 1.4, Vector3(-20, 200, 0)], "fog": ["#2E1D10", 0.02], "env": "blackmarket"},
		"wall": ["tarp", 0.35, "#5F5B4A"], "trim": "brass", "back": ["wood_bench", 0.35, "#A37B52"], "groove": "cloth_dark", "board": "dark_steel", "rail": "brass",
		"counter": ["wood_bench", 0.4, "#A87C54"], "front": ["tarp", 0.4, "#4A5442"], "awning": ["oxblood", "sepia"], "floor": ["concrete", 0.3, "#4B3D30"],
		"warm": "#FFB14E", "plate": "oxblood", "sign": "UMBRELLAS", "small": "Ask about the umbrellas.",
	},
	"deadinternet": {
		"light": {"sky": "#57506A", "ambient": ["#B9AEC6", 0.42], "key": ["#F6E8DC", 1.7, Vector3(-46, 30, 0)],
			"rim": ["#C9B0DC", 1.4, Vector3(-20, 205, 0)], "fog": ["#71667F", 0.012], "env": "deadinternet"},
		"wall": ["paper", 0.4, "#6F6585"], "trim": "sepia", "back": ["cardboard", 0.4, "#C7B49A"], "groove": "sepia", "board": "lavender", "rail": "bone",
		"counter": ["wood_bench", 0.4, "#BBA5A4"], "front": ["plastic_worn", 0.4, "#5F5577"], "awning": ["lavender", "bone"], "floor": ["concrete", 0.3, "#8E8496"],
		"warm": "#F6DFC8", "plate": "cloth_dark", "sign": "BACK SOON", "small": "Since a Friday.",
	},
	"mainframe": {
		"light": {"sky": "#08080A", "ambient": ["#A6A8A4", 0.34], "key": ["#FFFDF4", 1.9, Vector3(-62, 18, 0)],
			"rim": ["#D8503A", 1.1, Vector3(-14, 200, 0)], "fog": ["#141416", 0.02], "env": "mainframe"},
		"wall": ["dark_steel", 0.35, "#3C3D40"], "trim": "graphite", "back": ["brushed_steel", 0.4, "#77776F"], "groove": "graphite", "board": "graphite", "rail": "bone",
		"counter": ["brushed_steel", 0.4, "#85857C"], "front": ["dark_steel", 0.4, "#2C2D30"], "awning": ["graphite", "bone"], "floor": ["dark_steel", 0.4, "#2F3032"],
		"warm": "#FFF1D8", "plate": "graphite", "sign": "STAFF SHOP", "small": "Exact change, please. For ever.",
	},
}


static func of(region: String) -> Dictionary:
	return LOOKS.get(region, LOOKS.mainframe if region == "secret" else LOOKS.motherboard)


## Turns a material entry into something Diorama's builders accept.
static func stuff(spec: Variant) -> Variant:
	return Diorama.surface(spec[0], spec[1], Color(spec[2])) if spec is Array else spec
