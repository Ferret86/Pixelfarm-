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

## 5. Figuren-Editor: anpassbare Basisfigur

**Entscheidung:** Der Spieler gestaltet seine Figur selbst – Körper, Gesicht, Frisur und Kleidung sind frei kombinierbar. Die Figur aus dem ersten Test (Abschnitt 8) entsprach nicht dem gewünschten Aussehen und wird nicht weiterverwendet.

### Stil-Leitbild: Anime

Die Figur soll dem Referenzbild entsprechen: große ausdrucksstarke Augen mit Glanzlichtern, kleine Nase, offenes Lächeln, gerötete Wangen, voluminöses Haar mit langen Strähnen, weiche Schattierung. Diese beiden Entwürfe (aus dem Referenzbild abgeleitet) sind die Zielvorgabe für die 3D-Basisfigur:

![Figur im Anime-Stil](vorschau/figur-anime-stil.png)

### Was einstellbar sein soll

| Bereich | Optionen |
|---|---|
| **Körper** | Körperbau, Größe, Hautton |
| **Gesicht** | Augenform und -farbe, Brauen, Mund, Nase, Wangen, Sommersprossen, Bart |
| **Haare** | Frisur, Farbe, Pony, Zopf |
| **Kleidung** | Oberteil, Unterteil, Schuhe, Handschuhe – jeweils mit Farbwahl |
| **Extras** | Hut, Brille, Halstuch, Rucksack, Schmuck |

Neue Kleidung und Frisuren sind Belohnungen im Spiel (Schneiderin, Feste, Erfolge, selbst gefärbte Stoffe).

### Warum das den Herstellungsweg ändert

Mit gezeichneten Sprites müsste **jedes Einzelteil für jedes Bild jeder Animation in jeder Richtung** passgenau vorliegen: 20 Frisuren × über 1.500 Bilder sind 30.000 Bilder – nur für die Haare. KI-Werkzeuge wie SpriteCook erzeugen ganze Figuren, aber keine pixelgenau deckungsgleichen Einzelteile. Von Hand ist das für ein kleines Team nicht zu schaffen.

### Lösung: 3D-Figur, als Pixel-Art dargestellt

Die Spielfigur ist intern ein 3D-Modell mit Skelett. Das Spiel zeigt sie in niedriger Auflösung mit Umrisslinie und flächigen Farben, sodass sie wie Pixel-Art aussieht und sich in die 2D-Welt einfügt.

| Wunsch | Wie die 3D-Figur ihn erfüllt |
|---|---|
| Anpassbarer Körper | Regler für Körperbau und Größe (Formschlüssel) |
| Gesichtsmerkmale | Austauschbare Augen-, Mund- und Brauen-Texturen, Farbwahl |
| Kleidung und Frisuren | Einzelne Teile, die am selben Skelett hängen – jede Animation funktioniert automatisch mit jedem Teil |
| 8 oder mehr Blickrichtungen | Beliebig viele Winkel ohne Mehraufwand |
| Nahtlose Übergänge | Echte Überblendung zwischen Bewegungen statt vorgezeichneter Zwischenbilder |
| Neue Animationen | Einmal erstellen, gilt für alle Figuren und Outfits |

Damit es nach Pixel-Art aussieht und nicht nach 3D:

- Darstellung in kleiner Auflösung, ganzzahlig vergrößert
- Animation in 12 Schritten pro Sekunde statt stufenlos
- Drehung rastet auf 8 oder 16 Richtungen ein
- Dunkle Umrisslinie, wenige Farbstufen pro Fläche, feste Farbpalette

### Werkzeuge für diesen Weg

- **Blender:** Basisfigur, Kleidung, Frisuren modellieren und anpassen
- **Mixamo:** Skelett automatisch einsetzen; fertige Grundbewegungen (stehen, gehen, rennen, tragen, sitzen). Farm-Aktionen sind dort nur teilweise vorhanden und müssen ergänzt werden
- **Fertige Basisfiguren als Startpunkt** (am PC zu prüfen): VRoid Studio (kostenlos, Anime-Stil wie im Referenzbild, bringt Körper-, Gesichts-, Frisur- und Kleidungsregler mit) oder MPFB/MakeHuman für Blender (frei nutzbar, realistischere Proportionen)
- **Godot:** stellt die 3D-Figur in einem kleinen Bildausschnitt dar und setzt sie in die 2D-Welt
- **SpriteCook:** weiterhin für Welt, Kacheln, Gebäude, Pflanzen, Tiere, Gegenstände und Oberfläche

### Ehrliche Einschränkungen

- Die Figur wirkt etwas „sauberer“ als handgemalte Pixel-Art. Ob das zum Rest der Welt passt, zeigt nur ein Test.
- Tiere und Dorfbewohner sollten für einen einheitlichen Look denselben Weg gehen – oder bewusst als gezeichnete Sprites bleiben, wenn der Test zeigt, dass beides nebeneinander funktioniert.
- Dieser Weg braucht Arbeit am PC in Blender; vom Smartphone aus lässt er sich nur planen.

## 6. Nächster Test für die Figur

1. Basisfigur im gewünschten Stil am PC erstellen (VRoid Studio oder Blender).
2. Skelett und Geh-Animation über Mixamo.
3. In Godot als Pixel-Darstellung auf eine Wiese aus SpriteCook-Kacheln setzen.
4. Zwei Frisuren und zwei Outfits tauschen.

Überzeugt das Bild, wird der Weg festgelegt.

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

## 8. Ergebnis des ersten Tests (gezeichnete Sprites – verworfen)

![Geh-Animation in 8 Richtungen](vorschau/gehen_8_richtungen.gif)

Erzeugt mit SpriteCook: Grundfigur, zwei Diagonal-Ansichten und fünf Geh-Zyklen à 8 Bilder (184 Credits). Die linken drei Richtungen sind gespiegelt. Dateien liegen in `game/assets/character/farmerin/`, die SpriteCook-Kennungen in `spritecook-assets.json`.

**Was gut funktioniert**

- Figur, Outfit und Farben bleiben über alle Ansichten hinweg gleich.
- Seitlich und unten-seitlich laufen sauber.

**Was nachgebessert werden muss**

- Die Grundfigur steht leicht schräg. Dadurch sehen „unten“ und „unten-seitlich“ fast gleich aus, und „oben“ ist ebenfalls leicht gedreht. Nötig ist eine streng frontale und eine streng rückwärtige Ansicht.
- „Oben-seitlich“ dreht sich während des Zyklus weiter zur Seite und wird dabei etwas größer – muss neu erzeugt werden.
- Die Figur ist rund 170 Pixel hoch, geplant waren 48. Diese Detailtiefe entspricht dem Referenzbild, passt aber nicht zu 32×32-Kacheln. Entweder wird das Raster größer (z. B. 64er-Kacheln bei 1280×720 interner Auflösung) oder die Figur wird kleiner und schlichter neu erzeugt.

## 9. Figurengröße

**Übliche Größen im Genre**

| Stil | Kachel | Figur | Figur im Verhältnis |
|---|---|---|---|
| Klassisch (z. B. Stardew Valley, alte Harvest-Moon-Teile) | 16×16 | ca. 16×32 | 2 Kacheln hoch, etwa 1/8 der Bildhöhe |
| Moderne, detailreichere Pixel-Art | 32×32 | ca. 32×48 bis 32×64 | 1,5–2 Kacheln hoch, etwa 1/6 der Bildhöhe |

Faustregel: Die Figur ist rund **2 Kacheln hoch und 1 Kachel breit** und nimmt **10–18 % der Bildhöhe** ein. Im Referenzbild sind es über 50 % – das ist eine Nahaufnahme, keine Spielkamera.

![Größenvergleich](vorschau/figurengroesse-vergleich.png)

**Festlegung (Vorschlag):** 32×32-Kacheln, Bildschirm 640×360, Figur **ca. 64 Pixel hoch** (2 Kacheln). Damit das Anime-Gesicht bei dieser Größe lesbar bleibt, bekommt die Figur einen größeren Kopf (etwa 3,5 Köpfe hoch statt 5 wie im Entwurf) und gröbere, klarere Formen. Für Nahaufnahmen (Figuren-Editor, Dialoge, Fang-Pose) wird die Kamera herangezoomt bzw. ein größeres Porträt gezeigt.

Da die Figur als 3D-Modell dargestellt wird, lässt sich die Größe später ohne Neuzeichnen ändern.

### Erster 64-Pixel-Entwurf

![Figur in 64 Pixeln](vorschau/figur-64px.png)

Zwei Entwürfe in echter Spielgröße (48×64 Pixel), Dateien in `game/assets/character/stil-leitbild/`. Sie sind kindlicher geraten als geplant (etwa 2,5 statt 3,5 Köpfe hoch).

### 80-Pixel-Entwürfe

![Figur in 80 Pixeln](vorschau/figur-80px.png)

Drei Entwürfe in echter Spielgröße (56×80 Pixel), daneben zum Vergleich die 64er-Figur. Dateien in `game/assets/character/stil-leitbild/`.

### Gewählte Figur (80 Pixel)

![Gewählte Figur](vorschau/figur-80px-final.png)

Entwurf A (Blick zum Spieler) mit dem Mund von Entwurf C, von Hand zusammengesetzt: `game/assets/character/stil-leitbild/figur80_final.png`. Sie ist die Vorlage für alle weiteren Ansichten und Teile.
