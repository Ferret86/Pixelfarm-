# 04 – Charakter, Animation & Spielgefühl

Ziel: Die Spielfigur soll sich so gut anfühlen, dass schon das Herumlaufen und Gießen Freude macht. Bewegungen gehen fließend ineinander über, nichts „springt“.

## 1. Blickrichtungen: 8 statt 6

**Empfehlung: 8 Richtungen** (unten, oben, links, rechts und die vier Diagonalen).

- **Passt zum Kachelraster.** Felder liegen in einem quadratischen Raster – mit 8 Richtungen kann die Figur jedes Nachbarfeld direkt ansehen und bearbeiten. 6 Richtungen passen nur zu Sechseck-Rastern.
- **Kostet kaum mehr als 6.** Linke Ansichten entstehen durch Spiegeln der rechten. Gezeichnet werden nur **5 Ansichten** (unten, unten-seitlich, seitlich, oben-seitlich, oben). Bei 6 Richtungen wären es 4.
- **Bewegung ist frei (360° mit Stick)**, die Figur zeigt jeweils die nächstliegende der 8 Ansichten.

## 2. Nahtlose Übergänge – so funktioniert es

### Grundregeln für alle Animationen

1. **Gemeinsame Schlüsselpose.** Jede Aktion beginnt und endet in derselben neutralen Pose der jeweiligen Richtung. Dadurch lässt sich alles mit allem verketten.
2. **Vier Phasen pro Aktion:** Ausholen → Aktion → Nachschwingen → Zurückkehren. Die letzte Phase darf durch Loslaufen oder die nächste Aktion **abgebrochen** werden – das Spiel reagiert sofort, sieht aber trotzdem weich aus.
3. **Schleifen statt Neustart.** Wer die Taste hält (z. B. fünf Felder gießen), bleibt in der Arbeitshaltung und wiederholt nur den Mittelteil, statt jedes Mal aufzustehen.
4. **Eingaben vormerken.** Ein Tastendruck kurz vor Ende einer Animation wird gemerkt und direkt danach ausgeführt.

### Übergangs-Animationen

| Übergang | Umsetzung |
|---|---|
| Stehen → Gehen → Rennen | Kurze Anlauf- und Abbremsbilder (2–3 Bilder), beim Abbremsen kleine Staubwolke |
| Drehen | Die Figur dreht sich über die Zwischenrichtungen (unten → unten-seitlich → seitlich …) statt umzuspringen |
| Werkzeug wechseln | Kurzes Wegstecken/Hervorholen, Werkzeug sichtbar am Rücken oder Gürtel |
| Aufheben → Tragen → Ablegen | Durchgehende Bewegung, Gegenstand bleibt in den Händen sichtbar |
| Hinsetzen, Hinlegen, Aufstehen | Eigene Übergänge, keine harten Schnitte |

### Technik in Godot

- **Animationsbaum mit Zustandsautomat** steuert, welche Animation in welche übergehen darf.
- **Animationen laufen mit 12 Bildern pro Sekunde**, die Bewegung über den Bildschirm mit 60 – das wirkt flüssig und bleibt echte Pixel-Art.
- **8–12 Bilder pro Zyklus** (Gehen, Rennen), Aktionen 8–14 Bilder.
- Im Multiplayer wird nur der Zustand übertragen (z. B. „gießt, Richtung 3“), die Animation spielt bei jedem Mitspieler lokal weich ab.

## 3. Leben in der Figur

Kleine Details, die den Unterschied machen:

- **Nachschwingen:** Haare, Hutkrempe, Zopf und Kleidung bewegen sich leicht verzögert.
- **Atmen und Blinzeln** im Stand.
- **Warte-Gesten** nach einigen Sekunden: strecken, Schweiß abwischen, in den Himmel schauen, Hut zurechtrücken, mit dem Fuß wippen.
- **Reaktion auf die Umgebung:**
  - Regen: Hand über die Augen, schnellerer geduckter Lauf
  - Kälte: zittern, Hände reiben, sichtbarer Atem
  - Hitze: langsamer, fächelt sich Luft zu
  - Müdigkeit: hängende Schultern, gähnen
  - Flaches Wasser: waten mit Spritzern
- **Blickkontakt:** Die Figur dreht den Kopf zu nahen Tieren, Freunden und besonderen Dingen.
- **Untergrund:** andere Schrittgeräusche und Spuren auf Gras, Erde, Holz, Stein, Schnee, Sand.
- **Freude:** kleiner Hüpfer bei seltenen Funden, stolzes Hochhalten großer Fische und Riesengemüse.

## 4. Animationsliste nach Ausbaustufen

Jeweils in 5 gezeichneten Ansichten (ergibt 8 Richtungen).

**Stufe 1 – Prototyp (8 Animationen)**
Stehen, Gehen, Rennen, Hacken, Gießen, Säen, Ernten/Aufheben, Tragen

**Stufe 2 – Vertikaler Schnitt (+10)**
Axt, Spitzhacke, Sichel, Angel auswerfen, Angel warten, Angel drillen, Fang hochhalten, Streicheln, Essen, Sitzen

**Stufe 3 – Ausbau (+12)**
Schlafen, Schwimmen, Werfen, Fangen, Kochen, Melken, Reiten, Kescher schwingen, Musizieren, Jubeln, Winken, Tanzen

**Stufe 4 – Feinschliff**
Warte-Gesten, Wetterreaktionen, Übergänge, Emotes

Zum Umfang: Stufe 1 bedeutet rund 8 × 5 × 8 = **320 Einzelbilder**, alle Stufen zusammen deutlich über 1.500. Deshalb wird stufenweise gearbeitet.

## 5. Wie die Animationen entstehen – zwei Wege

### Weg A – SpriteCook + Handarbeit (empfohlen)

- SpriteCook liefert Grundfigur, die vier Hauptansichten sowie Geh- und Renn-Zyklen direkt. Diagonalen und Farm-Aktionen entstehen über Drehung und eigene Animationen.
- Nacharbeit im Pixel-Editor: Schlüsselposen angleichen, Übergänge säubern.
- **Vorteil:** Sieht aus wie das Referenzbild – handgemalter Pixel-Charme.
- **Nachteil:** Jede neue Animation mal 5 Ansichten kostet Guthaben und Nacharbeit.

### Weg B – 3D-Figur als Pixel-Vorlage (Blender + Mixamo)

- Figur in Blender als einfaches 3D-Modell, Bewegungen aus Mixamo, Ausgabe als Pixel-Bilder aus beliebig vielen Winkeln.
- **Vorteil:** Beliebig viele Richtungen und perfekt weiche Übergänge praktisch gratis; neue Kleidung ist schnell gemacht.
- **Nachteil:** Wirkt leicht „gerendert“ statt gemalt; Farm-Aktionen gibt es bei Mixamo kaum, sie müssten selbst animiert werden; braucht 3D-Kenntnisse.

**Vorgehen:** In Etappe 0 Weg A mit der Geh-Animation in 8 Richtungen testen. Überzeugt das Ergebnis, bleibt es dabei. Weg B ist die Ausweichlösung.

## 6. Folge für den Figuren-Editor

Viele Richtungen und viele Animationen vertragen sich schlecht mit frei kombinierbaren Einzelteilen (jede Frisur und jedes Hemd müsste für jedes der über 1.500 Bilder gezeichnet werden).

**Empfehlung:** Statt Baukasten eine Auswahl **fertiger Figuren mit kompletten Outfits**, die als Ganzes umgefärbt und umgestaltet werden (SpriteCook kann eine Figur samt aller Animationen neu einkleiden). Dazu frei wählbare Farben für Haare, Haut und Kleidung. Neue Outfits sind im Spiel Belohnungen (Schneiderin im Dorf, Feste).

## 7. Weitere Gameplay-Vorschläge

### Die Welt anfassen können

- **Tragen, Werfen, Fangen:** Kisten, Kürbisse, Heuballen sind echte Gegenstände. Freunde werfen sich die Ernte zu – eine Menschenkette vom Feld zum Wagen ist schneller und macht Spaß.
- **Schubkarre und Handwagen** für große Ernten; ein Freund darf mitfahren.
- **Hühner hochheben**, Tiere führen, Katze auf den Arm nehmen.
- **Überall hinsetzen oder ins Gras legen** – Wolken beobachten, Sterne schauen (Sternbilder für den Almanach).
- **Schwimmen und Tauchen** im See; vom Steg springen; Muscheln und versunkene Fundstücke.
- **Kleine Sprünge** über niedrige Zäune und Bäche.

### Werkzeuge mit Gefühl

- **Aufladen:** Taste halten für größere Wirkung (Gießkanne bewässert eine Reihe, Hacke drei Felder) – mit eigener Ausholpose.
- **Arbeitsfluss:** Wer im gleichmäßigen Takt arbeitet, kommt in einen „Fluss“ – die Figur summt, Ausdauer sinkt langsamer. Belohnt entspanntes Spielen statt Hektik.
- **Kontexttaste** (einstellbar): Die Figur wählt automatisch das passende Werkzeug für das Feld vor ihr.

### Kleine Hobbys

- **Insekten fangen** mit dem Kescher, **Fotografieren** (Fotos als Wandbilder), **Drachen steigen lassen** an windigen Tagen.
- **Instrumente:** Gitarre, Flöte, Trommel – Freunde können gemeinsam musizieren, Dorfbewohner bleiben stehen und hören zu.
- **Schatzsuche** mit Flaschenpost-Karten.

### Wetter und Nacht als Spielinhalt

- Regen gießt die Felder, lockt Frösche und besondere Fische an.
- Sturm schüttelt Obst von den Bäumen; Wind treibt die Mühle schneller an.
- Nachts: nachtblühende Pflanzen, Motten, Sternschnuppen, Glimmlinge – ein Grund, lange aufzubleiben.
- Wettervorhersage beim Bürgermeister, damit sich der nächste Tag planen lässt.

### Gemeinsamkeit

- **Gemeinsame Mahlzeit:** Wer zusammen am Tisch isst, bekommt einen stärkeren Bonus als allein.
- **Huckepack** und **Hand in Hand rennen** als verspielte Koop-Gesten.

### Persönliche Ziele

- **Traumtafel:** Jeder Spieler wählt einen eigenen Traum (Meisteranglerin, Sternekoch, Züchter, Sammlerin, Tierfreund). Daraus ergeben sich persönliche Langzeitziele und passende Belohnungen – wichtig, damit im Koop jeder seine eigene Rolle findet.
- **Kleine Momente:** Zufällige Ereignisse (ein Kalb wird geboren, ein Wanderzirkus kommt, ein Glimmling folgt dir einen Tag lang) halten den Alltag frisch.

## 8. Ergebnis des ersten Tests (Weg A)

![Geh-Animation in 8 Richtungen](vorschau/gehen_8_richtungen.gif)

Erzeugt mit SpriteCook: Grundfigur, zwei Diagonal-Ansichten und fünf Geh-Zyklen à 8 Bilder (184 Credits). Die linken drei Richtungen sind gespiegelt. Dateien liegen in `game/assets/character/farmerin/`, die SpriteCook-Kennungen in `spritecook-assets.json`.

**Was gut funktioniert**

- Figur, Outfit und Farben bleiben über alle Ansichten hinweg gleich.
- Seitlich und unten-seitlich laufen sauber.

**Was nachgebessert werden muss**

- Die Grundfigur steht leicht schräg. Dadurch sehen „unten“ und „unten-seitlich“ fast gleich aus, und „oben“ ist ebenfalls leicht gedreht. Nötig ist eine streng frontale und eine streng rückwärtige Ansicht.
- „Oben-seitlich“ dreht sich während des Zyklus weiter zur Seite und wird dabei etwas größer – muss neu erzeugt werden.
- Die Figur ist rund 170 Pixel hoch, geplant waren 48. Diese Detailtiefe entspricht dem Referenzbild, passt aber nicht zu 32×32-Kacheln. Entweder wird das Raster größer (z. B. 64er-Kacheln bei 1280×720 interner Auflösung) oder die Figur wird kleiner und schlichter neu erzeugt.
