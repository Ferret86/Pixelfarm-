extends SceneTree
# Aufnahme: mit der Sense durch die verwilderte Wiese maehen - nach rechts, dann nach unten, dann im Stand.
func _initialize() -> void:
	var main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	var out = OS.get_environment("SHOT_DIR")
	main.tageszeit = 0.45
	main.player.position = Vector2(-330, 200)
	var n = 0
	for f in 78:
		if f < 10: main.player.auto_dir = Vector2(1, 0)
		elif f < 44:
			main.maeht = true; main.player.auto_dir = Vector2(1, 0)
		elif f < 62: main.player.auto_dir = Vector2(0, 1)
		else: main.player.auto_dir = Vector2.ZERO
		for i in 4: await physics_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/g_%03d.png" % [out, n]); n += 1
	quit()
