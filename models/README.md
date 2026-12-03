# 3D-Modelle

Prozedural erzeugte Ausrüstung für das Site-07-Projekt. Jedes Modell entsteht
aus einem Generator-Skript in `tools/`, nicht aus einer Binärdatei – Maße und
Formen lassen sich also jederzeit ändern und neu erzeugen.

```bash
python3 tools/make_respirator.py
```

Das schreibt `respirator.obj` + `.mtl` und rendert die Ansichten daneben.

## Respirator (Vollgesichtsmaske)

| | |
| --- | --- |
| Datei | `respirator.obj` / `respirator.mtl` |
| Dreiecke | 6.752 – unter Roblox' Grenze von 10.000 pro MeshPart |
| Maße | 1,69 × 1,51 × 1,96 Studs |
| Maskenkörper | 1,14 × 1,20 Studs – 91 % der Kopfbreite, 96 % der Kopfhöhe |
| Kapuze | weiß, geschlossen, facettiert; die Maske wird darüber geschnallt |
| Hautprobe | 0 sichtbare Pixel aus 72 Blickwinkeln |
| Ausrichtung | Gesicht nach **−Z**, wie in Roblox |
| Ursprung | auf dem **FaceFrontAttachment** |
| Materialien | 9, getrennt nach Bauteil |

Bauteile: Maskenkörper mit Dichtlippe, ovales Visier mit umlaufendem Rahmen,
Innenmaske, Ausatemventil mit Gitter und Stegen, zwei Bajonettanschlüsse mit
flachen Filterkassetten, Kopfspinne aus sechs Gurten, Schnallen und
Nackenplatte.

### Maße des Zielkopfs

Aus dem Rig ausgelesen (`tools/rbxm_read.py`):

| Eigenschaft | Wert |
| --- | --- |
| `Head.size` | 2 × 1 × 1 Studs, `shape = Block` |
| `SpecialMesh.MeshType` | `Head`, `Scale` 1,25 |
| gerenderte Kopfgröße | abgerundeter Block, ca. **1,25 Studs** Kantenlänge |
| `HatAttachment` | (0, 0,6, 0) – Oberkante |
| `FaceFrontAttachment` | (0, 0, **−0,6**) – das Gesicht zeigt nach −Z |

Darauf ist die Maske ausgelegt. Wer einen anderen Kopf benutzt, ändert
`HEAD` und `SHAPE` oben in `tools/make_respirator.py` und baut neu.

### In Roblox Studio einfügen

1. **Modell → Einfügen → Datei importieren (3D Importer)**, `respirator.obj`
   auswählen.
2. Das Ergebnis ist ein `MeshPart`. Daraus ein Zubehörteil bauen:
   * `Accessory` anlegen, das MeshPart hineinziehen und in **`Handle`**
     umbenennen.
   * Im `Handle` ein `Attachment` anlegen, es **`FaceFrontAttachment`**
     nennen und seine `CFrame` auf **(0, 0, 0)** lassen.
3. Das Accessory in den Charakter ziehen. Roblox legt das Attachment des
   Handles auf das gleichnamige des Kopfes – die Maske sitzt dann von selbst
   richtig, ohne Nachschieben.
4. Visier: die `Transparency` auf etwa 0,55 setzen. Roblox übernimmt den
   Alphawert aus der MTL-Datei nicht.

### Hinweis zum Dateiformat

Alle OBJ-Dateien schreiben jedes Dreieck als `f v/vt/vn`, auch flach
schattierte Netze (die bekommen eine Normale je Dreieck statt je Eckpunkt).
Gemischte Flächenformate in einer Datei lehnt der Roblox-Importer ab.

### Farben – warum das Teil grau ankommt

Ein `MeshPart` hat **genau eine** `Color`. Die Materialien aus der MTL-Datei
übernimmt der Importer nicht, deshalb ist das Teil nach dem Import einfarbig
grau. Zwei Wege:

**Textur (empfohlen, eine einzige MeshPart).** Zum Modell gehört
`respirator_textur.png` – eine Farbtafel, auf der jedes Material ein
einfarbiges Feld hat. Die UV-Koordinaten im OBJ zeigen genau auf diese
Felder.

1. Die PNG über den Asset Manager hochladen (kostenlos), Asset-ID kopieren.
2. Am MeshPart `TextureID` auf `rbxassetid://DEINE_ID` setzen.
3. `Color` auf Weiß stellen, sonst färbt sie die Textur ein.

**Einzelteile.** Im 3D-Importer die Option zum Zusammenfassen der Netze
abschalten. Dann wird aus jedem der 32 Objekte im OBJ ein eigenes MeshPart,
das du über `Color` einzeln einfärben kannst. Mehr Teile, dafür ohne Upload.

### Form der Kapuze

`HOOD_STYLE` oben in `tools/make_respirator.py` schaltet die Bauart um:

| Wert | Dreiecke | Wirkung |
| --- | --- | --- |
| `facetten` | 750 | flach schattierte, leicht unregelmäßige Flächen – lesen sich als Knitterfalten und passen zu Robloxʼ kantigem Stil. **Voreinstellung.** |
| `glatt` | 2.060 | weich schattiert, wirkt eher wie Kunststoff |
| `falten` | 3.392 | glatt plus aufgelegte Wülste; die Falten gehen im weichen Verlauf unter |

Die Unregelmäßigkeit der Facetten kommt aus einem festen Zufallsstartwert,
das Modell ist also bei jedem Bauen identisch.

Einen Nacken- oder Kragenschutz gibt es nicht mehr: die Haube endet knapp
unter dem Kopf. `check_coverage()` rendert den Kopf dafür in Signalfarbe aus
72 Blickwinkeln und zählt, ob noch etwas davon zu sehen ist – aktuell null.

### Als zwei Teile

Neben dem Gesamtmodell liegen Maske und Kapuze einzeln bereit, damit sich
beides in Studio getrennt ausrichten lässt:

| Datei | Dreiecke | Textur |
| --- | --- | --- |
| `respirator_maske.obj` | 4.912 | `respirator_maske_textur.png` |
| `respirator_kapuze.obj` | 750 | `respirator_kapuze_textur.png` |

Beide stehen im selben Koordinatensystem wie das Gesamtmodell. Zusammengesetzt
ergeben sie es wieder. Als Startpunkt in Studio:

```
Kapuze.Position = Head.Position   + ( 0, -0.0300, +0.0400 )
Maske.Position  = Kapuze.Position + ( 0, +0.0095, -0.7956 )
```

Danach die Maske nach Geschmack verschieben. In dieser Stellung steckt sie
0,365 Studs tief in der Kapuze, der Saum legt sich also über den
Maskenrand statt nur davorzustoßen. Geregelt wird das über `MASK_FWD`
in `tools/make_respirator.py`: kleinere Werte schieben die Maske tiefer
hinein.

Die elf Materialien heißen: `gummi`, `gummi_dunkel`, `visier`, `kunststoff`,
`metall`, `filter`, `filter_band`, `innenmaske`, `hoehlung`, `kapuze`,
`kapuze_dunkel`.

`respirator_passprobe.png` zeigt die Maske an einem Vergleichskopf. Der
Vergleichskopf ist nur für diese Probe da und wird **nicht** mit exportiert.

Das `.mtl` überträgt nur die Grundfarben. Für Roblox lohnt es sich, die Teile
nach dem Import einzeln einzufärben oder eine Textur zu backen – besonders das
Visier, das dort über `Transparency` statt über das Material läuft.

### Koordinaten

1,0 = 1 Roblox-Stud, Blickrichtung des Trägers ist **+Z**, oben ist **+Y**,
Ursprung in der Mitte des Maskenkörpers.

## Werkzeuge

* `tools/modelkit.py` – Grundkörper (Superellipsoid, Zylinder, Torus,
  Schalenausschnitt, ovale Scheibe, ovaler Ring, Bogengurt), Transformationen,
  OBJ/MTL-Export.
* `tools/render3d.py` – Software-Renderer: Z-Buffer, perspektivisch korrekte
  Interpolation, Blinn-Phong mit drei Lichtern, Transparenz mit
  Fresnel-Näherung, Überabtastung. Braucht nur numpy und Pillow, kein OpenGL
  und keinen Browser.
