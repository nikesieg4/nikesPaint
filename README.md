# nikesPaint

Ein Pixel-Editor für klassische **Roblox-Skins** (Classic Shirt, Classic Pants,
Classic T-Shirt), den du komplett über die Konsole bedienst und aktualisierst.
Gebaut für Kali Linux, läuft aber auf jedem Linux mit Python 3.9+.

Der Editor selbst öffnet sich im Browser – dadurch braucht er kein X11-Toolkit,
funktioniert auch über SSH und bleibt mit der reinen Python-Standardbibliothek
auskommend. **Keine Pip-Pakete, kein Pillow, kein Node.**

```
nikespaint neu mein-hoodie --typ shirt
nikespaint start
```

---

## Installation (Kali Linux)

```bash
git clone <DEIN-REPO-URL> ~/nikesPaint
```

```bash
cd ~/nikesPaint && ./install.sh
```

Das Skript prüft Python, legt den Starter `~/.local/bin/nikespaint` an und
führt einen Systemcheck aus. Falls `nikespaint` danach nicht gefunden wird:

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc && source ~/.zshrc
```

Deinstallieren: `./install.sh --uninstall` (deine Skins bleiben erhalten).

---

## Aktualisieren

Das war die Hauptanforderung – ein Update ist genau ein Befehl:

```bash
nikespaint update
```

Der Befehl holt die Änderungen per `git`, zeigt dir die neuen Commits und macht
einen Fast-Forward. Vorher nur nachsehen, ohne zu installieren:

```bash
nikespaint update --check
```

Lokale, nicht committete Änderungen werden **nicht** überschrieben – in dem Fall
bricht das Update ab und sagt dir, was zu tun ist.

---

## Konsolenbefehle

| Befehl | Beschreibung |
| --- | --- |
| `nikespaint start` | Editor im Browser öffnen (`--port`, `--no-browser`, `--auto-port`) |
| `nikespaint neu <name> --typ shirt\|pants\|tshirt` | Neuen, leeren Skin anlegen |
| `nikespaint liste` | Alle Skins mit Typ, Größe, Ebenen und Datum |
| `nikespaint info <name>` | Details inklusive Ebenenliste |
| `nikespaint roblox <id>` | Classic Shirt/Pants/T-Shirt per Asset-ID laden |
| `nikespaint import <datei.png>` | Vorhandenes PNG als Skin einlesen |
| `nikespaint sticker add <datei.png>` | PNG als Sticker ablegen |
| `nikespaint sticker liste` | Alle Sticker anzeigen |
| `nikespaint export <name> [ziel]` | Upload-fertiges PNG herauskopieren |
| `nikespaint umbenennen <alt> <neu>` | Skin umbenennen |
| `nikespaint loeschen <name>` | Skin löschen |
| `nikespaint vorlagen [--regions]` | Vorlagentypen, UV-Koordinaten, fertige Designs |
| `nikespaint update` | Programm aktualisieren |
| `nikespaint doctor` | Installation prüfen |

Englische Aliase gehen auch (`new`, `list`, `delete`, `rename`, `templates`, …).

Beispiel für einen kompletten Durchlauf:

```bash
nikespaint neu street-hoodie --typ shirt && nikespaint start
```

```bash
nikespaint export street-hoodie ~/Bilder/street-hoodie.png
```

---

## Classic-Kleidung per Asset-ID laden

Du kannst jedes **öffentliche** Classic Shirt, Classic Pants oder Classic
T-Shirt als Ausgangsvorlage in den Editor holen – im Editor über den Knopf
**⬇ Roblox-ID**, oder in der Konsole:

```bash
nikespaint roblox 607785314 --name mein-remix
```

Erlaubt sind die Asset-ID, ein Katalog-Link
(`https://www.roblox.com/catalog/607785314/...`) oder `rbxassetid://…`.
nikesPaint löst dabei automatisch auf:

1. Das Kleidungs-Asset wird von `assetdelivery.roblox.com` geholt.
2. Darin steht die eigentliche Textur-ID (`ShirtTemplate` / `PantsTemplate`).
3. Die Textur wird entpackt, geprüft und als bearbeitbare Ebene angelegt.

Der Typ (Shirt/Hose/T-Shirt) wird aus dem Asset erkannt; mit `--typ` kannst du
ihn erzwingen. Nicht öffentliche, gelöschte oder moderierte Assets gibt Roblox
nicht heraus – dann kommt eine klare Fehlermeldung statt eines leeren Bildes.
Sehr alte Roblox-eigene T-Shirts aus den Anfangsjahren sind oft gesperrt.

> **Urheberrecht:** Fremde Kleidung gehört ihren Urheber:innen. Lade dir fremde
> Designs zum Ansehen und Lernen, aber lade nichts wieder hoch, was dir nicht
> gehört oder wofür du keine Erlaubnis hast.

---

## Sticker

Eigene PNGs (Logos, Pixelart, Schriftzüge) lassen sich als Sticker auf die
Kleidung kleben:

* Im Editor rechts bei **Sticker** auf **＋** klicken oder die Dateien einfach
  in das Feld ziehen. Mehrere Dateien auf einmal gehen auch.
* Aus der Konsole: `nikespaint sticker add ~/Bilder/logo.png`
* Beim Roblox-Import kannst du die geladene Textur direkt als Sticker ablegen.

Ein Klick auf den Sticker legt ihn auf die Zeichenfläche. Dort kannst du ihn

* mit der Maus **verschieben**,
* an der blauen Ecke **skalieren** (oder über den Regler „Größe“),
* **drehen** und in der **Deckkraft** regeln,
* **spiegeln** (⇄) und zwischen harten Pixelkanten und weicher Skalierung (◌)
  wechseln,
* mit den Pfeiltasten pixelweise schubsen (mit `Shift` in 10er-Schritten).

**⏎** klebt ihn auf die aktive Ebene, **Esc** verwirft ihn. Ist links
„Nur innerhalb der Fläche“ aktiv **und** rechts eine UV-Fläche ausgewählt, wird
der Sticker sauber an deren Rand abgeschnitten – so läuft ein Brustlogo nicht
versehentlich auf den Rücken.

---

## Was der Editor kann

* **Werkzeuge:** Stift, Radierer, Füllen, Linie, Rechteck, Ellipse, Pipette,
  Schieben – alle pixelgenau, mit Größe 1–32 und einstellbarer Deckkraft.
* **Ebenen** mit Sichtbarkeit, Deckkraft, Miniaturbild und Umbenennen
  (Doppelklick auf den Namen).
* **UV-Overlay:** Alle 18 Flächen der Roblox-Vorlage sind eingezeichnet und
  beschriftet. Doppelklick auf dem Bild wählt eine Fläche aus.
* **„Nur innerhalb der Fläche“** verhindert, dass ein Strich über den Rand einer
  Fläche hinausläuft – der häufigste Anfängerfehler bei Roblox-Kleidung.
* **Symmetrie** spiegelt deine Striche korrekt über die UV-Flächen hinweg:
  rechter Arm ↔ linker Arm, dabei werden auch die Seitenflächen richtig
  getauscht (R↔L), nicht nur die Bildkoordinaten.
* **R15-Grenzlinien** aus der Originalvorlage lassen sich einblenden (Höhe von
  Handschuhen bzw. Schuhen).
* **3D-Vorschau** eines R6-Avatars, frei drehbar (ziehen oder ⟳). Über
  „Gegenstück“ lässt sich ein gespeichertes Shirt zur Hose dazuladen, damit du
  das komplette Outfit siehst.
* **21 fertige Designs** als Startpunkt, in zwei Gruppen:
  * *Basis* – Hoodie, Anzug, Lederjacke, Trikot, Streifenpulli, T-Shirt mit
    Haut, Jeans, Jogginghose, Shorts, Anzughose, Badge, Rahmen, Einfarbig.
  * *CORVANE R&D · Site 07* – die vier Schutzstufen des Zonenmodells,
    jeweils als Shirt **und** passende Hose (siehe unten).
* **Klassische Roblox-Farbpalette** plus freie Hex-Eingabe inklusive Alphakanal
  (`#rrggbbaa`).

### Tastenkürzel

| Taste | Funktion | Taste | Funktion |
| --- | --- | --- | --- |
| `B` | Stift | `E` | Radierer |
| `F` | Füllen | `L` | Linie |
| `R` | Rechteck | `O` | Ellipse |
| `P` / `Alt` | Pipette | `Leertaste` | Bild schieben |
| `[` `]` | Pinselgröße | `X` | letzte Farbe |
| `M` | Symmetrie | `G` | Raster |
| `U` | UV-Flächen | `0` | einpassen |
| `Shift` | gerade Linie / Quadrat | `Strg`+Rad | Zoom |
| `Alt`+Rad | Pinselgröße | `Doppelklick` | Fläche wählen |
| `Strg+S` | speichern | `Strg+E` | PNG exportieren |
| `Strg+Z` | rückgängig | `Strg+Y` | wiederholen |
| `⏎` | Sticker übernehmen | `Esc` | Sticker verwerfen |

---

## CORVANE-Dienstkleidung (Zone A–D)

Nach dem Zonenmodell des Personalhandbuchs gibt es vier Stufen. Jede liegt als
Shirt und als passende Hose bereit – im Editor unter **Vorlagen → CORVANE R&D ·
Site 07**. Über „Gegenstück" in der Vorschau siehst du das komplette Outfit.

| Zone | Containment | Vorlage | Merkmale |
| --- | --- | --- | --- |
| A | keine | **Service Dress** | Kerbrevers, Hemd mit gestreifter Krawatte, Brust- und Pattentaschen, Anstecker am Revers, Gürtel mit Schlaufen, schwarze Schnürschuhe |
| B | CL-2 | **Gown** | Isolationskittel, hinten offen mit Bindebändern und Schleife, Kasack darunter sichtbar, Strickbündchen, blaue Nitrilhandschuhe, Überschuhe |
| C | CL-3 | **Full Body Suit** | abgedeckter Frontzipper, Gebläseeinheit mit Filtern und Faltenschlauch am Rücken, Haube auf den Schultern, gelbes Klebeband über den Handschuhbünden |
| D | CL-4 | **Pressure Suit** | diagonaler Einstiegsreißverschluss, Rundplakette, Größenkennung, Luftkupplung am Rücken, Spannringe mit gelben Handschuhen, Stiefel |

Als einzige Kennzeichnung trägt jedes Teil den **Aufnäher des Scientific
Department** – klein am Revers beim Anzug, als runder Aufnäher auf der Brust
beim Kittel und den Schutzanzügen, bei den beiden Anzügen zusätzlich auf dem
Rücken. Die Brust bleibt sonst frei für eigene Abzeichen.

Der Aufnäher steckt als indizierte Pixeldaten in `nikespaint/logo.py` und wird
mit der Vorlagen-Operation `pix` gezeichnet – nichts wird nachgeladen, alles
funktioniert offline. Ein eigenes Logo setzt du so ein:

```bash
python3 tools/make_logo_patch.py ~/Bilder/mein-logo.png science
```

Zeichnerische Grundlage für die beiden Schutzanzüge waren Fotos echter
Ausrüstung von Wikimedia Commons: ein Überdruckanzug aus einem BSL-4-Labor
(diagonaler Reißverschluss, Spannringe mit Handschuhen) und ein Vollschutzanzug
mit Gebläsefilter (gelbes Klebeband über blauen Handschuhen).

Die acht fertigen PNGs als Ordnerpaket erzeugst du im Editor (Vorlage wählen,
speichern) und dann je Teil mit `nikespaint export`.

---

## Die Roblox-Maße

Alle Koordinaten stammen aus der offiziellen Vorlagendatei
`Classic-Clothing-Templates.zip` von Roblox und wurden pixelgenau ausgemessen.

| Typ | Größe | Inhalt |
| --- | --- | --- |
| Classic Shirt | 585 × 559 | Torso + beide Arme (18 Flächen) |
| Classic Pants | 585 × 559 | Hüfte + beide Beine (18 Flächen) |
| Classic T-Shirt | 512 × 512 | Quadratisches Decal auf der Brust |

Ein Stud entspricht genau 64 Pixeln. Daraus ergeben sich die Flächengrößen:

| Form | Pixel | Verwendung |
| --- | --- | --- |
| großes Quadrat | 128 × 128 | `FRONT`, `BACK` des Torsos |
| hohes Rechteck | 64 × 128 | Seiten von Torso, Armen und Beinen |
| breites Rechteck | 128 × 64 | `UP`, `DOWN` des Torsos |
| kleines Quadrat | 64 × 64 | Ober- und Unterseite von Armen/Beinen |

Die genauen Positionen zeigt:

```bash
nikespaint vorlagen --regions
```

Leere Vorlagen-PNGs zum Mitnehmen (z. B. für GIMP oder Krita) liegen in
`templates/` und lassen sich herauskopieren:

```bash
nikespaint vorlagen --export ~/Bilder
```

---

## Zu Roblox hochladen

1. Im Editor speichern (`Strg+S`), dann exportieren:

```bash
nikespaint export mein-hoodie ~/Bilder/mein-hoodie.png
```

2. Auf [create.roblox.com](https://create.roblox.com/) anmelden.
3. **Creations → Development Items → Classic Shirts / Classic Pants / T-Shirts**
4. PNG hochladen, Namen vergeben, Upload-Gebühr in Robux bestätigen.
5. Nach der Moderation liegt das Teil in deinem Inventar.

Zum Testen vorher in Roblox Studio einen `Shirt`/`Pants`-Eintrag im Avatar
anlegen und die lokale Datei als Textur setzen.

---

## Wo liegt was

```
~/.nikespaint/skins/<name>/skin.json    Ebenen und Metadaten
~/.nikespaint/skins/<name>/export.png   flache, upload-fertige Datei
~/.nikespaint/stickers/*.png            deine Sticker
```

Mit `NIKESPAINT_HOME=/anderer/pfad` lässt sich die Ablage verschieben – praktisch
für einen verschlüsselten Datenträger oder einen USB-Stick.

Der Server lauscht nur auf `127.0.0.1` und verlangt bei jedem API-Zugriff ein
beim Start erzeugtes Zufalls-Token, damit keine fremde Webseite im Browser an
deine Skins kommt. Nur wenn du bewusst `--host 0.0.0.0` setzt, ist er im
Netzwerk erreichbar.

---

## Aufbau des Projekts

```
nikespaint/
  cli.py            Konsolenbefehle
  server.py         lokaler HTTP-Server und JSON-API
  storage.py        Skins und Sticker auf der Platte
  templates.py      UV-Flächen der Roblox-Vorlagen
  presets.py        fertige Designs und Farbpalette
  roblox.py         Asset-ID-Auflösung und Download
  pngtools.py       PNG-Encoder/Decoder (nur Standardbibliothek)
  web/
    index.html      Oberfläche
    style.css       Gestaltung
    paint.js        Mal-Engine, Ebenen, Historie
    preview3d.js    axonometrische 3D-Vorschau
    app.js          Bedienlogik
tools/
  generate_templates.py   erzeugt die leeren Vorlagen-PNGs
templates/          leere Vorlagen zum Mitnehmen
```

## Quellen

* [Roblox – Classic clothing](https://create.roblox.com/docs/art/classic-clothing)
  (Vorlagendatei und Tabelle der Flächengrößen)
* [Roblox – Classic clothing hochladen](https://create.roblox.com/docs/art/upload-classic-clothing)
