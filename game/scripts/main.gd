extends Node2D
## Testszene: eine Wiese, auf der die Spielfigur in 8 Richtungen laeuft.
## Pfeiltasten oder WASD = gehen, F = Frisur wechseln, H = Hut auf/ab.

const Player := preload("res://scripts/player.gd")
const TILE := 32
const GRASS_A := Color8(104, 158, 80)
const GRASS_B := Color8(98, 150, 76)

var player: CharacterBody2D
var hint: Label


func _ready() -> void:
	RenderingServer.set_default_clear_color(GRASS_A)
	player = Player.new()
	add_child(player)
	var cam := Camera2D.new()
	cam.position = Vector2(0, -36)
	player.add_child(cam)

	var ui := CanvasLayer.new()
	add_child(ui)
	hint = Label.new()
	hint.position = Vector2(6, 4)
	hint.add_theme_font_size_override("font_size", 8)
	hint.text = "Pfeiltasten/WASD: gehen   F: Frisur   H: Hut"
	ui.add_child(hint)


func _process(_delta: float) -> void:
	queue_redraw()


func _unhandled_key_input(event: InputEvent) -> void:
	if not event.pressed or event.echo:
		return
	if event.physical_keycode == KEY_F:
		player.frisur = "bob" if player.frisur == "zopf" else "zopf"
		player.apply_look()
	elif event.physical_keycode == KEY_H:
		player.hut = not player.hut
		player.apply_look()


func _draw() -> void:
	# Schachbrett-Wiese rund um die Kamera, damit die Bewegung sichtbar ist
	var c := player.global_position
	var x0 := floori((c.x - 360) / TILE)
	var y0 := floori((c.y - 240) / TILE)
	for ty in range(y0, y0 + 16):
		for tx in range(x0, x0 + 24):
			if posmod(tx + ty, 2) == 1:
				draw_rect(Rect2(tx * TILE, ty * TILE, TILE, TILE), GRASS_B)
