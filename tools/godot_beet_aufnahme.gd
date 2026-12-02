extends SceneTree
# Aufnahme: am Rand einer gemaehten Flaeche weitermaehen, dann mit dem Spaten Feld fuer Feld umgraben.
func _bild(out, n):
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s/b_%03d.png" % [out, n])

func _initialize() -> void:
	var main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	var out = OS.get_environment("SHOT_DIR")
	main.tageszeit = 0.45
	var p = main.player
	# Vorarbeit ausserhalb der Aufnahme: eine Flaeche ist bereits gemaeht
	for y in range(150, 300, 10):
		for x in range(-310, -110, 10):
			main.maehen(Vector2(x, y))
	main.heu = 0; main._anzeige()
	var n = 0
	# 1) ein Stueck weitermaehen
	p.position = Vector2(-130, 200)
	main.maeht = true
	for f in 26:
		p.auto_dir = Vector2(1, 0)
		for i in 4: await physics_frame
		await _bild(out, n); n += 1
	main.maeht = false
	p.auto_dir = Vector2.ZERO
	# 2) Spaten nehmen und zwei Reihen umgraben (Blick nach unten)
	p.werkzeug = "spaten"; p.apply_look(); main._anzeige()
	for reihe in 2:
		for feld in 4:
			p.position = Vector2(-272 + feld * 32, 186 + reihe * 32)
			p.auto_dir = Vector2(0, 1)
			for i in 3: await physics_frame
			p.auto_dir = Vector2.ZERO
			main.maeht = true
			for f in 11:
				for i in 4: await physics_frame
				await _bild(out, n); n += 1
			main.maeht = false
			for i in 2: await physics_frame
	p.position = Vector2(-150, 200)
	for f in 8:
		for i in 4: await physics_frame
		await _bild(out, n); n += 1
	quit()
