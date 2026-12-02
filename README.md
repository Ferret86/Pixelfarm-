# Pixelfarm (Arbeitstitel: „Lumenau – Das Tal der Lichter“)

Ein Cozy-Farmspiel in hochwertiger Pixelgrafik für PC (Steam), spielbar allein oder mit bis zu 4 Freunden im Koop.

![Stil-Referenz](docs/referenz/stil-referenz.png)

## Die Idee in einem Satz

Du übernimmst einen verlassenen Hof in einem Tal, das langsam einschläft – und bringst es mit Ernte, Angel, Kochlöffel und Freunden wieder zum Leuchten. **Je mehr du aufbaust, desto lebendiger und schöner wird die Spielwelt sichtbar animiert.**

## Dokumente

| Dokument | Inhalt |
|---|---|
| [01 – Game Design](docs/01-game-design.md) | Vision, Spielschleifen, alle Systeme (Farm, Angeln, Kochen, Markt, Multiplayer), Langzeitmotivation |
| [02 – Drehbuch](docs/02-drehbuch.md) | Welt, Figuren, Story in Akten, Schlüsselszenen, Feste |
| [03 – Technik & Fahrplan](docs/03-technik-und-fahrplan.md) | Engine-Wahl, Grafik-Pipeline, „Wow-Effekt“-Technik, Steam-Multiplayer, Meilensteine |
| [04 – Charakter, Animation & Spielgefühl](docs/04-charakter-und-spielgefuehl.md) | Figuren-Editor, Blickrichtungen, nahtlose Übergänge, Animationsliste, weitere Gameplay-Ideen |

## Kurzfassung der wichtigsten Entscheidungen

- **Engine:** Godot 4 (2D-Spezialist, kostenlos, direkte SpriteCook-Exporte, Steam über GodotSteam)
- **Grafik:** Pixel-Art, 32×32-Kacheln, interne Auflösung 640×360, dynamisches Licht und Shader für Wind, Wasser und Wetter
- **Assets:** SpriteCook (Figuren, Animationen, Tilesets, UI), Feinschliff per Pixel-Editor
- **Multiplayer:** 1–4 Spieler Koop, Einladung über Steam-Freundesliste, Host speichert die Welt
- **Spielfigur:** Anime-Stil, 80 Pixel hoch, frei anpassbar (Frisur, Kleidung, Hut, Farben) als 2D-Gliederpuppe
- **Nicht nötig:** Unity, Unreal, Blender, Mixamo

## Spiel starten

Das Godot-Projekt liegt in `game/`. Godot 4.3 oder neuer installieren, `game/project.godot` importieren und F5 drücken. Bisher gibt es eine Testszene mit Effekt-Demo: Die Spielfigur läuft in 8 Richtungen über eine Wiese mit Teich, Wasserspiegelung, Wind, Wolkenschatten und Tag-Nacht-Verlauf (Pfeiltasten oder WASD, F wechselt die Frisur, H den Hut, T lässt die Zeit schneller laufen, R schaltet den Regen ein und aus).
