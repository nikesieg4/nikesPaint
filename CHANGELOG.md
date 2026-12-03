# Änderungen

## 1.5.1
- Neu: `roblox/TeamWaehler.server.lua` und `.client.lua`. Knopf unten
  links zum Testen: Team wählen, sofort als dieses Team respawnen. Die
  Oberfläche baut sich im Code auf, die Teamliste kommt vom Server
- Zugriff nur in Studio, für den Besitzer des Places und für eingetragene
  UserIds; dazu eine Abklingzeit von einer Sekunde je Spieler

## 1.5.0
- Neu: `roblox/TeamUniformen.server.lua`. Legt die Teams Executive,
  Medical, Laboratory und Containment an und kleidet Spieler beim
  Spawnen und beim Teamwechsel ein; Laboratory bekommt den Respirator
  auf den Kopf
- Zubehör wahlweise als Accessory oder als von Hand ausgerichtetes
  Model, das über einen unsichtbaren `Kopfbezug` mit dem gemessenen
  Versatz an den Kopf geschweißt wird

## 1.4.2
- Behoben: Roblox Studio verweigerte den Import. Der OBJ-Export schrieb
  zwei verschiedene Flächenformate in dieselbe Datei – `f a/vt/vn` für
  glatt schattierte Netze, `f a b c` für flach schattierte. Flache Netze
  bekamen außerdem gar keine Normalen und keine UV-Verweise, die Kapuze
  wäre also auch ohne Textur geblieben
- Flache Netze schreiben jetzt eine Normale je Dreieck, glatte eine je
  Eckpunkt, beide im selben Format. Getrennte Zähler für v, vt und vn

## 1.4.1
- Maske steckt jetzt 0,365 statt 0,045 Studs in der Kapuze, der Saum legt
  sich also über den Maskenrand. Gesamttiefe dadurch 1,96 statt 2,28 Studs

## 1.4.0
- Kapuze überarbeitet: Nacken- und Kragenschutz entfernt, Silhouette statt
  Kugelform (flacherer Scheitel, ausgestellter Hinterkopf, Schirm mit
  harter Kante um die Gesichtsöffnung)
- Facettierte Bauart ist jetzt Voreinstellung, mit leicht unregelmäßigen
  Flächen – die lesen sich als Knitterfalten. 750 statt 2.060 Dreiecke
- `HOOD_STYLE` schaltet zwischen `facetten`, `glatt` und `falten`
- `check_coverage()` prüft automatisch, ob vom Kopf noch etwas zu sehen
  ist: Signalfarbe, 72 Blickwinkel, Pixelzählung. Ergebnis null
- Maske überlappt die Kapuze jetzt um 0,045 statt 0,005 Studs

## 1.3.4
- Respirator zusätzlich als zwei Teile: `respirator_maske.obj` und
  `respirator_kapuze.obj`, jeweils mit eigener Farbtafel, zum getrennten
  Ausrichten in Studio
- Behoben: Die Maske schwebte 0,048 Studs vor der Kapuze statt aufzuliegen

## 1.3.3
- Respirator: weiße Schutzkapuze ergänzt, Maske wird darüber geschnallt
- Kopfspinne entfällt mit Kapuze (wäre darunter unsichtbar), dadurch
  Überstand hinter dem Kopf von 0,445 auf 0,230 Studs
- Neu: Farbtafel. `write_obj` legt eine PNG mit einem einfarbigen Feld je
  Material an und schreibt passende UV-Koordinaten – damit lässt sich das
  Modell in Roblox mit einer einzigen MeshPart farbig darstellen
- Neu: `punch_hole` in modelkit, `rbxm_read.py` liest Rig-Maße aus

## 1.3.2
- Respirator auf den echten Rig ausgemessen: Kopf ist ein abgerundeter
  Block von 1,25 Studs. Die Maske war 117 % der Kopfhöhe und ist jetzt
  96 %, bei 91 % der Kopfbreite
- Behoben: Das Modell zeigte nach +Z, in Roblox zeigt das Gesicht nach
  −Z. Es war also um 180 Grad verdreht
- Ursprung liegt jetzt auf dem FaceFrontAttachment, damit das Accessory
  ohne Nachschieben sitzt
- Kopfspinne reicht jetzt bis hinter den Kopf statt mittendrin zu enden
- Neu: `tools/rbxm_read.py` liest Roblox-Modelldateien (.rbxm) und gibt
  Klassen, Instanzen und Eigenschaften aus – damit wurden die Maße
  ermittelt

## 1.3.1
- Behoben: Die Flächen fast aller Grundkörper waren falsch herum gewickelt,
  die Normalen zeigten nach innen. In Studio und Blender führte das zu
  schwarzen oder verschwindenden Flächen. Der eigene Renderer hatte es
  kaschiert, weil er Normalen zur Kamera dreht.
- `write_obj` prüft jetzt jedes geschlossene Netz über sein signiertes
  Volumen und dreht es notfalls, bevor es exportiert wird
- Respirator: Ausatemventil und Filterkassetten verkleinert, Filter näher
  an die Maske gerückt (Gesamtbreite 1,90 -> 1,69 Studs)

## 1.3.0
- Neu: prozedurale 3D-Modelle. `tools/modelkit.py` baut Netze aus
  Grundkörpern und schreibt OBJ/MTL, `tools/render3d.py` rendert sie mit
  einem eigenen Z-Buffer-Rasterizer (nur numpy und Pillow)
- Erstes Modell: Vollgesichtsmaske `models/respirator.obj` mit 7.564
  Dreiecken, importfertig für Roblox Studio

## 1.2.0
- Aufnäher des Scientific Department auf allen vier Uniformen; bei den
  Schutzanzügen zusätzlich auf dem Rücken
- Neue Vorlagen-Operation `pix` zeichnet Aufnäher aus indizierten
  Pixeldaten – ohne Nachladen, komplett offline
- `tools/make_logo_patch.py` wandelt ein beliebiges Bild in so einen
  Aufnäher um (runder Zuschnitt, Rand, zwei Größen)
- Entfernt: die erfundenen CORVANE-Markenzeichen (Revers-Anstecker,
  Rundplakette, rot/weiße Ärmelstreifen), die Zonenmarken A–D und der
  Dienstausweis – die Uniformen sind ansonsten kennzeichnungsfrei

## 1.1.0
- Acht neue Vorlagen nach dem Zonenmodell des CORVANE-Personalhandbuchs
  (Site 07): Service Dress, Gown, Full Body Suit und Pressure Suit –
  jeweils als Shirt und als passende Hose, nach Fotoreferenzen gezeichnet
- Vorlagen können jetzt Polygone, Linien, Ringe, Nähte, Streifenreihen,
  Farbverläufe und Kantenschattierung zeichnen (vorher nur Rechteck,
  Ellipse und Streifen) – dadurch Revers, Reißverschlüsse, Gebläseeinheit,
  Faltenwurf und Stoffglanz
- Vorlagen sind nach Gruppen sortiert
- Behoben: Bei Zoom ab 400 % ließ sich die Zeichenfläche nicht nach unten
  scrollen, weil die Layout-Zeile mit dem Canvas mitwuchs

## 1.0.0
- Pixel-Editor im Browser für klassische Roblox-Kleidung (Shirt, Hose, T-Shirt)
- UV-Flächen exakt nach der offiziellen Roblox-Vorlage, inklusive R15-Grenzlinien
- Werkzeuge: Stift, Radierer, Füllen, Linie, Rechteck, Ellipse, Pipette, Schieben
- Ebenen mit Deckkraft, Sichtbarkeit und Miniaturbildern
- Symmetriemodus, der links/rechts korrekt über die UV-Flächen spiegelt
- 3D-Vorschau des R6-Avatars mit Drehung und Gegenstück (Shirt + Hose)
- 13 fertige Start-Designs (Hoodie, Anzug, Jeans, Jogginghose, …)
- Classic Shirt / Pants / T-Shirt per Roblox-Asset-ID oder Katalog-Link laden
- PNG-Sticker hochladen, frei platzieren, drehen, skalieren und aufkleben
- Konsolenwerkzeug mit `update` (git), Export, Import und Systemcheck
