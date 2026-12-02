extends SceneTree
# Aufnahme: mit der Sense maehen - nach rechts, nach unten, im Stand, nach links oben.
func _initialize() -> void:
	var main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	var out = OS.get_environment("SHOT_DIR")
	main.tageszeit = 0.45
	main.player.position = Vector2(-330, 200)
	var n = 0
	for f in 96:
		if f < 8: main.player.auto_dir = Vector2(1, 0)
		elif f < 36:
			main.maeht = true; main.player.auto_dir = Vector2(1, 0)
		elif f < 56: main.player.auto_dir = Vector2(0, 1)
		elif f < 70: main.player.auto_dir = Vector2.ZERO
		else: main.player.auto_dir = Vector2(-1, -1).normalized()
		for i in 4: await physics_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/g_%03d.png" % [out, n]); n += 1
	quit()
