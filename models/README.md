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
| Dreiecke | 7.564 – unter Roblox' Grenze von 10.000 pro MeshPart |
| Maße | 1,90 × 1,55 × 1,66 Studs (mit Filtern und Kopfspinne) |
| Maskenkörper | 1,24 Studs breit – passt auf den abgerundeten Roblox-Kopf (ca. 1,34 breit) |
| Materialien | 9, getrennt nach Bauteil |

Bauteile: Maskenkörper mit Dichtlippe, ovales Visier mit umlaufendem Rahmen,
Innenmaske, Ausatemventil mit Gitter und Stegen, zwei Bajonettanschlüsse mit
flachen Filterkassetten, Kopfspinne aus sechs Gurten, Schnallen und
Nackenplatte.

### In Roblox Studio einfügen

1. **Modell → Einfügen → Datei importieren (3D Importer)**, `respirator.obj`
   auswählen.
2. Im Importer prüfen, dass die Dreieckszahl akzeptiert wird, dann einfügen.
3. Das Ergebnis ist ein `MeshPart`. Für ein Zubehörteil ein `Accessory`
   anlegen, das MeshPart als `Handle` hineinlegen und ein `Attachment` namens
   `FaceFrontAttachment` setzen.
4. Position feinjustieren: die Maske ist so gebaut, dass ihr Mittelpunkt auf
   Höhe der Augen liegt und die Vorderseite bei z ≈ +0,5 Studs sitzt.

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
