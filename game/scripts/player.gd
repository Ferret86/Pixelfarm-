extends CharacterBody2D
## Spielfigur als Gliederpuppe aus zwei Ebenen: Koerper (Outfit) und Kopf (Frisur, optional mit Hut).
## Beide Ebenen nutzen Spritesheets mit gleichem Raster, erzeugt von tools/puppe_test.py:
## Zeilen = 8 Richtungen, Spalte 0 = Ruhepose, danach je 8 Spalten: Gehen, Maehen im Gehen,
## Maehen im Stand. Die Sense ist eine eigene Ebene mit 32 vorberechneten Drehwinkeln.

signal schnitt(wo: Vector2)       ## ein Sensenschwung geht durch: an dieser Stelle wird gemaeht

const SHEETS := "res://assets/character/puppe/sheets/"
const CELL := Vector2i(96, 108)
const FEET_Y := 100            # Zeile der Fusssohle innerhalb einer Zelle
const WALK_FRAMES := 8
const SPEED := 70.0            # Pixel pro Sekunde
const MAEH_SPEED := 26.0       # beim Maehen geht die Figur langsam
const ANIM_FPS := 10.0
const SPALTE_GEHEN := 1
const SPALTE_MAEHEN_GEHEN := 9
const SPALTE_MAEHEN_STAND := 17
const SPALTEN := 25
const SENSE_WINKEL := 32       # Bilder im Drehblatt der Sense
const SENSE_SCHWUNG := 68.0    # Grad nach links und rechts
# Blickrichtung je Zeile im Spritesheet, in Grad im Uhrzeigersinn von oben
const WINKEL_FOR_ROW := [180.0, 135.0, 90.0, 45.0, 0.0, 315.0, 270.0, 225.0]

# Eingabewinkel (rechts = 0, im Uhrzeigersinn in 45-Grad-Schritten) -> Zeile im Spritesheet
const ROW_FOR_OCTANT := [2, 1, 0, 7, 6, 5, 4, 3]

var outfit := "karohemd"
var frisur := "zopf"
var hut := true

var _body: Sprite2D
var _head: Sprite2D
var _row := 0
var _anim_time := 0.0
var _moving := false
var auto_dir := Vector2.ZERO
var auto_maehen := false       # nur fuer automatische Tests; im Spiel: Leertaste halten
var maeht := false
var _sense: Sprite2D
var _schwung_alt := 0.0


func _ready() -> void:
	_sense = Sprite2D.new()
	_sense.texture = load("res://assets/werkzeug/sense_drehung.png")
	_sense.hframes = SENSE_WINKEL
	_sense.visible = false
	add_child(_sense)
	_body = _make_layer()
	_head = _make_layer()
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
		_schwung_alt = 0.0
	_moving = dir.length() > 0.2
	if _moving:
		var octant := posmod(roundi(dir.angle() / (PI / 4.0)), 8)
		_row = ROW_FOR_OCTANT[octant]
	if _moving or maeht:
		_anim_time += delta
	else:
		_anim_time = 0.0
	velocity = dir * (MAEH_SPEED if maeht else SPEED) if _moving else Vector2.ZERO
	move_and_slide()
	_update_frame()
	_update_sense()


func _update_frame() -> void:
	var col := 0                                         # Spalte 0 = Ruhepose
	var bild := int(_anim_time * ANIM_FPS) % WALK_FRAMES
	if maeht:
		col = (SPALTE_MAEHEN_GEHEN if _moving else SPALTE_MAEHEN_STAND) + bild
	elif _moving:
		col = SPALTE_GEHEN + bild
	for layer in [_body, _head]:
		layer.frame_coords = Vector2i(col, _row)


## Die Sense schwingt im Takt der Arme um die Blickrichtung. Geht der Schwung durch die Mitte,
## wird vor der Figur gemaeht.
func _update_sense() -> void:
	_sense.visible = maeht
	if not maeht:
		return
	var schwung := sin(TAU * _anim_time * ANIM_FPS / WALK_FRAMES)
	var winkel := fposmod(WINKEL_FOR_ROW[_row] - SENSE_SCHWUNG * schwung, 360.0)
	_sense.frame = roundi(winkel / (360.0 / SENSE_WINKEL)) % SENSE_WINKEL
	var blick := Vector2.UP.rotated(deg_to_rad(WINKEL_FOR_ROW[_row]))
	var spitze := Vector2.UP.rotated(deg_to_rad(winkel))
	_sense.position = Vector2(0, -30) + blick * 6.0 + spitze * 14.0
	# zeigt die Sense von der Kamera weg, liegt sie hinter der Figur, sonst davor
	move_child(_sense, 0 if spitze.y < -0.25 else get_child_count() - 1)
	if signf(schwung) != signf(_schwung_alt) and _schwung_alt != 0.0:
		schnitt.emit(global_position + blick * 22.0)
	_schwung_alt = schwung


func _key(k: Key) -> float:
	return 1.0 if Input.is_physical_key_pressed(k) else 0.0
