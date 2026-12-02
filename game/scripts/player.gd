extends CharacterBody2D
## Spielfigur als Gliederpuppe aus Ebenen, von unten nach oben: Werkzeug hinten, Haende hinten,
## Koerper (Outfit), Werkzeug vorn, Haende vorn, Kopf (Frisur, optional mit Hut).
## Alle Ebenen nutzen Spritesheets mit gleichem Raster, erzeugt von tools/puppe_test.py:
## Zeilen = 8 Richtungen, Spalte 0 = Ruhepose, danach je 8 Spalten: Gehen, Maehen im Gehen,
## Maehen im Stand. Was hinter und was vor dem Koerper liegt, steckt bereits in den Ebenen.

signal schnitt(wo: Vector2)       ## das Sensenblatt schneidet gerade an dieser Stelle
signal stich(wo: Vector2)         ## der Spaten wendet an dieser Stelle den Boden
signal saat(wo: Vector2)          ## Saatgut faellt auf diese Stelle
signal guss(wo: Vector2)          ## die Giesskanne waessert diese Stelle

const SHEETS := "res://assets/character/puppe/sheets/"
const CELL := Vector2i(176, 144)
const FEET_Y := 104            # Zeile der Fusssohle innerhalb einer Zelle
const WALK_FRAMES := 8
const SPEED := 70.0            # Pixel pro Sekunde
const MAEH_SPEED := 16.0       # beim Maehen rueckt die Figur nur langsam vor
const ANIM_FPS := 10.0
const MAEH_FPS := 8.0          # ein Schwung dauert eine Sekunde
const SPALTE_GEHEN := 1
const SPALTE_MAEHEN_GEHEN := 9
const SPALTE_MAEHEN_STAND := 17
const SPALTE_GRABEN := 25
const SPALTEN := 49
# Werkzeuge, die im Stand benutzt werden: erste Spalte der Animation und das Bild, in dem sie wirken
const STAND_WERKZEUGE := {"spaten": [25, 3], "saatgut": [33, 4], "giesskanne": [41, 3]}

# Eingabewinkel (rechts = 0, im Uhrzeigersinn in 45-Grad-Schritten) -> Zeile im Spritesheet
const ROW_FOR_OCTANT := [2, 1, 0, 7, 6, 5, 4, 3]

var outfit := "karohemd"
var frisur := "zopf"
var hut := true
var werkzeug := "sense"       # "sense", "spaten", "saatgut" oder "giesskanne"

var _body: Sprite2D
var _head: Sprite2D
var _row := 0
var _anim_time := 0.0
var _moving := false
var auto_dir := Vector2.ZERO
var auto_maehen := false       # nur fuer automatische Tests; im Spiel: Leertaste halten
var maeht := false             # Werkzeug wird gerade benutzt
var _tool_hinten: Sprite2D
var _hands_hinten: Sprite2D
var _tool_vorn: Sprite2D
var _hands_vorn: Sprite2D
var _bild_alt := -1
var _sense: Dictionary         # aus data/sense.json: Lage des Blatts je Richtung und Bild
var _spaten: Dictionary        # aus data/spaten.json: wo der Spaten je Richtung sticht


func _ready() -> void:
	_tool_hinten = _make_layer()
	_hands_hinten = _make_layer()
	_body = _make_layer()
	_tool_vorn = _make_layer()
	_hands_vorn = _make_layer()
	_head = _make_layer()
	# vor dem Koerper liegt die Sense ueber dem hohen Gras, damit man das Blatt sieht
	_tool_vorn.z_index = 1
	_hands_vorn.z_index = 1
	_sense = JSON.parse_string(FileAccess.get_file_as_string("res://data/sense.json"))
	_spaten = JSON.parse_string(FileAccess.get_file_as_string("res://data/spaten.json"))
	apply_look()
	var shape := CollisionShape2D.new()
	var kreis := CircleShape2D.new()
	kreis.radius = 5.0
	shape.shape = kreis
	shape.position = Vector2(0, -3)
	add_child(shape)


## Weicher Schatten unter den Fuessen (wird vor den Ebenen gezeichnet).
func _draw() -> void:
	draw_set_transform(Vector2(0, -1), 0.0, Vector2(1.0, 0.35))
	draw_circle(Vector2.ZERO, 13.0, Color(0, 0, 0, 0.22))


## Die sichtbaren Ebenen der Figur, z. B. fuer Spiegelbilder.
func ebenen() -> Array:
	return [_body, _head]


func _make_layer() -> Sprite2D:
	var s := Sprite2D.new()
	s.centered = false
	s.hframes = SPALTEN
	s.vframes = 8
	s.position = Vector2(-CELL.x / 2.0, -FEET_Y)      # Ursprung der Figur = Mitte der Fuesse
	add_child(s)
	return s


## Tauscht die Texturen der Ebenen passend zu Outfit, Frisur und Hut.
func apply_look() -> void:
	_body.texture = load(SHEETS + "koerper_%s.png" % outfit)
	_hands_hinten.texture = load(SHEETS + "haende_%s_hinten.png" % outfit)
	_hands_vorn.texture = load(SHEETS + "haende_%s_vorn.png" % outfit)
	_tool_hinten.texture = load(SHEETS + "werkzeug_%s_hinten.png" % werkzeug)
	_tool_vorn.texture = load(SHEETS + "werkzeug_%s_vorn.png" % werkzeug)
	_head.texture = load(SHEETS + "kopf_%s%s.png" % [frisur, "_strohhut" if hut else ""])
	_update_frame()


func _physics_process(delta: float) -> void:
	var dir := Vector2(
		Input.get_axis("ui_left", "ui_right") + _key(KEY_D) - _key(KEY_A),
		Input.get_axis("ui_up", "ui_down") + _key(KEY_S) - _key(KEY_W)).limit_length(1.0)
	dir += auto_dir                                      # nur fuer automatische Tests
	var maeht_jetzt := auto_maehen or Input.is_physical_key_pressed(KEY_SPACE)
	if maeht_jetzt != maeht:
		maeht = maeht_jetzt
		_anim_time = 0.0
		_bild_alt = -1
	_moving = dir.length() > 0.2
	if _moving:
		var octant := posmod(roundi(dir.angle() / (PI / 4.0)), 8)
		_row = ROW_FOR_OCTANT[octant]
	if _moving or maeht:
		_anim_time += delta
	else:
		_anim_time = 0.0
	if maeht and werkzeug in STAND_WERKZEUGE:
		_moving = false                                    # bei diesen Arbeiten bleibt die Figur stehen
	velocity = dir * (MAEH_SPEED if maeht else SPEED) if _moving else Vector2.ZERO
	move_and_slide()
	_update_frame()


func _update_frame() -> void:
	var col := 0                                         # Spalte 0 = Ruhepose
	if maeht and werkzeug in STAND_WERKZEUGE:
		var bild := int(_anim_time * MAEH_FPS) % WALK_FRAMES
		col = STAND_WERKZEUGE[werkzeug][0] + bild
		if bild != _bild_alt and bild == STAND_WERKZEUGE[werkzeug][1]:   # in diesem Bild wirkt das Werkzeug
			match werkzeug:
				"spaten": stich.emit(vor_der_figur())
				"saatgut": saat.emit(vor_der_figur())
				"giesskanne": guss.emit(vor_der_figur())
		_bild_alt = bild
	elif maeht:
		var bild := int(_anim_time * MAEH_FPS) % WALK_FRAMES
		col = (SPALTE_MAEHEN_GEHEN if _moving else SPALTE_MAEHEN_STAND) + bild
		# geschnitten wird nur im Schwung von rechts nach links, genau dort, wo das Blatt liegt
		if bild != _bild_alt and _sense.schneidet[bild]:
			var b: Array = _sense.blatt[_row][bild]
			schnitt.emit(global_position + Vector2(b[0], b[1]))
		_bild_alt = bild
	elif _moving:
		col = SPALTE_GEHEN + int(_anim_time * ANIM_FPS) % WALK_FRAMES
	for layer: Sprite2D in [_tool_hinten, _hands_hinten, _body, _tool_vorn, _hands_vorn, _head]:
		layer.frame_coords = Vector2i(col, _row)
	for layer: Sprite2D in [_tool_hinten, _hands_hinten, _tool_vorn, _hands_vorn]:
		layer.visible = maeht


## Stelle am Boden direkt vor der Figur - dort wirken Spaten, Saatgut, Giesskanne und die Ernte.
func vor_der_figur() -> Vector2:
	var st: Array = _spaten.stich[_row]
	return global_position + Vector2(st[0], st[1])


func _key(k: Key) -> float:
	return 1.0 if Input.is_physical_key_pressed(k) else 0.0
