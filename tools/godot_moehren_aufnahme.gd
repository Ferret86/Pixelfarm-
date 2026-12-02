extends SceneTree
# Aufnahme: auf einem vorbereiteten Beet saeen, giessen, ueber Tage wachsen lassen und ernten.
var main; var out; var n := 0

func _bild():
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s/m_%03d.png" % [out, n]); n += 1

func _arbeiten(werkzeug: String, felder: int, bilder: int):
	var p = main.player
	p.werkzeug = werkzeug; p.apply_look(); main._anzeige()
	for feld in felder:
		p.position = Vector2(-272 + feld * 32, 186)
		p.auto_dir = Vector2(0, 1)
		for i in 3: await physics_frame
		p.auto_dir = Vector2.ZERO
		main.maeht = true
		for f in bilder:
			for i in 4: await physics_frame
			await _bild()
		main.maeht = false
		for i in 2: await physics_frame

func _initialize() -> void:
	main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	out = OS.get_environment("SHOT_DIR")
	main.tageszeit = 0.40
	# Vorarbeit ausserhalb der Aufnahme: Flaeche maehen und ein Beet aus vier Feldern umgraben
	for y in range(150, 300, 10):
		for x in range(-310, -110, 10):
			main.maehen(Vector2(x, y))
	for feld in 4:
		main.umgraben(Vector2(-272 + feld * 32, 200))
	main.heu = 0; main.soden = 0; main.steine = 0; main.wuermer = 0; main._anzeige()
	await _arbeiten("saatgut", 4, 8)
	await _arbeiten("giesskanne", 4, 8)
	# vier Tage vergehen; zwischendurch wird jeden Tag gegossen (hier abgekuerzt)
	main.player.position = Vector2(-150, 196)
	for t in 4:
		for feld in 4: main.giessen(Vector2(-272 + feld * 32, 200))
		for f in 4:
			for i in 4: await physics_frame
			await _bild()
		main.neuer_tag()
		for f in 6:
			for i in 4: await physics_frame
			await _bild()
	# ernten
	for feld in 4:
		main.player.position = Vector2(-272 + feld * 32, 186)
		main.player.auto_dir = Vector2(0, 1)
		for i in 3: await physics_frame
		main.player.auto_dir = Vector2.ZERO
		for f in 2:
			for i in 4: await physics_frame
			await _bild()
		main.ernten(main.player.vor_der_figur())
		for f in 4:
			for i in 4: await physics_frame
			await _bild()
	quit()
