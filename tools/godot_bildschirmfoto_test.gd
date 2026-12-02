extends SceneTree
# Testlauf: laeuft nacheinander in alle 8 Richtungen und speichert je ein Bildschirmfoto.
func _initialize() -> void:
	var main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	var dirs = [Vector2(0,1),Vector2(1,1),Vector2(1,0),Vector2(1,-1),Vector2(0,-1),Vector2(-1,-1),Vector2(-1,0),Vector2(-1,1)]
	for n in dirs.size():
		main.player.auto_dir = dirs[n].normalized()
		for i in 14: await physics_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/g_%d.png" % [OS.get_environment("SHOT_DIR"), n])
	main.player.auto_dir = Vector2.ZERO
	for i in 4: await physics_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s/g_idle.png" % OS.get_environment("SHOT_DIR"))
	quit()
