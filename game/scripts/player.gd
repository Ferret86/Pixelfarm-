extends CharacterBody2D
## Spielfigur als Gliederpuppe aus zwei Ebenen: Koerper (Outfit) und Kopf (Frisur, optional mit Hut).
## Beide Ebenen nutzen Spritesheets mit gleichem Raster, erzeugt von tools/puppe_test.py:
## Zeilen = 8 Richtungen, Spalte 0 = Ruhepose, Spalten 1-8 = Geh-Zyklus.

const SHEETS := "res://assets/character/puppe/sheets/"
const CELL := Vector2i(96, 108)
const FEET_Y := 100            # Zeile der Fusssohle innerhalb einer Zelle
const WALK_FRAMES := 8
const SPEED := 70.0            # Pixel pro Sekunde
const ANIM_FPS := 10.0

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


func _ready() -> void:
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
	s.hframes = WALK_FRAMES + 1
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
	_moving = dir.length() > 0.2
	if _moving:
		var octant := posmod(roundi(dir.angle() / (PI / 4.0)), 8)
		_row = ROW_FOR_OCTANT[octant]
		_anim_time += delta
	else:
		_anim_time = 0.0
	velocity = dir * SPEED if _moving else Vector2.ZERO
	move_and_slide()
	_update_frame()


func _update_frame() -> void:
	var col := 0                                         # Spalte 0 = Ruhepose
	if _moving:
		col = 1 + int(_anim_time * ANIM_FPS) % WALK_FRAMES
	for layer in [_body, _head]:
		layer.frame_coords = Vector2i(col, _row)


func _key(k: Key) -> float:
	return 1.0 if Input.is_physical_key_pressed(k) else 0.0
