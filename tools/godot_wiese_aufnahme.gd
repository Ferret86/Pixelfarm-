extends SceneTree
# Aufnahme: Figur steht still in der Wiese - zeigt, wie ruhig oder unruhig das Bild im Stand wirkt.
func _initialize() -> void:
	var main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	var out = OS.get_environment("SHOT_DIR")
	main.tageszeit = 0.45
	main.player.auto_dir = Vector2.ZERO
	for n in 40:
		for i in 6: await physics_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/w_%03d.png" % [out, n])
	quit()
