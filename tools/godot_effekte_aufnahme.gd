extends SceneTree
func _initialize() -> void:
	var main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	var out = OS.get_environment("SHOT_DIR")
	# 1) am oberen Ufer entlang nach rechts (Spiegelung), 2) Abend/Nacht mit Laterne
	main.player.position = Vector2(70, 34)
	main.player.auto_dir = Vector2(1, 0)
	var n = 0
	for f in 40:
		for i in 6: await physics_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/d_%03d.png" % [out, n]); n += 1
	main.player.auto_dir = Vector2(-1, 0)
	main.tageszeit = 0.70
	main.zeitraffer = 14.0
	for f in 44:
		for i in 6: await physics_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/d_%03d.png" % [out, n]); n += 1
	quit()
