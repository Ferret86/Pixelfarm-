extends Node2D
## Effekt-Demo: Wiese mit Wolkenschatten, Teich mit Spiegelung, Gras im Wind, Bluetenblaetter,
## Tag-Nacht-Verlauf mit Laterne und Gluehwuermchen, Regen mit Pfuetzen. Pflanzen und Gegenstaende
## sind gemalte Grafiken aus assets/welt/, Wiese und Wasser entstehen im Shader.
## 1 = Sense, 2 = Spaten, 3 = Saatgut, 4 = Giesskanne; Leertaste halten = benutzen; E = ernten. Pfeiltasten/WASD = gehen, F = Frisur, H = Hut, T = Zeit schneller, R = Regen.

const Player := preload("res://scripts/player.gd")
const TAGESLAENGE := 90.0                      # Sekunden fuer einen vollen Tag in der Demo
const TEICH_POS := Vector2(40, 30)
const TEICH_GROESSE := Vector2(240, 130)
const WELT := "res://assets/welt/"
const HINWEIS := "WASD: gehen   1 Sense  2 Spaten  3 Saatgut  4 Giesskanne   Leertaste: benutzen   E: ernten   R: Regen   T: Zeit"
const WERKZEUGE := {KEY_1: "sense", KEY_2: "spaten", KEY_3: "saatgut", KEY_4: "giesskanne"}
const WERKZEUG_NAMEN := {"sense": "Sense", "spaten": "Spaten", "saatgut": "Moehrensaat", "giesskanne": "Giesskanne"}
const REIF := 4                                # Wachstumsstufe, ab der geerntet werden kann
const MAEH_ZELLE := 32.0
const FELD := 32                               # Kantenlaenge eines Bodenfeldes
const BEET_URSPRUNG := Vector2i(-14, -9)       # linkes oberes Feld der Beetkarte
const BEET_GROESSE := Vector2i(31, 20)         # Felder
const MAEH_RADIUS := 22.0                       # rund um das Sensenblatt
const BUESCHEL_PRO_HEU := 8                   # so viele gemaehte Bueschel ergeben ein Heu
const GRAS_RUHE := 0.85                        # wie stark die Grasfarben beruhigt werden (0 = gemalt, 1 = ganz ruhig)
const PFUETZEN := [[Vector2(-125, 78), Vector2(72, 34)], [Vector2(-30, 96), Vector2(46, 22)],
	[Vector2(-210, 20), Vector2(54, 26)], [Vector2(120, -70), Vector2(64, 30)], [Vector2(300, 60), Vector2(58, 28)]]

var player: CharacterBody2D
var tageszeit := 0.30                          # 0 = Mitternacht, 0.5 = Mittag
var zeitraffer := 1.0

var regen_an := false                          # Wetter: per Taste R umschalten
var regen := 0.0                               # aktuelle Staerke 0..1 (blendet weich ein und aus)
var naesse := 0.0                              # 0..1, steigt bei Regen, trocknet danach langsam
var naesse_tempo := 1.0

var _welt: Node2D
var _boden_rect: ColorRect
var _wasser: ColorRect
var _spiegel: Array[Dictionary] = []           # je Spiegelflaeche: {flaeche, knoten, sprites}
var _pfuetzen: Array[ColorRect] = []
var _regen_tropfen: CPUParticles2D
var _regen_spritzer: CPUParticles2D
var _modulate: CanvasModulate
var _licht: PointLight2D
var _gluehen: CPUParticles2D
var _wind_material: ShaderMaterial                # Blumen: Farben unveraendert
var _gras_material: ShaderMaterial                # Gras: beruhigte Farben
var _rasen_material: ShaderMaterial               # gemaehter Rasen: heller, damit Bahnen sichtbar bleiben
var _bewegung := 0.0
var _gras_raster := {}                           # Rasterzelle -> Grasbueschel, fuer schnelles Maehen
var _gras_kurz: Texture2D
var _schnitt: CPUParticles2D
var _schnitt_zeit := 0.0
var maeht := false                             # fuer automatische Tests; im Spiel: Leertaste halten
var heu := 0
var soden := 0
var steine := 0
var wuermer := 0
var moehren := 0
var tag := 1
var _saat := {}                                # Feld -> {stufe, gegossen, pflanzen}
var _saat_texturen: Array[Texture2D] = []
var _feld_wind: ShaderMaterial
var _hat_geregnet := false
var _heu_reste := 0
var _heu_label: Label
var _hinweis_label: Label
var _meldung_zeit := 0.0
var _beet_karte: Image                         # ein Pixel pro Feld: 0 = Wiese, 1 = umgegraben
var _beet_textur: ImageTexture
var _beet_rect: ColorRect
var _pflanzen_raster := {}                     # Feld -> alle Pflanzen darauf (werden beim Umgraben entfernt)
var _zufall := RandomNumberGenerator.new()
var _seerosen_liste: Array[Sprite2D] = []
var _schaum: ColorRect


func _ready() -> void:
	_boden()
	_beet_anlegen()
	_teich()
	_welt = Node2D.new()
	_welt.y_sort_enabled = true
	add_child(_welt)
	_pflanzen()
	_schnitt_anlegen()
	_laterne(Vector2(-20, 20))
	_objekt(WELT + "kirschbaum.png", Vector2(-150, 8), 6.0, 0.35)
	_objekt(WELT + "holunder.png", Vector2(-236, -52), 9.0, 0.4)
	_objekt(WELT + "holunder.png", Vector2(332, -26), 9.0, 0.4)
	_objekt(WELT + "findling.png", Vector2(44, 128), 12.0)
	_objekt(WELT + "feldsteine.png", Vector2(292, 96), 8.0)
	_objekt(WELT + "feldsteine.png", Vector2(-190, 110), 8.0)
	for i in 3:
		_objekt(WELT + "zaun.png", Vector2(-64 + i * 60, -64), 0.0)
	_objekt(WELT + "kiste.png", Vector2(-104, -58), 9.0)
	_seerosen(Vector2(150, 118))
	_seerosen(Vector2(226, 74))
	player = Player.new()
	player.position = Vector2(-60, 10)
	_welt.add_child(player)
	var cam := Camera2D.new()
	cam.position = Vector2(0, -36)
	cam.position_smoothing_enabled = true
	cam.position_smoothing_speed = 6.0
	player.add_child(cam)
	_pfuetzen_anlegen()
	_spiegelbild(_wasser)
	for pf in _pfuetzen:
		_spiegelbild(pf)
	_bluetenblaetter(cam)
	_regen_anlegen(cam)
	_modulate = CanvasModulate.new()
	add_child(_modulate)
	_gluehwuermchen()
	_hinweis()
	player.schnitt.connect(maehen)
	player.stich.connect(umgraben)
	player.saat.connect(saeen)
	player.guss.connect(giessen)
	_saat_vorbereiten()
	_anzeige()


func _process(delta: float) -> void:
	var vorher := tageszeit
	tageszeit = fmod(tageszeit + delta * zeitraffer / TAGESLAENGE, 1.0)
	if tageszeit < vorher:
		neuer_tag()
	if regen > 0.5:
		_hat_geregnet = true
	var nacht := _nacht()
	_wetter(delta)
	_modulate.color = _himmelsfarbe() * Color(1.0 - 0.24 * regen, 1.0 - 0.20 * regen, 1.0 - 0.12 * regen)
	_licht.energy = 1.3 * maxf(nacht, 0.5 * regen)
	_gluehen.emitting = nacht > 0.6 and regen < 0.2
	# Spiegelbilder folgen der Figur und zeigen dasselbe Bild
	var quellen: Array = player.ebenen()
	for sp in _spiegel:
		sp.knoten.position = sp.flaeche.get_global_transform().affine_inverse() * player.global_position
		for i in quellen.size():
			sp.sprites[i].texture = quellen[i].texture
			sp.sprites[i].frame_coords = quellen[i].frame_coords
	for i in _seerosen_liste.size():                               # Seerosen wippen sanft auf dem Wasser
		_seerosen_liste[i].offset.y = roundf(sin(Time.get_ticks_msec() / 700.0 + i * 2.0))
	player.auto_maehen = maeht
	_schnitt_zeit -= delta
	if _meldung_zeit > 0.0:
		_meldung_zeit -= delta
		if _meldung_zeit <= 0.0:
			_hinweis_label.text = HINWEIS
	_beet_rect.material.set_shader_parameter("naesse", naesse)
	_schnitt.emitting = _schnitt_zeit > 0.0
	# Gras reagiert im Shader auf die Figur: Position und Bewegung einmal pro Bild uebergeben
	_bewegung = lerpf(_bewegung, 1.0 if player.velocity.length() > 5.0 else 0.0, 8.0 * delta)
	for m in [_wind_material, _gras_material, _rasen_material]:
		m.set_shader_parameter("spieler", player.global_position)
		m.set_shader_parameter("bewegung", _bewegung)


func _unhandled_key_input(event: InputEvent) -> void:
	if event.echo:
		return
	if event.physical_keycode == KEY_T:
		zeitraffer = 12.0 if event.pressed else 1.0
	if not event.pressed:
		return
	if WERKZEUGE.has(event.physical_keycode):
		player.werkzeug = WERKZEUGE[event.physical_keycode]
		player.apply_look()
		_anzeige()
	elif event.physical_keycode == KEY_E:
		ernten(player.vor_der_figur())
	elif event.physical_keycode == KEY_R:
		regen_an = not regen_an
	elif event.physical_keycode == KEY_F:
		player.frisur = "bob" if player.frisur == "zopf" else "zopf"
		player.apply_look()
	elif event.physical_keycode == KEY_H:
		player.hut = not player.hut
		player.apply_look()


# --- Wetter -------------------------------------------------------------------

func _wetter(delta: float) -> void:
	regen = move_toward(regen, 1.0 if regen_an else 0.0, delta / 2.5)
	if regen > 0.1:
		naesse = minf(1.0, naesse + regen * delta * naesse_tempo / 12.0)
	else:
		naesse = maxf(0.0, naesse - delta * naesse_tempo / 40.0)
	_regen_tropfen.emitting = regen > 0.05
	_regen_tropfen.modulate.a = regen
	_regen_spritzer.emitting = regen > 0.3
	_boden_rect.material.set_shader_parameter("naesse", naesse)
	_boden_rect.material.set_shader_parameter("wolken_staerke", 0.16 + 0.14 * regen)
	_wasser.material.set_shader_parameter("regen", regen)
	for pf in _pfuetzen:
		var fuelle := smoothstep(0.15, 0.9, naesse)
		pf.visible = fuelle > 0.03                                 # trockene Pfuetze samt Spiegelbild ausblenden
		pf.material.set_shader_parameter("fuelle", fuelle)
		pf.material.set_shader_parameter("regen", regen)
	# In Pfuetzen spiegelt sich die Figur erst, wenn genug Wasser steht, und schwaecher als im Teich
	var pf_staerke := 0.8 * smoothstep(0.45, 0.9, smoothstep(0.15, 0.9, naesse))
	for sp in _spiegel:
		if sp.flaeche != _wasser:
			for s: Sprite2D in sp.sprites:
				s.material.set_shader_parameter("staerke", pf_staerke)
				s.material.set_shader_parameter("fuelle", smoothstep(0.15, 0.9, naesse))


func _pfuetzen_anlegen() -> void:
	var daten := PFUETZEN
	for i in daten.size():
		var pf := ColorRect.new()
		pf.position = daten[i][0]
		pf.size = daten[i][1]
		pf.material = _shader("res://shaders/pfuetze.gdshader")
		pf.material.set_shader_parameter("groesse", pf.size)
		pf.material.set_shader_parameter("keim", float(i) * 1.7)
		pf.clip_children = CanvasItem.CLIP_CHILDREN_AND_DRAW
		add_child(pf)
		move_child(pf, _wasser.get_index())                        # unter Pflanzen und Figur
		_pfuetzen.append(pf)


func _regen_anlegen(cam: Camera2D) -> void:
	# Regenfaeden: kurze schraege Striche, die schnell durchs Bild fallen
	var strich := Image.create(3, 9, false, Image.FORMAT_RGBA8)
	for y in 9:
		strich.set_pixel(2 - y / 4, y, Color(0.85, 0.92, 1.0, 0.75))
	_regen_tropfen = CPUParticles2D.new()
	_regen_tropfen.texture = ImageTexture.create_from_image(strich)
	_regen_tropfen.amount = 260
	_regen_tropfen.lifetime = 0.85
	_regen_tropfen.preprocess = 0.85
	_regen_tropfen.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	_regen_tropfen.emission_rect_extents = Vector2(440, 12)
	_regen_tropfen.position = Vector2(70, -215)
	_regen_tropfen.direction = Vector2(-0.24, 1.0)
	_regen_tropfen.spread = 2.0
	_regen_tropfen.gravity = Vector2.ZERO
	_regen_tropfen.initial_velocity_min = 440.0
	_regen_tropfen.initial_velocity_max = 520.0
	_regen_tropfen.z_index = 60
	_regen_tropfen.emitting = false
	cam.add_child(_regen_tropfen)
	# Spritzer: kleine helle Boegen, wo Tropfen auftreffen
	var bogen := Image.create(5, 3, false, Image.FORMAT_RGBA8)
	for p in [Vector2i(0, 1), Vector2i(1, 0), Vector2i(2, 0), Vector2i(3, 0), Vector2i(4, 1), Vector2i(2, 2)]:
		bogen.set_pixelv(p, Color(0.9, 0.96, 1.0, 0.8))
	_regen_spritzer = CPUParticles2D.new()
	_regen_spritzer.texture = ImageTexture.create_from_image(bogen)
	_regen_spritzer.amount = 70
	_regen_spritzer.lifetime = 0.28
	_regen_spritzer.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	_regen_spritzer.emission_rect_extents = Vector2(340, 190)
	_regen_spritzer.gravity = Vector2.ZERO
	_regen_spritzer.initial_velocity_max = 0.0
	var g := Gradient.new()
	g.colors = PackedColorArray([Color(1, 1, 1, 0.9), Color(1, 1, 1, 0)])
	_regen_spritzer.color_ramp = g
	_regen_spritzer.z_index = 55
	_regen_spritzer.emitting = false
	cam.add_child(_regen_spritzer)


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
	_boden_rect = ColorRect.new()
	_boden_rect.size = Vector2(4000, 4000)
	_boden_rect.position = -_boden_rect.size / 2.0
	_boden_rect.material = _shader("res://shaders/boden.gdshader")
	add_child(_boden_rect)


func _teich() -> void:
	var ufer := ColorRect.new()
	ufer.size = TEICH_GROESSE + Vector2(12, 10)
	ufer.position = TEICH_POS - Vector2(6, 4)
	ufer.material = _shader("res://shaders/wasser.gdshader")
	ufer.material.set_shader_parameter("groesse", ufer.size)
	ufer.material.set_shader_parameter("modus", 1)
	add_child(ufer)
	_wasser = ColorRect.new()
	_wasser.size = TEICH_GROESSE
	_wasser.position = TEICH_POS
	_wasser.material = _shader("res://shaders/wasser.gdshader")
	_wasser.material.set_shader_parameter("groesse", TEICH_GROESSE)
	_wasser.clip_children = CanvasItem.CLIP_CHILDREN_AND_DRAW      # Spiegelbilder nur im Wasser sichtbar
	add_child(_wasser)
	var schaum := ColorRect.new()                                  # liegt ueber Wasser und Spiegelbild
	schaum.size = TEICH_GROESSE
	schaum.position = TEICH_POS
	schaum.material = _shader("res://shaders/wasser.gdshader")
	schaum.material.set_shader_parameter("groesse", TEICH_GROESSE)
	schaum.material.set_shader_parameter("modus", 2)
	add_child(schaum)
	_schaum = schaum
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


func _spiegelbild(flaeche: ColorRect) -> void:
	# Gespiegelte Kopie der Figur als Kind der Flaeche: durch clip_children nur dort sichtbar.
	var knoten := Node2D.new()
	knoten.scale = Vector2(1, -1)                                  # an den Fuessen nach unten geklappt
	flaeche.add_child(knoten)
	var sprites: Array[Sprite2D] = []
	for quelle: Sprite2D in player.ebenen():
		var s := Sprite2D.new()
		s.centered = false
		s.hframes = quelle.hframes
		s.vframes = quelle.vframes
		s.position = quelle.position + Vector2(0, 4)
		s.material = _shader("res://shaders/spiegelung.gdshader")
		s.material.set_shader_parameter("fl_pos", flaeche.global_position)
		s.material.set_shader_parameter("fl_groesse", flaeche.size)
		s.material.set_shader_parameter("form", 0 if flaeche == _wasser else 1)
		s.material.set_shader_parameter("keim", flaeche.material.get_shader_parameter("keim") if flaeche != _wasser else 0.0)
		knoten.add_child(s)
		sprites.append(s)
	_spiegel.append({"flaeche": flaeche, "knoten": knoten, "sprites": sprites})


func _pflanzen() -> void:
	# Dichte Wiese aus heimischen Pflanzen. Grasbueschel stehen auf einem leicht verwackelten Raster;
	# ein Rauschen sorgt fuer dichte Stellen und lichtere Flecken. Blumen stehen in Gruppen einer Art,
	# damit das Auge Ruhepunkte findet statt ueberall verstreuter Farbtupfer.
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	_wind_material = _shader("res://shaders/wind.gdshader")
	_gras_material = _shader("res://shaders/wind.gdshader")
	_gras_material.set_shader_parameter("ruhe", GRAS_RUHE)
	_rasen_material = _shader("res://shaders/wind.gdshader")
	_rasen_material.set_shader_parameter("ruhe", GRAS_RUHE)
	_rasen_material.set_shader_parameter("staerke", 0.0)           # kurzer Rasen wiegt sich nicht
	_rasen_material.set_shader_parameter("ton_dunkel", Vector3(0.40, 0.61, 0.30))
	_rasen_material.set_shader_parameter("ton_mitte", Vector3(0.46, 0.68, 0.33))
	_rasen_material.set_shader_parameter("ton_hell", Vector3(0.54, 0.75, 0.38))
	var gras: Texture2D = load(WELT + "gras_wild.png")
	_gras_kurz = load(WELT + "gras_kurz.png")
	var dichte := FastNoiseLite.new()
	dichte.seed = 3
	dichte.frequency = 0.012
	var schritt := 12                                              # dicht: verwilderte Wiese
	for gy in range(-270, 340, schritt):
		for gx in range(-430, 530, schritt):
			var p := Vector2(gx + rng.randf_range(-4, 4), gy + rng.randf_range(-4, 4))
			if dichte.get_noise_2dv(p) < -0.42 or _im_wasser(p):
				continue                                           # kleine Lichtung oder Wasser
			var halm := _pflanze(gras, p, rng, _gras_material)
			var zelle := Vector2i((p / MAEH_ZELLE).floor())
			if not _gras_raster.has(zelle):
				_gras_raster[zelle] = []
			_gras_raster[zelle].append(halm)
	var hoch: Texture2D = load(WELT + "gras_hoch.png")
	for i in 45:                                                   # einzelne hohe Graeser
		var p := Vector2(rng.randf_range(-430, 530), rng.randf_range(-270, 340))
		if not _im_wasser(p):
			_pflanze(hoch, p, rng, _wind_material)
	var arten := [["klee", 1.2], ["gaensebluemchen", 1.2], ["loewenzahn", 0.9], ["mohn", 0.7]]
	var texturen: Array[Texture2D] = []
	var gewichte := PackedFloat32Array()
	for a in arten:
		texturen.append(load(WELT + a[0] + ".png"))
		gewichte.append(a[1])
	for i in 34:                                                   # Blumeninseln: 2 bis 6 Pflanzen einer Art
		var mitte := Vector2(rng.randf_range(-430, 530), rng.randf_range(-270, 340))
		var tex := texturen[rng.rand_weighted(gewichte)]
		for k in rng.randi_range(2, 6):
			var p := mitte + Vector2(rng.randf_range(-26, 26), rng.randf_range(-16, 16))
			if not _im_wasser(p):
				_pflanze(tex, p, rng, _wind_material)


func _pflanze(tex: Texture2D, p: Vector2, rng: RandomNumberGenerator, mat: ShaderMaterial) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = tex
	s.centered = false
	s.offset = Vector2(-tex.get_width() / 2.0, -tex.get_height())
	s.position = p.round()
	s.flip_h = rng.randf() < 0.5
	s.material = mat                                               # zwei gemeinsame Materialien: Gras, Blumen
	_welt.add_child(s)
	var zelle := Vector2i((p / FELD).floor())
	if not _pflanzen_raster.has(zelle):
		_pflanzen_raster[zelle] = []
	_pflanzen_raster[zelle].append(s)
	return s


## Maeht das Gras rund um eine Stelle: hohe Bueschel werden zu kurzem Rasen, Halme fliegen auf.
## Das Schnittgut wird als Heu gezaehlt.
func maehen(pos: Vector2) -> void:
	var gemaeht := 0
	var z := Vector2i((pos / MAEH_ZELLE).floor())
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			for halm: Sprite2D in _gras_raster.get(z + Vector2i(dx, dy), []):
				if halm.texture != _gras_kurz and ((halm.position - pos) * Vector2(1.0, 1.4)).length() < MAEH_RADIUS:
					halm.texture = _gras_kurz
					halm.material = _rasen_material
					halm.offset = Vector2(-_gras_kurz.get_width() / 2.0, -_gras_kurz.get_height())
					gemaeht += 1
	if gemaeht > 0:
		_schnitt.position = pos + Vector2(0, -6)
		_schnitt_zeit = 0.18
		_heu_reste += gemaeht
		heu += _heu_reste / BUESCHEL_PRO_HEU
		_heu_reste %= BUESCHEL_PRO_HEU
		_anzeige()


# --- Beete --------------------------------------------------------------------

func _beet_anlegen() -> void:
	_beet_karte = Image.create(BEET_GROESSE.x, BEET_GROESSE.y, false, Image.FORMAT_R8)
	_beet_textur = ImageTexture.create_from_image(_beet_karte)
	_beet_rect = ColorRect.new()
	_beet_rect.position = Vector2(BEET_URSPRUNG * FELD)
	_beet_rect.size = Vector2(BEET_GROESSE * FELD)
	_beet_rect.material = _shader("res://shaders/beet.gdshader")
	_beet_rect.material.set_shader_parameter("karte", _beet_textur)
	_beet_rect.material.set_shader_parameter("zellen", Vector2(BEET_GROESSE))
	add_child(_beet_rect)


## Wendet den Boden auf dem Feld an dieser Stelle. Vorher muss dort gemaeht sein.
func umgraben(wo: Vector2) -> void:
	var zelle := Vector2i((wo / FELD).floor())
	var k := zelle - BEET_URSPRUNG
	if k.x < 0 or k.y < 0 or k.x >= BEET_GROESSE.x or k.y >= BEET_GROESSE.y:
		return
	if _im_wasser(Vector2(zelle * FELD) + Vector2(FELD, FELD) / 2.0) or _beet_karte.get_pixel(k.x, k.y).r > 0.0:
		return
	for halm: Sprite2D in _gras_raster.get(zelle, []):
		if is_instance_valid(halm) and halm.texture != _gras_kurz:
			_melden("Hier steht das Gras noch zu hoch - erst maehen")
			return
	for pflanze in _pflanzen_raster.get(zelle, []):                 # Grasnarbe samt Blumen abstechen
		if is_instance_valid(pflanze):
			pflanze.queue_free()
	_pflanzen_raster.erase(zelle)
	_gras_raster.erase(zelle)
	_beet_karte.set_pixel(k.x, k.y, Color(1.0 / 255.0, 0, 0))
	_beet_textur.update(_beet_karte)
	soden += 1
	if _zufall.randf() < 0.3:
		steine += 1
	if _zufall.randf() < 0.35:
		wuermer += 1
	_anzeige()


# --- Saeen, Giessen, Wachsen, Ernten -----------------------------------------------

func _saat_vorbereiten() -> void:
	var koerner := Image.create(12, 6, false, Image.FORMAT_RGBA8)      # frisch gesaet: ein paar Koerner
	for p in [Vector2i(2, 3), Vector2i(6, 2), Vector2i(9, 4), Vector2i(4, 5)]:
		koerner.set_pixelv(p, Color8(226, 200, 140))
	_saat_texturen.append(ImageTexture.create_from_image(koerner))
	for i in range(1, REIF + 1):
		_saat_texturen.append(load("res://assets/feld/moehre_%d.png" % i))
	_feld_wind = _shader("res://shaders/wind.gdshader")
	_feld_wind.set_shader_parameter("staerke", 0.4)


func _feld(wo: Vector2) -> Vector2i:
	return Vector2i((wo / FELD).floor())


func _ist_beet(zelle: Vector2i) -> bool:
	var k := zelle - BEET_URSPRUNG
	return k.x >= 0 and k.y >= 0 and k.x < BEET_GROESSE.x and k.y < BEET_GROESSE.y and _beet_karte.get_pixel(k.x, k.y).r > 0.0


func _beet_zustand(zelle: Vector2i, wert: int) -> void:
	var k := zelle - BEET_URSPRUNG
	_beet_karte.set_pixel(k.x, k.y, Color(wert / 255.0, 0, 0))
	_beet_textur.update(_beet_karte)


## Saet Moehren auf ein umgegrabenes Feld: drei Pflanzen in einer Reihe.
func saeen(wo: Vector2) -> void:
	var zelle := _feld(wo)
	if not _ist_beet(zelle):
		_melden("Hier ist kein Beet - erst umgraben")
		return
	if _saat.has(zelle):
		return
	var pflanzen: Array[Sprite2D] = []
	for i in 3:
		var s := Sprite2D.new()
		s.centered = false
		s.position = Vector2(zelle * FELD) + Vector2(6 + i * 10, 20 + (i % 2) * 3)
		s.material = _feld_wind
		_welt.add_child(s)
		pflanzen.append(s)
	_saat[zelle] = {"stufe": 0, "gegossen": false, "pflanzen": pflanzen}
	_saat_zeigen(zelle)


func giessen(wo: Vector2) -> void:
	var zelle := _feld(wo)
	if not _ist_beet(zelle):
		return
	_beet_zustand(zelle, 2)
	if _saat.has(zelle):
		_saat[zelle].gegossen = true


func _saat_zeigen(zelle: Vector2i) -> void:
	var tex: Texture2D = _saat_texturen[_saat[zelle].stufe]
	for s: Sprite2D in _saat[zelle].pflanzen:
		s.texture = tex
		s.offset = Vector2(-tex.get_width() / 2.0, -tex.get_height())


## Ueber Nacht waechst, was gegossen wurde oder Regen abbekommen hat. Danach ist der Boden wieder trocken.
func neuer_tag() -> void:
	tag += 1
	for zelle: Vector2i in _saat:
		var feld: Dictionary = _saat[zelle]
		if (feld.gegossen or _hat_geregnet) and feld.stufe < REIF:
			feld.stufe += 1
			_saat_zeigen(zelle)
		feld.gegossen = false
	for y in BEET_GROESSE.y:
		for x in BEET_GROESSE.x:
			if _beet_karte.get_pixel(x, y).r > 1.5 / 255.0:
				_beet_karte.set_pixel(x, y, Color(1.0 / 255.0, 0, 0))
	_beet_textur.update(_beet_karte)
	_hat_geregnet = false
	_anzeige()


func ernten(wo: Vector2) -> void:
	var zelle := _feld(wo)
	if not _saat.has(zelle):
		return
	if _saat[zelle].stufe < REIF:
		_melden("Die Moehren sind noch nicht reif")
		return
	for s: Sprite2D in _saat[zelle].pflanzen:
		s.queue_free()
	_saat.erase(zelle)
	moehren += 3
	_schnitt.position = Vector2(zelle * FELD) + Vector2(FELD, FELD) / 2.0
	_schnitt_zeit = 0.15
	_anzeige()


func _melden(text: String) -> void:
	_hinweis_label.text = text
	_meldung_zeit = 2.0


func _anzeige() -> void:
	_heu_label.text = "Tag %d   Werkzeug: %s\nHeu %d   Soden %d   Steine %d   Wuermer %d   Moehren %d" % [
		tag, WERKZEUG_NAMEN[player.werkzeug], heu, soden, steine, wuermer, moehren]


func _schnitt_anlegen() -> void:
	_schnitt = CPUParticles2D.new()
	_schnitt.amount = 28
	_schnitt.lifetime = 0.55
	_schnitt.explosiveness = 0.2
	_schnitt.direction = Vector2(0, -1)
	_schnitt.spread = 70.0
	_schnitt.gravity = Vector2(0, 240)
	_schnitt.initial_velocity_min = 40.0
	_schnitt.initial_velocity_max = 95.0
	_schnitt.scale_amount_min = 1.0
	_schnitt.scale_amount_max = 2.0
	_schnitt.color = Color8(120, 186, 84)
	_schnitt.z_index = 40
	_schnitt.emitting = false
	add_child(_schnitt)


func _im_wasser(p: Vector2) -> bool:
	var e := (p - Vector2(0, 8) - (TEICH_POS + TEICH_GROESSE / 2.0)) / (TEICH_GROESSE / 2.0 + Vector2(22, 20))
	if e.length() < 1.0:
		return true
	for pf in PFUETZEN:
		var m: Vector2 = pf[0] + pf[1] / 2.0
		if ((p - Vector2(0, 6) - m) / (pf[1] / 2.0 + Vector2(6, 6))).length() < 1.0:
			return true
	return false


func _seerosen(pos: Vector2) -> void:
	var s := Sprite2D.new()
	s.texture = load(WELT + "seerosen.png")
	s.position = pos
	add_child(s)
	move_child(s, _schaum.get_index() + 1)                         # auf dem Wasser, unter Figur und Pflanzen
	_seerosen_liste.append(s)


## Stellt eine gemalte Grafik in die Welt: Ursprung unten in der Mitte, damit Figur und Objekt
## sich richtig ueberdecken; radius > 0 legt ein rundes Hindernis an den Fuss (z. B. Baumstamm).
func _objekt(pfad: String, pos: Vector2, radius := 0.0, wind := 0.0) -> Sprite2D:
	var tex: Texture2D = load(pfad)
	var s := Sprite2D.new()
	s.texture = tex
	s.centered = false
	var inhalt := tex.get_image().get_used_rect()               # leeren Rand der Grafik ignorieren
	s.offset = Vector2(-(inhalt.position.x + inhalt.size.x / 2.0), -float(inhalt.end.y))
	s.position = pos
	if wind > 0.0:
		s.material = _shader("res://shaders/wind.gdshader")
		s.material.set_shader_parameter("staerke", wind)
	_welt.add_child(s)
	if radius > 0.0:
		var body := StaticBody2D.new()
		var shape := CollisionShape2D.new()
		var kreis := CircleShape2D.new()
		kreis.radius = radius
		shape.shape = kreis
		shape.position = Vector2(0, -3)
		body.add_child(shape)
		s.add_child(body)
	return s


func _laterne(pos: Vector2) -> void:
	_objekt(WELT + "laterne.png", pos, 3.0)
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
	_licht.position = pos + Vector2(7, -40)                          # an der Lampe, nicht am Pfosten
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
	l.text = HINWEIS
	ui.add_child(l)
	_hinweis_label = l
	_heu_label = Label.new()
	_heu_label.position = Vector2(6, 16)
	_heu_label.add_theme_font_size_override("font_size", 16)
	_heu_label.scale = Vector2(0.5, 0.5)
	ui.add_child(_heu_label)
