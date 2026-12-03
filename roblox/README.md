# Roblox-Skripte

## TeamUniformen

Legt vier Teams an und kleidet jeden Spieler beim Spawnen und beim
Teamwechsel ein. Laboratory bekommt zusätzlich den Respirator auf den Kopf.

| Team | Farbe (BrickColor) | Zubehör |
| --- | --- | --- |
| Executive | Reddish brown | – |
| Medical | Bright blue | – |
| Laboratory | White | Respirator |
| Containment | New Yeller | – |

Zwei Teams dürfen in Roblox nicht dieselbe `TeamColor` haben – die vier
hier sind verschieden, das passt.

### 1. Skript einsetzen

`TeamUniformen.server.lua` als **Script** in **ServerScriptService** ablegen
(Name egal, `RunContext` auf `Legacy` lassen).

### 2. Kleidungs-IDs eintragen

Oben im Skript steht pro Team ein Block:

```lua
{
    name = "Laboratory",
    farbe = BrickColor.new("White"),
    shirt = 0,   -- hier die Bild-ID
    pants = 0,
    ...
}
```

Dort gehören die **Bild-IDs** hinein, nicht die Katalog-IDs. Die bekommst du
kostenlos: PNG über den Asset Manager importieren, Rechtsklick auf das Bild,
**Copy Asset ID**. Nur die Zahl eintragen, das `rbxassetid://` setzt das
Skript selbst davor.

Steht eine ID auf `0`, lässt das Skript das Kleidungsstück weg.

### 3. Respirator bereitstellen

In **ReplicatedStorage** einen Ordner **`Uniformen`** anlegen und darin das
Zubehör unter dem Namen **`Respirator`** ablegen. Zwei Wege:

**Als Accessory (empfohlen).** MeshPart in ein `Accessory` legen, in
`Handle` umbenennen, darin ein `Attachment` namens `FaceFrontAttachment`
mit CFrame `(0, 0, 0)`. Roblox setzt das Teil dann selbst an die richtige
Stelle, auch bei anderen Kopfgrößen.

**Als Model, mit deiner eigenen Ausrichtung.** Wenn du die Teile schon von
Hand am Rig ausgerichtet hast:

1. Den **Head des Rigs duplizieren**, die Kopie in `Kopfbezug` umbenennen,
   `Transparency` auf 1, `CanCollide` aus. Sie bleibt genau dort stehen,
   wo der Kopf beim Ausrichten war.
2. `Kopfbezug` zusammen mit Maske und Kapuze in ein **Model** namens
   `Respirator` gruppieren.
3. Das Model nach `ReplicatedStorage.Uniformen` ziehen.

Das Skript misst den Versatz jedes Teils zum `Kopfbezug`, setzt die Teile
beim Spawnen mit genau diesem Versatz an den echten Kopf und schweißt sie
dort fest. Der `Kopfbezug` selbst wird dabei verworfen. Fehlt er, nimmt das
Skript den Pivot des Models als Bezug.

Die Teile werden automatisch auf `CanCollide = false`, `Massless = true`
und `CanQuery = false` gesetzt, damit sie den Spieler nicht behindern.

### Was das Skript sonst noch tut

* Entfernt die eigene Kleidung des Spielers, damit die Uniform oben liegt.
  Es hängt sich dafür an `CharacterAppearanceLoaded`, läuft also **nach**
  dem Laden des Avatars.
* Bei Laboratory nimmt es Haare und Hüte ab (`kopfFreiraeumen = true`),
  sonst stehen sie durch die Kapuze.
* Beim Teamwechsel zieht es den Spieler direkt um, ohne Respawn. Für einen
  Respawn `RESPAWN_BEI_WECHSEL = true` setzen.
* Eigenes Zubehör bekommt das Attribut `TeamZubehoer` und wird beim
  nächsten Wechsel wieder sauber entfernt – vom Spieler mitgebrachte
  Accessories bleiben unangetastet.

### Teams zuweisen

Das Skript weist niemanden automatisch zu (`AutoAssignable = false`), es
reagiert nur auf Wechsel. Zuweisen kannst du zum Beispiel so:

```lua
player.Team = game:GetService("Teams").Laboratory
```

Soll Roblox beim Beitritt selbst verteilen, im Skript `autoZuweisen = true`
beim gewünschten Team setzen.


---

## TeamWaehler (Testknopf)

Blendet unten links einen Knopf ein, über den du ein Team wählst und sofort
als dieses Team neu spawnst. Die Oberfläche baut sich selbst auf, du musst
in Studio nichts zusammenklicken.

### Einsetzen

| Datei | Ablage | Typ |
| --- | --- | --- |
| `TeamWaehler.server.lua` | ServerScriptService | Script |
| `TeamWaehler.client.lua` | StarterPlayer → StarterPlayerScripts | LocalScript |

Das war's. Der Server legt das `RemoteEvent` selbst an, der Client holt sich
die Teamliste von dort – neue Teams in `TeamUniformen` tauchen also
automatisch als Knopf auf.

**F2** blendet das Fenster ein und aus.

### Wer den Knopf sieht

* In **Studio** immer.
* Im laufenden Spiel nur der **Besitzer des Places** und die UserIds, die
  oben im Serverskript unter `ERLAUBTE_IDS` stehen.

Das ist wichtig: ohne diese Sperre könnte jeder Spieler sein Team frei
wechseln, denn ein Client kann jedes RemoteEvent auslösen. Der Server prüft
deshalb bei **jedem** Aufruf, nicht nur beim Einblenden des Knopfs.

Zusätzlich greift eine Abklingzeit von einer Sekunde je Spieler, damit sich
niemand durch dauerndes Respawnen festhängt.

Zum Abschalten vor der Veröffentlichung: `NUR_IN_STUDIO = true` setzen, oder
beide Skripte einfach löschen.

### Ablauf beim Klick

1. Client schickt den Teamnamen an den Server.
2. Server prüft Berechtigung, Namen und Abklingzeit.
3. `player.Team` wird gesetzt, dann `player:LoadCharacter()`.
4. Beim Spawnen greift `TeamUniformen` und zieht die Uniform an.

Die Reihenfolge ist entscheidend: erst das Team, dann der Respawn. Sonst
spawnt der Charakter noch im alten Team und bekommt die falsche Uniform.
