extends SceneTree
func _initialize() -> void:
	var main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	var out = OS.get_environment("SHOT_DIR")
	main.tageszeit = 0.45
	main.player.position = Vector2(-330, 190)
	var n = 0
	for f in 44:
		main.player.auto_dir = Vector2(1, 0) if f < 30 else (Vector2.ZERO if f < 36 else Vector2(1, -1).normalized())
		for i in 5: await physics_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/g_%03d.png" % [out, n]); n += 1
	quit()
