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

**Entscheidung:** Der Spieler gestaltet seine Figur selbst – Körper, Gesicht, Frisur und Kleidung sind frei kombinierbar.

### Stil-Leitbild: Anime

Die Figur soll dem Referenzbild entsprechen: große ausdrucksstarke Augen mit Glanzlichtern, kleine Nase, offenes Lächeln, gerötete Wangen, voluminöses Haar mit langen Strähnen, weiche Schattierung. Diese beiden Entwürfe (aus dem Referenzbild abgeleitet) waren die Stilvorgabe für die Spielfigur:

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

### Umsetzung: 2D-Gliederpuppe

Die Figur besteht aus einzelnen gezeichneten Teilen (Kopf mit Frisur, Hut, Oberkörper, Arme, Beine), die ein Skelett in Godot bewegt.

| Wunsch | Wie die Gliederpuppe ihn erfüllt |
|---|---|
| Frisur, Kleidung, Hut tauschen | Teile werden ausgetauscht; jedes Teil wird nur einmal pro Blickrichtung gezeichnet, nicht pro Animationsbild |
| Körper | Größe und Statur über das Skelett verstellbar |
| Farben | Haut, Haare und Kleidung färbt das Spiel um |
| Nahtlose Übergänge | Bewegungen kommen vom Skelett und werden überblendet |
| Neue Animationen | Einmal erstellen, gilt für alle Outfits |

**So entstehen die Teile:** Ausgangspunkt ist die gewählte Figur. SpriteCook ändert jeweils nur ein Merkmal (Hut weg, andere Frisur, anderes Outfit) und lässt Raster und Position unverändert. Das Skript `tools/puppe_test.py` schneidet daraus die Teile und füllt verdeckte Stellen auf.

**Verworfen:** Bild für Bild gezeichnete Einzelteile (zu viele Bilder) und eine 3D-Figur (niemand im Projekt kann 3D modellieren).

**Einschränkungen**

- Gliederpuppen wirken etwas steifer als Bild für Bild gezeichnete Figuren.
- Jede Blickrichtung braucht einen eigenen Teilesatz. Start mit vorne, seitlich, hinten; Diagonalen später.
- Neue Kleidung muss in die Körperform passen (gleiche Silhouette an Schultern und Hüfte).

## 6. Test der Gliederpuppe

![Gehen in 8 Richtungen](vorschau/gehen-8-richtungen.gif)

Das Hauptaussehen (Karohemd, Zopf, Strohhut) geht in allen acht Richtungen, angeordnet als Kompass: oben läuft die Figur von der Kamera weg, unten auf sie zu. Gezeichnet sind fünf Ansichten (unten, unten-links, seitlich, oben-links, oben); unten-rechts, oben-rechts und die zweite Seite sind Spiegelungen. Geh-Zyklus mit 8 Bildern. Die Vorschau stammt aus dem Skript, noch nicht aus Godot.

Vergleich mit getauschter Frisur ohne Hut: [gliederpuppe-gehen.gif](vorschau/gliederpuppe-gehen.gif)

- Quellbilder je Ansicht: `game/assets/character/puppe/quelle/`
- Einzelteile je Ansicht: `game/assets/character/puppe/teile/`
- Skript: `tools/puppe_test.py`

**Stand**

- Unten, unten-links, oben-links und oben: gemeinsame Geh-Logik aus Gelenken, Beine bewegen sich in die Tiefe, Fuß hebt sich beim Vorschwingen, Arme gegengleich.
- Seitlich: drehbare Gelenke an Schulter, Hüfte und Knie.
- Hut: Schattenfläche unter der Krempe; Haare oberhalb der Hutkante werden ausgeblendet, auch in der Bewegung.

**Kosten pro neuem Outfit:** ein Bild je gezeichneter Ansicht, für die Seite zusätzlich eine armlose Fassung – 6 Bilder, rund 72 Credits. Eine neue Frisur oder ein Hut: 5 Bilder, rund 60 Credits. Neue Animationen kosten keine Credits.

**Noch offen**

- Die Latzhose gibt es noch nicht für die Ansichten unten und oben-links (rund 24 Credits).
- Weitere Animationen (stehen, rennen, Werkzeuge).
- Feld, Hof und Spielwelt in Godot.

### Die Figur in Godot

![Bildschirmfoto aus Godot](vorschau/godot-test.png)

Das Godot-Projekt liegt in `game/`. Die Testszene zeigt eine Wiese mit Teich, auf der die Figur in 8 Richtungen läuft; die Kamera folgt ihr. Die Effekte der Szene sind in [Dokument 03](03-technik-und-fahrplan.md) beschrieben.

- **Steuerung:** Pfeiltasten oder WASD gehen, F wechselt die Frisur, H setzt den Hut auf und ab, T lässt die Zeit schneller laufen, R schaltet den Regen ein und aus, 1 bis 4 wählen Sense, Spaten, Saatgut und Gießkanne, mit gehaltener Leertaste wird das Gewählte benutzt, E erntet.
- **Aufbau:** Die Figur besteht aus übereinanderliegenden Ebenen – Körper (Outfit), Werkzeug, Hände und Kopf (Frisur, wahlweise mit Hut). Jede Ebene ist ein Spritesheet mit gleichem Raster: 8 Zeilen für die Richtungen, Spalte 0 für die Ruhepose, danach je 8 Spalten für Gehen, Mähen im Gehen und Mähen im Stand. Outfit, Frisur und Hut werden durch Austausch der Textur gewechselt.
- **Spritesheets:** `game/assets/character/puppe/sheets/`, erzeugt von `tools/puppe_test.py`. Wer Teile oder Bewegung ändert, führt das Skript neu aus.
- **Geprüft:** Das Projekt wurde mit Godot 4.3 gestartet und in allen 8 Richtungen automatisch durchgelaufen (`tools/godot_bildschirmfoto_test.gd`). Tastatureingaben selbst konnten dabei nicht getestet werden.

**Werkzeuge – die Sense:** Die Animation folgt dem echten Mähen. Die linke Hand hält den oberen Griff am Stielende, die rechte den unteren Griff; das Blatt liegt flach am Boden und zeigt nach links. Der Schnitt ist ein weiter Bogen von rechts nach links um den Körper, der Oberkörper dreht mit; danach wird die Sense leicht angehoben nach rechts zurückgeführt. Geschnitten wird nur im Schwung nach links, genau dort, wo das Blatt liegt.

Technisch rechnet das Puppen-Skript (`tools/puppe_test.py`) mit einem einfachen Raummodell: Hände, Stiel und Blatt werden um die Körperachse gedreht und schräg von oben ins Bild gesetzt. Daraus ergeben sich für jede der 8 Richtungen die richtige Verkürzung und die Überdeckung – das Skript entscheidet pro Bild, was hinter und was vor dem Körper liegt. Die Unterarme werden so gedreht, dass die Handschuhe an den Griffen liegen. Im Spiel sind das vier zusätzliche Ebenen (Werkzeug und Hände, je hinten und vorn) im selben Raster wie Körper und Kopf; die Lage des Blatts je Bild steht in `game/data/sense.json`. Das Sensenblatt und der Stiel werden dabei gezeichnet statt aus der gemalten Sense übernommen; die gemalte Grafik bleibt für Inventar und Anzeige.

**Werkzeuge – der Spaten:** Umgraben in vier Phasen: ansetzen, mit dem Fuß eintreten, den Stiel nach hinten hebeln, die Scholle anheben und zur Seite wenden. Die rechte Hand hält den Quergriff oben, die linke führt den Stiel. Was vom Blatt im Boden steckt, wird nicht gezeichnet. Der Spaten nutzt dieselben Ebenen und dieselbe Technik wie die Sense; im Spiel wählt man mit 1 die Sense und mit 2 den Spaten.

**Säen und Gießen:** Hier arbeitet nur die rechte Hand, die linke hängt ruhig. Beim Säen greift die Hand nach vorn und unten, Körner rieseln heraus. Die Gießkanne ist eine gemalte Grafik, die an der Hand hängt und zum Gießen geneigt wird; der Wasserstrahl wird dazu gezeichnet.

**Beete:** Der Boden ist in Felder von 32 Pixeln eingeteilt. Eine kleine Karte merkt sich, welche Felder umgegraben sind; ein Shader malt dort Erde mit Schollen und lässt die Kanten unregelmäßig auslaufen, sodass kein Kästchenmuster entsteht. Beim Umgraben verschwinden die Pflanzen auf dem Feld.

**Am PC starten:** Godot 4.3 oder neuer installieren, das Repository herunterladen, in Godot „Importieren“ wählen und `game/project.godot` öffnen, dann F5 drücken.

### Plan für 8 Richtungen (Stand der Überlegung, noch nicht umgesetzt)

**Befund**

- Die gewählte Figur steht nicht frontal, sondern schaut schräg nach links unten. Die bisherige „Vorderansicht“ ist in Wahrheit die Diagonale unten-links.
- Für die Geh-Animation wurden Beine gespiegelt. Bei einer schräg stehenden Figur zeigen die Stiefel dadurch abwechselnd nach links und rechts – daher das Schlackern der Füße.
- Gezeichnete Schrittstellungen kosten Credits pro Outfit, pro Ansicht und pro Animation. Das wächst zu schnell. Gelenke (wie in der Seitenansicht) kosten pro Animation nichts.

**Grundsatz ab jetzt:** Bewegung kommt in allen Ansichten aus Gelenken im Skript. SpriteCook liefert pro Ansicht nur noch die Standbilder für die Teile. Erst im Skript ausprobieren, dann erst Credits ausgeben; pro neuer Ansicht zuerst ein einzelnes Testbild.

**Die fünf gezeichneten Ansichten** (die drei linken Richtungen entstehen durch Spiegeln)

| Richtung | Stand | Noch nötig |
|---|---|---|
| Unten (streng frontal) | fehlt | Grundfassung, Zopf, Hut |
| Unten-links | vorhanden (bisher „vorne“); unten-rechts ist ihre Spiegelung | nichts |
| Rechts | vorhanden, Bewegung gut | nichts |
| Oben-rechts | fehlt | Grundfassung, Zopf, Hut |
| Oben | vorhanden | nichts, sofern sie gerade genug steht |

**Schritt 1 ist umgesetzt** (ohne Credits): Die Diagonale unten-rechts läuft über Gelenke an Hüfte, Knie und Schulter, ohne Spiegelung der Beine. Der Fehler an den Stiefelspitzen (ein Zacken aus dem Auffüllen verdeckter Stellen) ist behoben. Die Vorschau oben zeigt: unten-rechts, rechts, oben, links, unten-links. Die Rückansicht nutzt noch die gezeichneten Schrittstellungen.

**Schritt 2 ist umgesetzt** (36 Credits): Die streng frontale Ansicht „unten“ gibt es mit Bob, Zopf und Hut im Karohemd. Sie läuft über Gelenke ohne seitlichen Ausschlag: Das vordere Bein rückt tiefer ins Bild, das hintere höher, beim Vorschwingen hebt sich der Fuß. Rückmeldung zur Diagonale: Sie wirkt wie Seitwärtslaufen und muss noch überarbeitet werden.

**Feinschliff Diagonale und Rückansicht** (ohne Credits): Beide nutzen jetzt dieselbe Geh-Logik wie die Frontalansicht. Die Beine bewegen sich in die Tiefe statt zur Seite; in der Diagonale kommt ein kleiner Versatz in Laufrichtung dazu, in der Rückansicht rückt das vordere Bein nach oben. Die gespiegelten, gezeichneten Schrittstellungen werden nicht mehr verwendet.

**Schritte und Kosten**

1. Ohne Credits: bisherige „Vorderansicht“ als Diagonale einordnen und ihre Geh-Animation auf Gelenke umbauen (Knie, Hüfte, Arme), ohne Spiegelung. Fehler an den Stiefelspitzen beheben.
2. Rund 36–48 Credits: streng frontale Ansicht.
3. Rund 36–48 Credits: Ansicht oben-rechts.
4. Ohne Credits: Geh-Animation für alle acht Richtungen aus Gelenken.

Zusammen rund 70–100 Credits für das Hauptaussehen (Karohemd, Zopf, Hut). Die Latzhose für die zwei neuen Ansichten käme mit rund 24 Credits dazu.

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

**Festlegung:** 32×32-Kacheln, Bildschirm 640×360, Figur **80 Pixel hoch** (2,5 Kacheln, siehe gewählte Figur unten). Der erste Vorschlag waren 64 Pixel: Damit das Anime-Gesicht bei dieser Größe lesbar bleibt, bekommt die Figur einen größeren Kopf (etwa 3,5 Köpfe hoch statt 5 wie im Entwurf) und gröbere, klarere Formen. Für Nahaufnahmen (Figuren-Editor, Dialoge, Fang-Pose) wird die Kamera herangezoomt bzw. ein größeres Porträt gezeigt.

### Erster 64-Pixel-Entwurf

![Figur in 64 Pixeln](vorschau/figur-64px.png)

Zwei Entwürfe in echter Spielgröße (48×64 Pixel), Dateien in `game/assets/character/stil-leitbild/`. Sie sind kindlicher geraten als geplant (etwa 2,5 statt 3,5 Köpfe hoch).

### 80-Pixel-Entwürfe

![Figur in 80 Pixeln](vorschau/figur-80px.png)

Drei Entwürfe in echter Spielgröße (56×80 Pixel), daneben zum Vergleich die 64er-Figur. Dateien in `game/assets/character/stil-leitbild/`.

### Gewählte Figur (80 Pixel)

![Gewählte Figur](vorschau/figur-80px-final.png)

Entwurf A (Blick zum Spieler) mit dem Mund von Entwurf C, von Hand zusammengesetzt: `game/assets/character/stil-leitbild/figur80_final.png`. Sie ist die Vorlage für alle weiteren Ansichten und Teile.
