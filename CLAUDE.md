# Pixelfarm – Arbeitsnotizen für Claude

Cozy-Farmspiel in Pixel-Art für Steam (PC), Koop für 1–4 Spieler. Engine: Godot 4.3+. Mit dem Nutzer wird Deutsch gesprochen; Code-Kommentare und Dokumente sind deutsch.

## Wo was liegt

- `docs/` – Konzept: `01-game-design.md` (Systeme), `02-drehbuch.md` (Story), `03-technik-und-fahrplan.md` (Technik, Effekte, Etappen), `04-charakter-und-spielgefuehl.md` (Figur, Animation, Werkzeuge). Nach Änderungen am Spiel die passenden Abschnitte mitpflegen.
- `game/` – Godot-Projekt. Testszene: `scenes/main.tscn`, Logik in `scripts/main.gd` und `scripts/player.gd`, Shader in `shaders/`.
- `tools/puppe_test.py` – erzeugt aus den Quellbildern in `game/assets/character/puppe/quelle/` die Spritesheets in `…/sheets/` und die Daten in `game/data/`. Braucht Python mit Pillow. Nach Änderungen an Figur, Bewegung oder Werkzeugen neu ausführen.
- `tools/godot_*_aufnahme.gd` – Skripte, die das Spiel automatisch steuern und Bildschirmfotos speichern (`godot --path game -s <skript>`, Zielordner über die Umgebungsvariable `SHOT_DIR`).
- `spritecook-assets.json` – Zuordnung der Dateien zu SpriteCook-Asset-IDs.

## Wie die Figur funktioniert

Gliederpuppe aus Ebenen (Werkzeug hinten, Hände hinten, Körper, Werkzeug vorn, Hände vorn, Kopf). Fünf gezeichnete Ansichten (unten, unten_links, seite, oben_links, hinten), die übrigen drei Richtungen sind Spiegelungen. Bewegung entsteht im Skript aus Gelenken, nicht aus gezeichneten Einzelbildern – neue Animationen kosten keine Credits. Werkzeuge werden über ein einfaches Raummodell berechnet, damit die Hände in jeder Richtung am Stiel liegen.

## Regeln aus der bisherigen Zusammenarbeit

- **SpriteCook-Credits sind knapp.** Vor jeder Ausgabe erst überlegen, Kosten nennen und bei neuen Motiven zuerst ein einzelnes Testbild erzeugen. Was sich im Code lösen lässt (Animation, Shader, Effekte), wird im Code gelöst.
- **Modell für Grafiken:** `pixel-engine-image-v1` (zeichnet exakt in Zielgröße bis 128 Pixel, 6 Credits, nur Text). Figur und Umgebung stammen daraus, der Stil passt zusammen. Deckungsgleiche Varianten der Figur (anderes Outfit, andere Frisur) entstehen per `edit_asset_id` aus einem bestehenden Bild.
- **Stil:** Anime, Figur 80 Pixel hoch, 32er-Raster, interne Auflösung 640×360.
- **Pflanzenwelt:** vorerst heimische Arten wie in Mitteleuropa.
- **Realismus:** Bewegungen sollen stimmen (z. B. echter Sensenschwung, Hände am Stiel). Bei Unsicherheit nachschlagen statt raten.
- **Ehrlich berichten:** Ergebnisse immer als Bild oder Aufnahme zeigen und offen sagen, was noch nicht gut ist.
- **Ruhiges Bild:** Flächen wie die Wiese dürfen nicht flimmern – wenig Kontrast in der Masse, Bewegung nur stellenweise (Böen), Blumen in Gruppen. Stellgrößen: `GRAS_RUHE` in `main.gd`, Farbtöne und Böen in `shaders/wind.gdshader`; Prüfaufnahme mit `tools/godot_wiese_aufnahme.gd`.
- Fehler nicht mit Zusatzkosten überdecken; der Nutzer achtet auf Details wie Spiegelungen, Haare unter dem Hut und Blickrichtung.

## Stand

Spielbar in der Testszene: Gehen in 8 Richtungen, Mähen (Sense), Umgraben (Spaten), Möhren säen, gießen, wachsen, ernten. Effekte: Wasserspiegelung, Wind, Wolkenschatten, Tag-Nacht, Laterne, Regen mit Pfützen. Tasten stehen im Hinweistext der Szene.

Noch offen: Speichern, Inventar und Werkzeugleiste, Latzhose für zwei Ansichten, weitere Feldfrüchte, freiwillige Beet-Schritte (Harken, Kompost), Multiplayer, gemaltes Kachelset für Wege und Acker.
