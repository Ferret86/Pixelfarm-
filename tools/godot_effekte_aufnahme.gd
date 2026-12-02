extends SceneTree
# Aufnahme der Effekt-Demo: 1) Teich bei Tag, 2) Regen setzt ein, Pfuetzen entstehen.
func _initialize() -> void:
	var main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	var out = OS.get_environment("SHOT_DIR")
	main.tageszeit = 0.45
	main.player.position = Vector2(80, 36)
	main.player.auto_dir = Vector2(1, 0)
	var n = 0
	for f in 26:
		for i in 6: await physics_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/d_%03d.png" % [out, n]); n += 1
	main.player.position = Vector2(-250, 74)
	main.regen_an = true
	main.naesse_tempo = 5.0
	for f in 62:
		main.player.auto_dir = Vector2(1, 0) if f < 50 else Vector2(0, 1)
		for i in 6: await physics_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/d_%03d.png" % [out, n]); n += 1
	quit()
