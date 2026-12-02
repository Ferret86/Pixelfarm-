extends SceneTree
# Aufnahme: durch die verwilderte Wiese laufen, dann einen Streifen maehen und darauf zurueckgehen.
func _initialize() -> void:
	var main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	var out = OS.get_environment("SHOT_DIR")
	main.tageszeit = 0.45
	main.player.position = Vector2(-330, 200)
	var n = 0
	for f in 60:
		if f < 18: main.player.auto_dir = Vector2(1, 0)
		elif f < 40:
			main.maeht = true; main.player.auto_dir = Vector2(1, 0)
		else:
			main.maeht = false; main.player.auto_dir = Vector2(-1, 0)
		for i in 5: await physics_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/g_%03d.png" % [out, n]); n += 1
	quit()
