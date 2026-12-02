extends Node2D
## Effekt-Demo: Wiese mit Wolkenschatten, Teich mit Spiegelung, Gras im Wind, Bluetenblaetter,
## Tag-Nacht-Verlauf mit Laterne und Gluehwuermchen. Alle Platzhalter-Grafiken entstehen im Code.
## Pfeiltasten/WASD = gehen, F = Frisur, H = Hut, T = Zeit schneller.

const Player := preload("res://scripts/player.gd")
const TAGESLAENGE := 90.0                      # Sekunden fuer einen vollen Tag in der Demo
const TEICH_POS := Vector2(40, 30)
const TEICH_GROESSE := Vector2(240, 130)

var player: CharacterBody2D
var tageszeit := 0.30                          # 0 = Mitternacht, 0.5 = Mittag
var zeitraffer := 1.0

var _welt: Node2D
var _wasser: ColorRect
var _spiegel: Node2D
var _spiegel_sprites: Array[Sprite2D] = []
var _modulate: CanvasModulate
var _licht: PointLight2D
var _gluehen: CPUParticles2D
var _halme: Array[Sprite2D] = []


func _ready() -> void:
	_boden()
	_teich()
	_welt = Node2D.new()
	_welt.y_sort_enabled = true
	add_child(_welt)
	_pflanzen()
	_laterne(Vector2(-20, 20))
	player = Player.new()
	player.position = Vector2(-60, 10)
	_welt.add_child(player)
	var cam := Camera2D.new()
	cam.position = Vector2(0, -36)
	cam.position_smoothing_enabled = true
	cam.position_smoothing_speed = 6.0
	player.add_child(cam)
	_spiegelbild()
	_bluetenblaetter(cam)
	_modulate = CanvasModulate.new()
	add_child(_modulate)
	_gluehwuermchen()
	_hinweis()


func _process(delta: float) -> void:
	tageszeit = fmod(tageszeit + delta * zeitraffer / TAGESLAENGE, 1.0)
	var nacht := _nacht()
	_modulate.color = _himmelsfarbe()
	_licht.energy = 1.3 * nacht
	_gluehen.emitting = nacht > 0.6
	# Spiegelbild folgt der Figur und zeigt dasselbe Bild
	_spiegel.position = _wasser.get_global_transform().affine_inverse() * player.global_position
	var quellen: Array = player.ebenen()
	for i in quellen.size():
		_spiegel_sprites[i].texture = quellen[i].texture
		_spiegel_sprites[i].frame_coords = quellen[i].frame_coords
	# Halme biegen sich weg, wenn die Figur hindurchlaeuft
	for h in _halme:
		var d: Vector2 = h.global_position - player.global_position
		var ziel := 0.0
		if d.length() < 14.0:
			ziel = clampf(signf(d.x) * (14.0 - d.length()) / 14.0, -1.0, 1.0) * 0.6
		h.skew = lerpf(h.skew, ziel, 10.0 * delta)


func _unhandled_key_input(event: InputEvent) -> void:
	if event.echo:
		return
	if event.physical_keycode == KEY_T:
		zeitraffer = 12.0 if event.pressed else 1.0
	if not event.pressed:
		return
	if event.physical_keycode == KEY_F:
		player.frisur = "bob" if player.frisur == "zopf" else "zopf"
		player.apply_look()
	elif event.physical_keycode == KEY_H:
		player.hut = not player.hut
		player.apply_look()


# --- Tageszeit ----------------------------------------------------------------

func _nacht() -> float:
	# 1 = tiefe Nacht, 0 = heller Tag, weiche Uebergaenge in Daemmerung und Morgengrauen
	return 1.0 - smoothstep(0.22, 0.32, tageszeit) + smoothstep(0.72, 0.84, tageszeit)


func _himmelsfarbe() -> Color:
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.22, 0.30, 0.40, 0.66, 0.76, 0.86, 1.0])
	g.colors = PackedColorArray([
		Color(0.46, 0.52, 0.84), Color(0.50, 0.55, 0.86), Color(1.0, 0.80, 0.74), Color(1, 1, 1),
		Color(1, 1, 1), Color(1.0, 0.76, 0.58), Color(0.52, 0.54, 0.86), Color(0.46, 0.52, 0.84)])
	return g.sample(tageszeit)


# --- Aufbau der Szene ---------------------------------------------------------

func _shader(pfad: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load(pfad)
	return m


func _boden() -> void:
	var r := ColorRect.new()
	r.size = Vector2(4000, 4000)
	r.position = -r.size / 2.0
	r.material = _shader("res://shaders/boden.gdshader")
	add_child(r)


func _teich() -> void:
	var ufer := ColorRect.new()
	ufer.size = TEICH_GROESSE + Vector2(12, 10)
	ufer.position = TEICH_POS - Vector2(6, 4)
	ufer.material = _shader("res://shaders/wasser.gdshader")
	ufer.material.set_shader_parameter("groesse", ufer.size)
	ufer.material.set_shader_parameter("nur_ufer", true)
	add_child(ufer)
	_wasser = ColorRect.new()
	_wasser.size = TEICH_GROESSE
	_wasser.position = TEICH_POS
	_wasser.material = _shader("res://shaders/wasser.gdshader")
	_wasser.material.set_shader_parameter("groesse", TEICH_GROESSE)
	_wasser.clip_children = CanvasItem.CLIP_CHILDREN_AND_DRAW      # Spiegelbilder nur im Wasser sichtbar
	add_child(_wasser)
	# Die Figur soll nicht ins Wasser laufen
	var body := StaticBody2D.new()
	var poly := CollisionPolygon2D.new()
	var pts := PackedVector2Array()
	for i in 20:
		var a := TAU * i / 20.0
		pts.append(TEICH_POS + TEICH_GROESSE / 2.0 + Vector2(cos(a), sin(a)) * (TEICH_GROESSE / 2.0 - Vector2(6, 5)))
	poly.polygon = pts
	body.add_child(poly)
	add_child(body)


func _spiegelbild() -> void:
	_spiegel = Node2D.new()
	_spiegel.scale = Vector2(1, -1)                                # an den Fuessen nach unten geklappt
	_wasser.add_child(_spiegel)
	for quelle: Sprite2D in player.ebenen():
		var s := Sprite2D.new()
		s.centered = false
		s.hframes = quelle.hframes
		s.vframes = quelle.vframes
		s.position = quelle.position + Vector2(0, 4)
		s.material = _shader("res://shaders/spiegelung.gdshader")
		_spiegel.add_child(s)
		_spiegel_sprites.append(s)


func _pflanzen() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var wind := _shader("res://shaders/wind.gdshader")
	var gras := [_gras_textur(rng, 0), _gras_textur(rng, 1), _gras_textur(rng, 2)]
	var blumen := [_blume_textur(Color8(246, 214, 86)), _blume_textur(Color8(236, 120, 150)), _blume_textur(Color8(240, 240, 250))]
	var mitte := TEICH_POS + TEICH_GROESSE / 2.0
	for i in 420:
		var p := Vector2(rng.randf_range(-420, 520), rng.randf_range(-260, 330))
		var e := (p - mitte) / (TEICH_GROESSE / 2.0 + Vector2(10, 10))
		if e.length() < 1.0:
			continue                                               # nichts im Teich
		var s := Sprite2D.new()
		s.texture = blumen[rng.randi() % 3] if rng.randf() < 0.16 else gras[rng.randi() % 3]
		s.centered = false
		s.offset = Vector2(-s.texture.get_width() / 2.0, -s.texture.get_height())
		s.position = p.round()
		s.material = wind
		_welt.add_child(s)
		_halme.append(s)


func _gras_textur(rng: RandomNumberGenerator, art: int) -> ImageTexture:
	var img := Image.create(12, 11, false, Image.FORMAT_RGBA8)
	var farben := [Color8(58, 112, 52), Color8(78, 140, 62), Color8(110, 172, 78)]
	for x in range(1, 11):
		if rng.randf() < 0.3:
			continue
		var h := rng.randi_range(3, 7 + art * 2)
		for y in h:
			var f: Color = farben[2] if y >= h - 2 else (farben[1] if y >= 2 else farben[0])
			img.set_pixel(clampi(x + (1 if y > h - 3 and x % 3 == 0 else 0), 0, 11), 10 - y, f)
	return ImageTexture.create_from_image(img)


func _blume_textur(farbe: Color) -> ImageTexture:
	var img := Image.create(7, 12, false, Image.FORMAT_RGBA8)
	for y in range(4, 12):
		img.set_pixel(3, y, Color8(70, 130, 58))
	img.set_pixel(4, 8, Color8(96, 160, 70))
	img.set_pixel(2, 9, Color8(96, 160, 70))
	for p in [Vector2i(3, 0), Vector2i(2, 1), Vector2i(4, 1), Vector2i(1, 2), Vector2i(5, 2), Vector2i(2, 3), Vector2i(4, 3), Vector2i(3, 4), Vector2i(3, 1), Vector2i(2, 2), Vector2i(4, 2), Vector2i(3, 3)]:
		img.set_pixelv(p, farbe)
	img.set_pixel(3, 2, Color8(250, 180, 60))
	return ImageTexture.create_from_image(img)


func _laterne(pos: Vector2) -> void:
	var img := Image.create(9, 30, false, Image.FORMAT_RGBA8)
	for y in range(9, 30):
		img.set_pixel(4, y, Color8(74, 52, 38))
		img.set_pixel(3, y, Color8(52, 36, 28))
	for y in range(1, 9):
		for x in range(1, 8):
			var rand := x == 1 or x == 7 or y == 1 or y == 8
			img.set_pixel(x, y, Color8(40, 30, 26) if rand else Color8(255, 226, 140))
	for x in range(0, 9):
		img.set_pixel(x, 0, Color8(40, 30, 26))
	var s := Sprite2D.new()
	s.texture = ImageTexture.create_from_image(img)
	s.centered = false
	s.offset = Vector2(-4, -30)
	s.position = pos
	_welt.add_child(s)
	var g := GradientTexture2D.new()
	g.width = 220
	g.height = 220
	g.fill = GradientTexture2D.FILL_RADIAL
	g.fill_from = Vector2(0.5, 0.5)
	g.fill_to = Vector2(1.0, 0.5)
	var verlauf := Gradient.new()
	verlauf.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 0)])
	g.gradient = verlauf
	_licht = PointLight2D.new()
	_licht.texture = g
	_licht.color = Color(1.0, 0.82, 0.52)
	_licht.position = pos + Vector2(0, -22)
	_licht.energy = 0.0
	add_child(_licht)


func _bluetenblaetter(cam: Camera2D) -> void:
	var p := CPUParticles2D.new()
	p.amount = 26
	p.lifetime = 9.0
	p.preprocess = 9.0
	p.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	p.emission_rect_extents = Vector2(420, 20)
	p.position = Vector2(-120, -230)
	p.direction = Vector2(1, 1)
	p.spread = 18.0
	p.gravity = Vector2(6, 4)
	p.initial_velocity_min = 22.0
	p.initial_velocity_max = 40.0
	p.scale_amount_min = 1.0
	p.scale_amount_max = 2.0
	p.color = Color8(250, 190, 210)
	p.z_index = 50
	cam.add_child(p)


func _gluehwuermchen() -> void:
	# eigene Ebene, damit die Nachtfaerbung sie nicht abdunkelt
	var ebene := CanvasLayer.new()
	ebene.follow_viewport_enabled = true
	add_child(ebene)
	_gluehen = CPUParticles2D.new()
	_gluehen.amount = 22
	_gluehen.lifetime = 5.0
	_gluehen.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	_gluehen.emission_rect_extents = Vector2(170, 90)
	_gluehen.position = TEICH_POS + TEICH_GROESSE / 2.0 + Vector2(0, -30)
	_gluehen.gravity = Vector2.ZERO
	_gluehen.spread = 180.0
	_gluehen.initial_velocity_min = 3.0
	_gluehen.initial_velocity_max = 9.0
	_gluehen.scale_amount_min = 1.0
	_gluehen.scale_amount_max = 2.0
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.25, 0.75, 1.0])
	g.colors = PackedColorArray([Color(1, 1, 0.5, 0), Color(1, 1, 0.55, 1), Color(0.9, 1, 0.5, 1), Color(1, 1, 0.5, 0)])
	_gluehen.color_ramp = g
	_gluehen.emitting = false
	ebene.add_child(_gluehen)


func _hinweis() -> void:
	var ui := CanvasLayer.new()
	ui.layer = 10
	add_child(ui)
	var l := Label.new()
	l.position = Vector2(6, 4)
	l.add_theme_font_size_override("font_size", 16)
	l.scale = Vector2(0.5, 0.5)
	l.text = "Pfeiltasten/WASD: gehen   F: Frisur   H: Hut   T: Zeit schneller"
	ui.add_child(l)
