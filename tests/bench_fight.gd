extends RefCounted
## Times every frame of a real fight that the bot plays: cards, blows, effects, enemy turns.
## tools/shot.sh fight .tools/shots/bench foes=popup,sentry_av,popup "do=run res://tests/bench_fight.gd"
## Set the picture quality with set='quality:"low"' and the window size with RES=1920x1080. Prints milliseconds.

const SECONDS := 10.0
const WARM_UP := 1.5
const FRAME_60 := 1000.0 / 60.0


static func go(steps: Node) -> void:
	var battle := Game.main.current as BattleScreen
	var viewport := battle.get_viewport().get_viewport_rid()
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	RenderingServer.viewport_set_measure_render_time(viewport, true)
	Game.run.max_hp = 9000
	battle.combat.player.max_hp = 9000
	battle.combat.player.hp = 9000
	for foe in battle.combat.enemies:
		foe.max_hp = 9000
		foe.hp = 9000
	await steps._wait(WARM_UP)
	var whole: Array[float] = []
	var graphics: Array[float] = []
	var drawing: Array[float] = []
	var started := Time.get_ticks_usec()
	var last := started
	while Time.get_ticks_usec() - started < SECONDS * 1e6:
		_act(battle)
		await steps.get_tree().process_frame
		var now := Time.get_ticks_usec()
		whole.append((now - last) / 1000.0)
		last = now
		graphics.append(RenderingServer.viewport_get_measured_render_time_gpu(viewport))
		drawing.append(RenderingServer.viewport_get_measured_render_time_cpu(viewport) + RenderingServer.get_frame_setup_time_cpu())
	var size := battle.get_window().size
	print("%dx%d %s, 3D at %d%% | frames %d, average %.0f per second" % [size.x, size.y, Settings.val("quality"),
		roundi(battle.get_window().scaling_3d_scale * 100.0), whole.size(), whole.size() / SECONDS])
	print("  whole frame ", _sum_up(whole), " | graphics chip ", _sum_up(graphics), " | processor, drawing ", _sum_up(drawing))
	print("  frames longer than 1/60 s: %d" % whole.filter(func(ms: float) -> bool: return ms > FRAME_60).size())
	print("  turns played: %d, draw calls %d, video memory %d MB" % [battle.combat.turn,
		int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)), int(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1e6)])


static func _act(battle: BattleScreen) -> void:
	if not battle.can_act() or battle._events.is_playing:
		return
	var bot := Bot.new(battle.combat)
	battle.combat.record = true
	var pick := bot.best_play()
	if pick.is_empty():
		battle.end_turn()
	else:
		battle._play(pick.card, pick.target)


static func _sum_up(all: Array[float]) -> String:
	var sorted := all.duplicate()
	sorted.sort()
	return "median %.1f, 99%% %.1f, longest %.1f" % [sorted[sorted.size() / 2], sorted[int(sorted.size() * 0.99)], sorted[-1]]
