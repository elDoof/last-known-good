class_name SettingsSpec
extends RefCounted
## What the control panel shows: every key in Settings.DEFAULTS with a plain label and one line of explanation.

const OFF_ON := [[false, "Off"], [true, "On"]]
## Rows: {key, label, help, and either options [[value, text], ...] or slider [min, max, step] with a format}.
const TABS := {
	"Video": [
		{"key": "window_mode", "label": "Window", "help": "Borderless is the quickest to switch away from.", "options": [["fullscreen", "Borderless"], ["exclusive", "Exclusive"], ["windowed", "Windowed"]]},
		{"key": "vsync", "label": "V-sync", "help": "Stops the picture from tearing. Off gives the lowest delay.", "options": OFF_ON},
		{"key": "fps_cap", "label": "Frame rate limit", "help": "A lower limit keeps laptops cool and quiet.", "options": [[30, "30"], [60, "60"], [120, "120"], [144, "144"], [0, "None"]]},
		{"key": "quality", "label": "Quality", "help": "Sets the four options below together.", "options": [["low", "Low"], ["medium", "Medium"], ["high", "High"]]},
		{"key": "render_scale", "label": "3D resolution", "help": "Automatic finds what your computer can draw 60 times a second. Text and cards are always sharp.", "options": [[0.0, "Automatic"], [0.5, "50%"], [0.7, "70%"], [0.85, "85%"], [1.0, "100%"]]},
		{"key": "shadows", "label": "Shadows", "help": "Shadows cast by the main light.", "options": OFF_ON},
		{"key": "fog", "label": "Fog and light shafts", "help": "Haze and beams of light in fights, in events and on the desktop.", "options": OFF_ON},
		{"key": "depth_of_field", "label": "Depth of field", "help": "Blurs the background behind the fight. After 3D resolution, this one costs the most.", "options": OFF_ON},
		{"key": "ui_scale", "label": "Interface size", "help": "Makes cards, windows and buttons larger or smaller.", "slider": [0.8, 1.3, 0.05], "format": "percent"},
	],
	"Audio": [
		{"key": "vol_master", "label": "Everything", "help": "Overall volume.", "slider": [0.0, 1.0, 0.05], "format": "percent"},
		{"key": "vol_music", "label": "Music", "help": "", "slider": [0.0, 1.0, 0.05], "format": "percent"},
		{"key": "vol_sfx", "label": "Sound effects", "help": "Hits, cards and machines.", "slider": [0.0, 1.0, 0.05], "format": "percent"},
		{"key": "vol_ui", "label": "Interface", "help": "Clicks, windows and typing.", "slider": [0.0, 1.0, 0.05], "format": "percent"},
		{"key": "mute_unfocused", "label": "Mute in the background", "help": "Silences the game while another window is in front.", "options": OFF_ON},
	],
	"Gameplay": [
		{"key": "game_speed", "label": "Animation speed", "help": "How fast cards and attacks play out. The rules do not change.", "options": [[0.75, "0.75x"], [1.0, "1x"], [1.5, "1.5x"], [2.0, "2x"], [3.0, "3x"]]},
		{"key": "confirm_end_turn", "label": "Check before ending a turn", "help": "Asks if you still have CPU and a card to play, or if you are about to Overheat.", "options": OFF_ON},
		{"key": "show_tutorial", "label": "Hints in fights", "help": "Points things out the first time they matter. Turning this on shows all hints again.", "options": OFF_ON},
		{"key": "screen_tips", "label": "Tooltips", "help": "Explanations when you point at something.", "options": OFF_ON},
		{"key": "fast_travel", "label": "Fast travel", "help": "Skips the walk between stops on the map.", "options": OFF_ON},
		{"key": "skip_boot", "label": "Skip the start-up screen", "help": "Goes straight to the desktop.", "options": OFF_ON},
		{"key": "check_updates", "label": "Look for updates", "help": "Asks GitHub for a newer version when the game starts. Nothing is installed without asking you.", "options": OFF_ON},
	],
	"Accessibility": [
		{"key": "text_scale", "label": "Text size", "help": "For everything except the printing on cards.", "options": [[0.9, "Small"], [1.0, "Normal"], [1.12, "Large"], [1.25, "Largest"]]},
		{"key": "card_text_large", "label": "Large card text", "help": "Uses the largest rules text that fits on each card.", "options": OFF_ON},
		{"key": "high_contrast", "label": "High contrast", "help": "Whiter paper, lighter panels and darker text.", "options": OFF_ON},
		{"key": "reduce_motion", "label": "Reduce motion", "help": "No camera sway, tilting cards or window animation. Also turns shake off.", "options": OFF_ON},
		{"key": "reduce_flashing", "label": "Reduce flashing", "help": "No bright flashes, blinking lamps or misprint bursts.", "options": OFF_ON},
		{"key": "screen_shake", "label": "Screen shake", "help": "How hard the camera reacts to heavy hits.", "slider": [0.0, 1.0, 0.1], "format": "percent"},
		{"key": "crt_effects", "label": "Screen effects", "help": "Scan lines, grain and dark corners.", "slider": [0.0, 1.0, 0.1], "format": "percent"},
		{"key": "hold_to_drag", "label": "Drag cards", "help": "Off: click once to pick a card up, and again to play it.", "options": OFF_ON},
	],
	"Controls": [
		{"key": "pad_glyphs", "label": "Button names in hints", "help": "Automatic follows whatever you used last.", "options": [["auto", "Automatic"], ["keyboard", "Keyboard"], ["controller", "Controller"]]},
	],
}
const ICONS := {"Video": "ui/app_run", "Audio": "ui/app_settings", "Gameplay": "ui/deck", "Accessibility": "ui/info", "Controls": "ui/pad_a"}


static func keys_of(tab: String) -> Array:
	var keys: Array = TABS[tab].map(func(row: Dictionary) -> String: return row.key)
	return keys + ["bindings"] if tab == "Controls" else keys


static func show_value(row: Dictionary, value: Variant) -> String:
	return "%d%%" % roundi(float(value) * 100.0) if row.get("format", "") == "percent" else str(value)
