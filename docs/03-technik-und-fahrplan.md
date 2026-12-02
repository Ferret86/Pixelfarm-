# 03 – Technik & Fahrplan

## 1. Welche Werkzeuge?

| Werkzeug | Einsatz | Urteil |
|---|---|---|
| **Godot 4** | Spiel-Engine | **Empfohlen.** Beste 2D-Unterstützung, kostenlos, keine Lizenzgebühren, schlanke Projekte, SpriteCook exportiert direkt Godot-Pakete |
| **SpriteCook** | Figuren, Animationen, Tilesets, UI | **Kernwerkzeug** für die Grafik |
| **Pixel-Editor** (Aseprite, kostenpflichtig, oder Pixelorama, kostenlos) | Feinschliff, Korrekturen, Sonderanimationen | **Nötig** – KI-Assets brauchen Nacharbeit, damit alles aus einem Guss wirkt |
| **Blender** | Optional: Trailer | Nicht nötig |
| **Unity** | Alternative Engine | Möglich, aber ohne Vorteil für dieses Projekt |
| **Unreal Engine** | 3D-Engine | Für 2D-Pixel-Art ungeeignet |
| **Mixamo** | Animationen für 3D-Figuren | Nicht nötig |

**Kosten zum Einplanen:** Steam-Direct-Gebühr (einmalig ca. 100 USD pro Spiel), SpriteCook-Guthaben, ggf. Aseprite, Musik/Sound.

---

## 2. Grafik-Vorgaben

- **Kachelgröße:** 32×32 Pixel
- **Figuren:** 80 Pixel hoch, als 2D-Gliederpuppe aus tauschbaren Teilen – Details in [Dokument 04](04-charakter-und-spielgefuehl.md)
- **Interne Auflösung:** 640×360, ganzzahlig skaliert (×3 = Full HD, ×6 = 4K) – so bleibt jedes Pixel scharf
- **Palette:** warme, begrenzte Farbpalette (ca. 48–64 Farben), pro Jahreszeit leicht verschoben
- **Perspektive:** Top-down mit leichter Schrägsicht wie im Referenzbild
- **Stiltreue:** Ein Stil-Leitbild (Referenzbild + erste abgenommene Assets) wird in SpriteCook als Vorlage gespeichert und bei jeder Generierung mitgegeben

---

## 3. So entsteht der Wow-Effekt

Der Eindruck „diese Welt lebt“ kommt weniger von einzelnen Sprites als von vielen kleinen Bewegungen und gutem Licht.

### Licht & Atmosphäre

- **Dynamischer Tag-Nacht-Verlauf** mit Farbverläufen (goldene Stunde, blaue Stunde, Mondlicht)
- **Echte 2D-Lichtquellen** mit Schatten: Laternen, Fenster, Lagerfeuer, Glimmlinge
- **Normal Maps** auf wichtigen Sprites, damit Licht plastisch wirkt
- **Wolkenschatten**, die langsam über die Landschaft ziehen
- **Lichtstrahlen** durch Baumkronen, Morgennebel, Hitzeflimmern

### Bewegung überall

- **Wind-Shader:** Gras, Getreide, Baumkronen und Wäsche wiegen sich; Böen laufen als Welle durchs Feld
- **Pflanzen reagieren:** Gras und Feldfrüchte biegen sich, wenn man hindurchläuft
- **Wasser-Shader:** Wellen, Spiegelungen, Uferschaum, Ringe bei Regen und Fischen
- **Partikel:** Blütenblätter, Laub, Pollen, Schnee, Rauch, Staub beim Rennen, Wasserspritzer
- **Umgebungstiere:** Vögel fliegen auf, Schmetterlinge, Frösche, Eichhörnchen, springende Fische
- **Wetter:** Niesel, Gewitter, Nebel, Schnee; Pfützen mit Spiegelung, nasse dunklere Böden

### Spielgefühl („Juice“)

- Stauchen und Strecken bei Werkzeugschlägen, Ernte hüpft heraus
- Sanfte Kamera, leichtes Wackeln bei schweren Aktionen
- Befriedigende Sounds für jede Handlung
- Liebevoll animierte Oberfläche (aufploppende Fenster, wackelnde Symbole)

### Fortschritt = mehr Leben

Jede entzündete Laterne schaltet in ihrer Region zusätzliche Animationsebenen frei (mehr Tiere, Lichter, Blüten, Glimmlinge). Technisch: ein „Lebendigkeits“-Wert pro Region, der Partikel, Tiere und Licht steuert.

---

### Stand der Effekte in Godot

![Effekt-Demo aus Godot](vorschau/godot-effekte.gif)

In der Testszene (`game/scripts/main.gd`, Shader in `game/shaders/`) laufen bereits, ohne SpriteCook-Credits:

| Effekt | Umsetzung |
|---|---|
| Wasserspiegelung der Figur | gespiegelte Kopie der Figur, nur auf der offenen Wasserfläche sichtbar (nicht auf Uferschaum und Rand), wellig verzerrt, bläulich und nach unten ausblendend |
| Regen | schräge Regenfäden, Spritzer am Boden, Tropfenringe auf dem Teich, dunklere Stimmung, Laterne geht an |
| Pfützen | wachsen bei Regen von der Mitte aus, zeigen Tropfenringe und spiegeln die Figur; trocknen danach langsam |
| Nasser Boden | Wiese wird bei Regen dunkler und satter |
| Wasser | Tiefenverlauf, wandernde Wellen, Glitzern, atmender Uferschaum |
| Verwilderte Wiese im Wind | dicht stehende Grasbüschel mit kleinen Lichtungen. Der Shader zieht die Grasfarben auf vier nahe Grüntöne zusammen (keine fast schwarzen Konturen, keine grellen Glanzlichter), damit die Fläche ruhig wirkt; Blumen behalten ihre gemalten Farben und stehen in Gruppen einer Art. Die Wiese steht überwiegend still, nur wo eine Böe durchzieht, neigen sich die Halme. Gemähter Rasen ist heller als hohes Gras |
| Mähen mit der Sense | Leertaste halten: Die Figur schwingt die Sense im Stand oder langsam gehend; jeder Schwung mäht einen Bogen vor ihr zu kurzem Rasen, Halme fliegen auf, das Schnittgut wird als Heu gezählt |
| Umgraben mit dem Spaten | Leertaste halten: Die Figur setzt den Spaten an, tritt ihn ein, hebelt und wendet die Scholle; das Feld vor ihr wird zu Erde mit groben Schollen und unregelmäßiger Kante. Geht nur auf gemähter Fläche. Dabei fallen Soden, Steine und Würmer an |
| Säen | Die Figur streut Saat auf das Feld vor sich; drei Möhren pro Feld |
| Gießen | Die Figur neigt die Gießkanne, Wasser läuft aus der Tülle, das Feld wird dunkler |
| Wachsen | Über Nacht wächst, was gegossen wurde oder Regen abbekommen hat – vier Stufen bis zur Reife |
| Ernten | Taste E vor einem reifen Feld; das Beet bleibt bestehen |
| Gras reagiert auf die Figur | Halme in der Nähe werden zur Seite gedrückt und niedergetreten und rascheln, solange die Figur läuft (im Shader, ein gemeinsames Material für alle Pflanzen) |
| Wolkenschatten | ziehen langsam über die Wiese |
| Blütenblätter | treiben mit dem Wind durchs Bild |
| Tag-Nacht-Verlauf | Morgenrot, Tag, Abendrot, Nacht |
| Laterne | warmes Licht, das bei Dämmerung angeht |
| Glühwürmchen | erscheinen nachts am Teich |
| Schatten und Kamera | weicher Schatten unter der Figur, sanft nachziehende Kamera |

### Gemalte Grafiken der Umgebung

![Testszene in Godot](vorschau/godot-test.png)

![Mähen mit der Sense](vorschau/godot-gras.gif)

Die Wiese wurde nachträglich beruhigt (oben vorher, unten nachher; die Mäh-Aufnahme darüber zeigt noch den alten Stand):

![Wiese vorher und nachher](vorschau/godot-wiese-vergleich.png)

![Ruhige Wiese in Bewegung](vorschau/godot-wiese-ruhig.gif)

![Gemähte Stelle in der ruhigen Wiese](vorschau/godot-wiese-maehen.png)

![Beet umgraben](vorschau/godot-beet.gif)

![Möhren säen, gießen, wachsen, ernten](vorschau/godot-moehren.gif)

Pflanzen und Gegenstände liegen in `game/assets/welt/` und stammen aus demselben SpriteCook-Modell wie die Spielfigur (`pixel-engine-image-v1`). Es zeichnet exakt in Zielgröße bis 128 Pixel und kostet 6 Credits pro Bild; der Pixel-Stil passt zur Figur. Dieses Modell ist der Standard für Umgebungsgrafiken.

- **Pflanzenwelt:** vorerst heimische Arten wie in Mitteleuropa – Wiesengräser, Klee, Gänseblümchen, Löwenzahn, Klatschmohn, Holunder, Seerosen. Der Kirschbaum bleibt ein Einzelstück; als weitere Bäume sind Apfelbaum, Eiche und Birke vorgesehen.
- **Gegenstände:** Laterne, Feldsteine, Findling, Weidezaun, Holzkiste.
- **Weiterhin aus dem Shader:** Wiese und Wasser, weil die Effekte darauf aufbauen. Ein gemaltes Kachelset für Acker und Wege folgt mit dem Farmen.

**Noch nicht umgesetzt:** Schnee, Nebel, Gewitter, Lichtstrahlen, Spiegelung von Gegenständen, Fußspuren und Staub, Normal Maps.

---

## 4. Multiplayer-Technik

- **GodotSteam** bindet Steamworks an (Freundesliste, Lobbys, Einladungen, Erfolge, Cloud-Speicherstände).
- **Verbindung:** Steam-Netzwerk (Relay) – keine Portfreigaben, keine eigenen Server, keine Serverkosten.
- **Modell:** Host-autoritativ. Der Host berechnet die Welt, Mitspieler senden Eingaben und erhalten den Zustand.
- **Speichern:** Welt beim Host (plus Steam Cloud), Figuren der Mitspieler in der Welt des Hosts.
- **Große Welt:** Aufteilung in Regionen/Abschnitte, die nachgeladen werden; simuliert werden nur Bereiche mit Spielern, der Rest wird beim Betreten „nachgerechnet“ (z. B. Pflanzenwachstum über vergangene Tage).

**Wichtig:** Multiplayer muss **von Anfang an** mitgebaut werden. Ein fertiges Einzelspieler-Spiel nachträglich umzubauen ist der teuerste Fehler bei solchen Projekten.

---

## 5. Fahrplan

Ehrliche Einordnung: Ein Farmspiel mit großer Welt und Multiplayer ist ein Mehrjahresprojekt. Der Weg dorthin führt über kleine, spielbare Etappen – jede davon ist für sich ein Erfolg.

### Etappe 0 – Stil finden

- Stil-Leitbild: Spielfigur, ein Kachelset (Gras/Erde/Wasser), Haus, 3 Pflanzen, Werkzeugleiste
- Entscheidung über Palette und Figurengröße
- **Ergebnis:** ein Standbild, das wie das fertige Spiel aussieht

### Etappe 1 – Kernschleife (Prototyp)

- Laufen, hacken, säen, gießen, wachsen, ernten, schlafen, verkaufen
- Inventar, Werkzeugleiste, Tag-Nacht-Verlauf
- Zwei Spieler können sich bereits über Steam verbinden
- **Ergebnis:** 10 Minuten Spaß auf einem kleinen Hof

### Etappe 2 – Vertikaler Schnitt

- Hof + Dorf + ein Stück See, eine Jahreszeit
- Angeln, Kochen, 3 Dorfbewohner, Markttag, erster Zug
- Volle Wow-Politur für diesen kleinen Ausschnitt (Licht, Wind, Wasser, Wetter)
- **Ergebnis:** Material für Trailer und Steam-Seite

### Etappe 3 – Steam-Seite & Demo

- Steam-Seite online, Wunschlisten sammeln
- Demo mit Prolog und Akt 1, Teilnahme am Steam Next Fest

### Etappe 4 – Inhalte ausbauen

- Alle vier Jahreszeiten, Regionen 2–4, Sortenzucht, Feste, Tiere
- Geschlossene Tests mit Freunden

### Etappe 5 – Early Access

- Start mit Akt 1–2 und vier Regionen
- Regionen 5–7 und Akt 3–4 als große Updates

---

## 6. Projektstruktur (geplant)

```
Pixelfarm-/
├── docs/            Design, Drehbuch, Technik (dieses Verzeichnis)
├── game/            Godot-Projekt
│   ├── assets/      Sprites, Tilesets, Audio
│   ├── scenes/      Welt, Figuren, UI
│   ├── scripts/     Spiellogik
│   └── data/        Pflanzen, Fische, Rezepte, Dialoge als Datendateien
└── README.md
```

Inhalte wie Pflanzen, Fische, Rezepte und Dialoge werden als Datendateien angelegt, damit neue Inhalte ohne Programmieränderung hinzukommen können.
