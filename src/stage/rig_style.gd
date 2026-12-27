class_name RigStyle
extends RefCounted
## How a machine carries itself: the way it waits, winds up, hits and turns up. One style per kind of body.
## A style changes the path of a movement, never its length, so the rules and the pictures stay in step.

## A pose: "at" (x counts toward the opponent, in units of the reach), "tilt" (positive leans back), "size".
const REST := {}
const STYLES := {
	# On two feet and in a hurry.
	"lunge": {"idle": "steady",
		"back": {"at": Vector3(-0.28, 0.04, 0), "tilt": 0.10}, "blow": {"at": Vector3(1.0, 0, 0), "tilt": -0.13},
		"cast": {"at": Vector3(0, 0.12, 0)}},
	# Everything it has, from above.
	"slam": {"idle": "heavy",
		"back": {"at": Vector3(-0.12, 0.42, 0), "tilt": 0.15, "size": Vector3(0.97, 1.05, 0.97)},
		"blow": {"at": Vector3(0.85, 0, 0), "tilt": -0.09, "size": Vector3(1.09, 0.87, 1.09)},
		"cast": {"at": Vector3(0, 0.06, 0), "size": Vector3(1.05, 1.03, 1.05)}},
	# Small, light, mostly legs.
	"hop": {"idle": "bouncy",
		"back": {"at": Vector3(-0.14, 0, 0), "size": Vector3(1.09, 0.80, 1.09)},
		"blow": {"at": Vector3(1.0, 0.34, 0), "tilt": -0.24, "size": Vector3(0.94, 1.10, 0.94)},
		"cast": {"at": Vector3(0, 0.30, 0), "size": Vector3(0.96, 1.06, 0.96)}},
	# Long bodies rear up first.
	"strike": {"idle": "swaying",
		"back": {"at": Vector3(-0.20, 0.10, 0), "tilt": 0.27, "size": Vector3(0.95, 1.11, 0.95)},
		"blow": {"at": Vector3(0.95, 0, 0), "tilt": -0.32, "size": Vector3(1.07, 0.92, 1.0)},
		"cast": {"at": Vector3(0, 0.04, 0), "tilt": 0.10, "size": Vector3(0.96, 1.09, 0.96)}},
	# Soft ones gather themselves and pour forward.
	"splat": {"idle": "breathing",
		"back": {"at": Vector3(-0.18, 0, 0), "size": Vector3(1.16, 0.76, 1.16)},
		"blow": {"at": Vector3(1.0, 0.10, 0), "tilt": -0.20, "size": Vector3(1.18, 0.90, 0.88)},
		"cast": {"at": Vector3(0, 0.05, 0), "size": Vector3(0.90, 1.15, 0.90)}},
	# Wheels: a run-up, and far too much speed.
	"roll": {"idle": "rolling", "boost": 7.0,
		"back": {"at": Vector3(-0.55, 0, 0), "tilt": 0.13}, "blow": {"at": Vector3(1.18, 0, 0), "tilt": -0.07},
		"cast": {"at": Vector3(-0.16, 0.05, 0), "tilt": 0.08}},
	# Nothing below the knee.
	"drift": {"idle": "floating", "fades_in": true,
		"back": {"at": Vector3(-0.10, 0.30, 0), "tilt": 0.07, "size": Vector3(0.94, 0.97, 0.94)},
		"blow": {"at": Vector3(0.75, 0.12, 0), "tilt": -0.18, "size": Vector3(1.12, 1.10, 1.12)},
		"cast": {"at": Vector3(0, 0.24, 0), "size": Vector3(1.04, 1.04, 1.04)}},
	# Gone, and then right in front of you.
	"blink": {"idle": "floating", "fades_in": true, "vanish": 0.72,
		"back": {"at": Vector3(-0.24, 0.05, 0), "tilt": 0.05, "size": Vector3(0.90, 1.05, 0.90)},
		"blow": {"at": Vector3(1.12, 0.06, 0), "tilt": -0.14, "size": Vector3(1.05, 1.05, 1.05)},
		"cast": {"at": Vector3(0, 0.16, 0), "size": Vector3(0.94, 1.06, 0.94)}},
	# A few frames are missing.
	"stutter": {"idle": "twitching", "steps": 3,
		"back": {"at": Vector3(-0.34, 0.07, 0), "tilt": 0.17}, "blow": {"at": Vector3(1.05, 0, 0), "tilt": -0.20},
		"cast": {"at": Vector3(0, 0.15, 0), "tilt": -0.07}},
	# Furniture, altars and office workers. They lean in, and that is enough.
	"recite": {"idle": "heavy",
		"back": {"at": Vector3(-0.05, 0.03, 0), "tilt": 0.06, "size": Vector3(0.98, 1.03, 0.98)},
		"blow": {"at": Vector3(0.30, 0, 0), "tilt": -0.09, "size": Vector3(1.05, 0.97, 1.05)},
		"cast": {"at": Vector3(0, 0.05, 0), "size": Vector3(1.02, 1.03, 1.02)}},
}
const MODELS := {
	"lunge": ["redline", "bootleg", "keygen_bard", "skimmer", "webcam_spy", "miner_hog", "watchdog", "feral_inkjet", "null_pointer",
		"loan_shark", "frost_rack", "macro_thug", "raid_disk", "vrm_hydra", "ransomware_esq", "y2k"],
	"slam": ["solder", "compactor", "legacy_titan", "swollen_cap", "southbridge", "defender_prime", "landfill_king", "laserjet_rex",
		"quarantine_unit", "forum_troll", "chiller_knight", "root_guardian", "absolute_zero", "scrap_heap", "the_fence"],
	"hop": ["popup", "shard_popup", "thumbnail", "third_party_cookie", "toner_imp", "ball_mouse", "dust_bunny", "jumper_crab", "cron_job",
		"floppy_flock", "chain_letter", "pinny", "banner_ad", "drive_spider", "ice_tick", "ice_shard", "crt_mimic"],
	"strike": ["cable_serpent", "heatpipe_eel", "leviathan_loop", "coolant_leech", "tentacle_pump", "broken_link"],
	"splat": ["mildew"],
	"roll": ["spool", "trace_runner", "sentry_av", "the_algorithm", "garbage_collector"],
	"drift": ["fan_wraith", "guestbook_ghost", "tape_angel", "watcher_drone", "modem_banshee", "fax_revenant"],
	"blink": ["afterimage"],
	"stutter": ["rev0", "chop_doc", "spambot"],
	"recite": ["blinken_choir", "punchcard_oracle", "kernel_priest", "pump_monk", "mainframe_core", "bios_clerk", "last_moderator",
		"paralegal", "dongle_dealer", "the_scheduler", "webring", "session_zero"],
}
const HOLD := 0.11  ## The blow stays in the picture for a moment.
const WIND_UP := 1.35  ## Enemies draw back further than the player, so that everybody sees it coming.
const SETTLE := 0.20
const RECOVER := 0.32


## The name of a model's style, or "" for a model nobody has thought about yet.
static func name_of(id: String) -> String:
	for style: String in MODELS:
		if id in MODELS[style]:
			return style
	return ""


static func of(id: String) -> Dictionary:
	return STYLES.get(name_of(id), STYLES.lunge)


# --- Waiting ----------------------------------------------------------------------------------------

## Moves the whole model while nothing happens. `calm` is below 1 with reduced motion, `heat` runs from 0 to 1.
static func idle(style: Dictionary, holder: Node3D, time: float, calm: float, heat: float) -> void:
	var at := Vector3.ZERO
	var tilt := 0.0
	var breath := 0.0
	match str(style.idle):
		"steady": at.x = sin(time * 61.0) * 0.012 * clampf(heat - 0.5, 0.0, 0.5)  # An engine near its limit shakes.
		"heavy": breath = sin(time * 1.1) * 0.008
		"bouncy": breath = absf(sin(time * 2.3)) * 0.028 - 0.014
		"breathing": breath = sin(time * 1.9) * 0.032
		"swaying": tilt = sin(time * 1.2) * 0.035
		"rolling":
			at.x = sin(time * 0.8) * 0.05
			tilt = cos(time * 0.8) * 0.022
		"floating": at.y = 0.03 + sin(time * 1.4) * 0.03
		"twitching":
			if fmod(time, 3.1) < 0.10:
				at.x = 0.05
				tilt = -0.05
	holder.position = at * calm
	holder.rotation.z = tilt * calm
	holder.scale = Vector3(1.0 - breath * calm, 1.0 + breath * calm, 1.0 - breath * calm)


# --- Acting -----------------------------------------------------------------------------------------

## Winds up for `wind` seconds, hits after another `strike` seconds and goes back to its place.
static func attack(rig: ModelRig, tween: Tween, reach: float, wind: float, strike: float) -> void:
	var style := rig.style
	_go(rig, tween, _drawn_back(style.back, rig.facing), 1.0, -0.5, wind, Tween.TRANS_QUAD, Tween.EASE_OUT)
	if style.has("vanish"):
		tween.parallel().tween_method(rig.set_gone, 0.0, float(style.vanish), wind)
	if style.has("boost"):
		tween.parallel().tween_property(rig, "boost", float(style.boost), wind)
	_go(rig, tween, style.blow, reach, 1.0, strike, Tween.TRANS_EXPO, Tween.EASE_IN)
	if style.has("vanish"):
		tween.parallel().tween_method(rig.set_gone, float(style.vanish), 0.0, strike)
	tween.tween_interval(Settings.time(HOLD))
	_go(rig, tween, REST, 1.0, 0.0, Settings.time(RECOVER), Tween.TRANS_CUBIC, Tween.EASE_OUT)
	if style.has("boost"):
		tween.parallel().tween_property(rig, "boost", 1.0, Settings.time(RECOVER))


static func _drawn_back(pose: Dictionary, facing: float) -> Dictionary:
	if facing > 0.0:
		return pose
	return pose.merged({"at": (pose.at as Vector3) * WIND_UP, "tilt": float(pose.get("tilt", 0.0)) * WIND_UP}, true)


## Something done on the spot. It is at its height after `up` seconds.
static func cast(rig: ModelRig, tween: Tween, up: float) -> void:
	_go(rig, tween, rig.style.cast, 1.0, 0.7, up, Tween.TRANS_BACK, Tween.EASE_OUT)
	_go(rig, tween, REST, 1.0, 0.0, Settings.time(SETTLE), Tween.TRANS_BOUNCE, Tween.EASE_OUT)


static func _go(rig: ModelRig, tween: Tween, pose: Dictionary, reach: float, swing: float, seconds: float, trans: Tween.TransitionType, curve: Tween.EaseType) -> void:
	var at: Vector3 = pose.get("at", Vector3.ZERO)
	var steps: Array[PropertyTweener] = [tween.tween_property(rig, "_swing", swing, seconds)]
	for goal: Array in [["position", Vector3(at.x * reach * rig.facing, at.y, at.z)],
			["rotation", Vector3(0, 0, float(pose.get("tilt", 0.0)) * rig.facing)], ["scale", pose.get("size", Vector3.ONE)]]:
		steps.append(tween.parallel().tween_property(rig.mover(), goal[0], goal[1], seconds).set_trans(trans).set_ease(curve))
	var frames := int(rig.style.get("steps", 0))
	if frames > 0:
		for step in steps:
			step.set_custom_interpolator(func(t: float) -> float: return ceilf(t * frames) / frames)
