"""Kommandozeile von nikesPaint – alles, was du in der Kali-Konsole brauchst."""

from __future__ import annotations

import argparse
import os
import shutil
import socket
import subprocess
import sys
from pathlib import Path

from . import __version__, presets, roblox, server, storage, templates

ROOT = Path(__file__).resolve().parent.parent

C_OK, C_WARN, C_ERR, C_DIM, C_B, C_0 = (
    ("\033[32m", "\033[33m", "\033[31m", "\033[90m", "\033[1m", "\033[0m")
    if sys.stdout.isatty() and os.environ.get("NO_COLOR") is None
    else ("", "", "", "", "", "")
)


def ok(msg):
    print(f"{C_OK}✔{C_0} {msg}")


def warn(msg):
    print(f"{C_WARN}!{C_0} {msg}")


def fail(msg, code=1):
    print(f"{C_ERR}✘{C_0} {msg}", file=sys.stderr)
    raise SystemExit(code)


def _git(*args: str, cwd: Path = ROOT) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True, check=False
    )


# --------------------------------------------------------------------- Befehle
def cmd_start(a):
    port = a.port
    if a.auto_port:
        for p in range(a.port, a.port + 20):
            with socket.socket() as s:
                if s.connect_ex((a.host, p)) != 0:
                    port = p
                    break
    try:
        server.serve(a.host, port, open_browser=not a.no_browser, verbose=a.verbose)
    except OSError as e:
        fail(f"Port {port} belegt oder nicht nutzbar ({e}). Tipp: --auto-port")


def cmd_new(a):
    skin = storage.create(a.name, a.typ, overwrite=a.force)
    ok(f"Skin '{skin['name']}' angelegt ({templates.get(skin['type'])['label']}, "
       f"{skin['width']}x{skin['height']})")
    print(f"  {C_DIM}{storage.skin_dir(skin['name'])}{C_0}")
    print(f"  Öffnen:  {C_B}nikespaint start{C_0}")


def cmd_list(a):
    rows = storage.listing()
    if not rows:
        warn("Noch keine Skins. Anlegen mit: nikespaint neu mein-skin --typ shirt")
        return
    print(f"{C_B}{'NAME':<26}{'TYP':<9}{'GRÖSSE':<11}{'EBENEN':<8}{'EXPORT':<8}GEÄNDERT{C_0}")
    for r in rows:
        exp = "ja" if r["exported"] else "–"
        print(f"{r['name']:<26}{r['type']:<9}{str(r['width']) + 'x' + str(r['height']):<11}"
              f"{r['layers']:<8}{exp:<8}{r['modified'][:16].replace('T', ' ')}")
    print(f"\n{C_DIM}Ablage: {storage.skins_dir()}{C_0}")


def cmd_info(a):
    skin = storage.load(a.name)
    tpl = templates.get(skin["type"])
    print(f"{C_B}{skin['name']}{C_0}  ({tpl['label']})")
    print(f"  Größe     {skin['width']}x{skin['height']}")
    print(f"  Ebenen    {len(skin['layers'])}")
    for i, l in enumerate(skin["layers"]):
        state = "sichtbar" if l.get("visible", True) else "versteckt"
        print(f"    {i + 1}. {l.get('name', '?')} – {state}, Deckkraft "
              f"{int(float(l.get('opacity', 1)) * 100)}%")
    print(f"  Geändert  {skin['modified']}")
    print(f"  Ordner    {storage.skin_dir(a.name)}")
    exp = storage.export_path(a.name)
    print(f"  Export    {exp if exp.is_file() else '– noch keiner –'}")


def cmd_export(a):
    src = storage.export_path(a.name)
    if not src.is_file():
        fail(f"Für '{a.name}' gibt es noch keinen Export. "
             "Einmal im Editor speichern (Strg+S), dann erneut versuchen.")
    dst = Path(a.ziel).expanduser() if a.ziel else Path.cwd() / f"{storage.safe_name(a.name)}.png"
    if dst.is_dir():
        dst = dst / f"{storage.safe_name(a.name)}.png"
    if dst.exists() and not a.force:
        fail(f"{dst} existiert schon (--force zum Überschreiben)")
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    ok(f"Export nach {dst}")
    print(f"  {C_DIM}Hochladen: roblox.com → Create → Classic Clothing{C_0}")


def cmd_import(a):
    skin = storage.import_png(a.datei, a.name or Path(a.datei).stem, a.typ, overwrite=a.force)
    ok(f"'{skin['name']}' importiert ({skin['type']}, {skin['width']}x{skin['height']})")



def cmd_roblox(a):
    print(f"  Lade Asset {a.asset} von Roblox …")
    try:
        res = roblox.fetch(a.asset, a.typ)
    except roblox.RobloxError as e:
        fail(str(e))
    name = a.name or res["name"] or f"roblox-{res['sourceId']}"
    skin = storage.save_from_roblox(res, name, overwrite=a.force)
    ok(f"'{skin['name']}' angelegt – {res['type']}, {res['width']}x{res['height']}")
    print(f"  Quelle: Asset {res['sourceId']} → Bild {res['imageId']} "
          f"({res['name']})")
    warn("Fremde Kleidung ist urheberrechtlich geschützt – nur mit Erlaubnis "
         "weiterverwenden oder hochladen.")


def cmd_sticker(a):
    if a.aktion in ("liste", "list"):
        rows = storage.sticker_list()
        if not rows:
            warn("Noch keine Sticker. Hinzufügen: nikespaint sticker add bild.png")
            return
        print(f"{C_B}{'NAME':<30}{'GRÖSSE':<12}BYTES{C_0}")
        for r in rows:
            print(f"{r['stem']:<30}{str(r['width']) + 'x' + str(r['height']):<12}{r['size']}")
        print(f"\n{C_DIM}Ablage: {storage.stickers_dir()}{C_0}")
        return
    if a.aktion in ("add", "hinzu"):
        if not a.datei:
            fail("Bitte eine PNG-Datei angeben: nikespaint sticker add logo.png")
        st = storage.import_sticker_file(a.datei, a.name)
        ok(f"Sticker '{st['stem']}' ({st['width']}x{st['height']}) gespeichert")
        return
    if a.aktion in ("rm", "del", "loeschen"):
        if not a.datei:
            fail("Bitte den Sticker-Namen angeben")
        storage.sticker_delete(a.datei)
        ok(f"Sticker '{a.datei}' gelöscht")
        return
    fail(f"Unbekannte Aktion '{a.aktion}' (liste | add | rm)")


def cmd_delete(a):
    if not storage.exists(a.name):
        fail(f"Skin '{a.name}' nicht gefunden")
    if not a.yes:
        if input(f"'{a.name}' wirklich löschen? [j/N] ").strip().lower() not in ("j", "ja", "y"):
            print("Abgebrochen.")
            return
    storage.delete(a.name)
    ok(f"'{a.name}' gelöscht")


def cmd_rename(a):
    new = storage.rename(a.alt, a.neu)
    ok(f"'{a.alt}' → '{new}'")


def cmd_templates(a):
    if a.export:
        dst = Path(a.export).expanduser()
        dst.mkdir(parents=True, exist_ok=True)
        n = 0
        for f in sorted((ROOT / "templates").glob("*.png")):
            shutil.copyfile(f, dst / f.name)
            n += 1
        ok(f"{n} Vorlagen-PNGs nach {dst} kopiert")
        return
    print(f"{C_B}Roblox-Vorlagentypen{C_0}")
    for tid, tpl in templates.TEMPLATES.items():
        print(f"\n  {C_B}{tid}{C_0}  {tpl['width']}x{tpl['height']}  – {tpl['label']}")
        print(f"  {C_DIM}{tpl['hint']}{C_0}")
        if a.regions:
            for f in tpl["faces"]:
                print(f"      {f['id']:<14} {f['label']:<22} x={f['x']:<4}y={f['y']:<4}"
                      f"{f['w']}x{f['h']}")
    print(f"\n{C_B}Fertige Designs{C_0} (im Editor unter „Vorlagen“)")
    for p in presets.PRESETS:
        print(f"  {p['type']:<8}{p['label']:<18}{C_DIM}{p['desc']}{C_0}")
    print(f"\n{C_DIM}Leere Vorlagen-PNGs: {ROOT / 'templates'}"
          f"\nKopieren mit: nikespaint vorlagen --export ~/Bilder{C_0}")


def cmd_update(a):
    if not (ROOT / ".git").exists():
        fail(f"{ROOT} ist kein Git-Repo – Update nur bei Git-Installation möglich.")
    if shutil.which("git") is None:
        fail("git ist nicht installiert:  sudo apt install git")
    before = _git("rev-parse", "--short", "HEAD").stdout.strip()
    branch = _git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    dirty = _git("status", "--porcelain").stdout.strip()
    print(f"  Zweig {C_B}{branch}{C_0} @ {before or '?'}")

    fetched = _git("fetch", "--quiet", "--tags")
    if fetched.returncode != 0:
        fail("git fetch fehlgeschlagen:\n" + (fetched.stderr.strip() or "keine Verbindung?"))

    rl = _git("rev-list", "--count", "HEAD..@{u}")
    if rl.returncode != 0:
        fail("Für diesen Zweig ist kein Upstream gesetzt. Einmalig:\n"
             f"  git -C {ROOT} push -u origin {branch or '<zweig>'}")
    behind = rl.stdout.strip() or "0"
    if behind in ("", "0"):
        ok(f"Schon aktuell (Version {__version__}).")
        if dirty:
            warn("Lokale Änderungen vorhanden – werden nicht angefasst.")
        return
    print(f"  {behind} neue Commit(s) verfügbar:")
    for line in _git("log", "--oneline", "--no-decorate", "HEAD..@{u}").stdout.splitlines()[:15]:
        print(f"    {C_DIM}{line}{C_0}")
    if a.check:
        print(f"\n  Installieren mit: {C_B}nikespaint update{C_0}")
        return
    if dirty:
        fail("Lokale Änderungen im Repo – erst committen oder verwerfen:\n"
             f"  git -C {ROOT} stash")
    pull = _git("merge", "--ff-only", "@{u}")
    if pull.returncode != 0:
        fail("Update fehlgeschlagen:\n" + (pull.stderr.strip() or pull.stdout.strip()))
    after = _git("rev-parse", "--short", "HEAD").stdout.strip()
    ok(f"Aktualisiert: {before} → {after}")
    ver = subprocess.run(
        [sys.executable, "-c", "import nikespaint,sys; sys.stdout.write(nikespaint.__version__)"],
        cwd=ROOT, capture_output=True, text=True, check=False,
    ).stdout.strip()
    if ver and ver != __version__:
        print(f"  Version {__version__} → {C_B}{ver}{C_0}")
    print("  Laufenden Editor neu starten, damit die Änderungen greifen.")


def cmd_doctor(a):
    print(f"{C_B}nikesPaint {__version__} – Systemcheck{C_0}")
    v = sys.version_info
    (ok if v >= (3, 9) else fail)(f"Python {v.major}.{v.minor}.{v.micro}")
    try:
        d = storage.skins_dir()
        probe = d / ".write-test"
        probe.write_text("x")
        probe.unlink()
        ok(f"Skin-Ordner beschreibbar: {d}")
    except Exception as e:
        warn(f"Skin-Ordner nicht beschreibbar: {e}")
    ok(f"Programmordner: {ROOT}") if ROOT.is_dir() else None
    if (ROOT / ".git").exists():
        br = _git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
        sha = _git("rev-parse", "--short", "HEAD").stdout.strip()
        ok(f"Git-Installation ({br} @ {sha}) – 'nikespaint update' funktioniert")
    else:
        warn("Kein Git-Repo – 'nikespaint update' steht nicht zur Verfügung")
    missing = [f for f in ("index.html", "style.css", "app.js", "paint.js", "preview3d.js")
               if not (server.WEB_DIR / f).is_file()]
    (warn if missing else ok)(
        f"Oberfläche unvollständig: {', '.join(missing)}" if missing else "Oberfläche vollständig"
    )
    tp = sorted((ROOT / "templates").glob("*.png"))
    (ok if tp else warn)(f"{len(tp)} Vorlagen-PNG(s) in {ROOT / 'templates'}")
    with socket.socket() as s:
        free = s.connect_ex(("127.0.0.1", 8777)) != 0
    (ok if free else warn)(
        "Port 8777 frei" if free else "Port 8777 belegt – mit --port oder --auto-port starten"
    )
    br = os.environ.get("BROWSER") or next(
        (b for b in ("xdg-open", "firefox", "chromium", "google-chrome", "firefox-esr")
         if shutil.which(b)), None)
    (ok if br else warn)(
        f"Browser-Start über '{br}'" if br else
        "Kein Browser gefunden – mit --no-browser starten und URL selbst öffnen")
    print(f"\n{len(storage.listing())} Skin(s) gespeichert.")


# ----------------------------------------------------------------------- Parser
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="nikespaint",
        description="nikesPaint – Pixel-Editor für klassische Roblox-Skins.",
        epilog="Beispiel:  nikespaint neu mein-hoodie --typ shirt && nikespaint start",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("-V", "--version", action="version", version=f"nikesPaint {__version__}")
    sub = p.add_subparsers(dest="cmd")

    def add(name, help_, *aliases):
        s = sub.add_parser(name, help=help_, aliases=list(aliases))
        return s

    s = add("start", "Editor starten (Browser-Oberfläche)", "editor", "gui")
    s.add_argument("--port", type=int, default=8777)
    s.add_argument("--host", default="127.0.0.1",
                   help="Standard 127.0.0.1. Für Zugriff vom LAN: 0.0.0.0")
    s.add_argument("--no-browser", action="store_true", help="Browser nicht automatisch öffnen")
    s.add_argument("--auto-port", action="store_true", help="Freien Port suchen, wenn belegt")
    s.add_argument("--verbose", action="store_true")
    s.set_defaults(func=cmd_start)

    s = add("neu", "Neuen Skin anlegen", "new")
    s.add_argument("name")
    s.add_argument("--typ", "--type", dest="typ", default="shirt",
                   choices=list(templates.TEMPLATES))
    s.add_argument("--force", action="store_true")
    s.set_defaults(func=cmd_new)

    s = add("liste", "Alle Skins auflisten", "list", "ls")
    s.set_defaults(func=cmd_list)

    s = add("info", "Details zu einem Skin")
    s.add_argument("name")
    s.set_defaults(func=cmd_info)

    s = add("export", "Fertiges PNG herauskopieren (upload-fertig)")
    s.add_argument("name")
    s.add_argument("ziel", nargs="?", help="Zieldatei oder -ordner")
    s.add_argument("--force", action="store_true")
    s.set_defaults(func=cmd_export)

    s = add("import", "Bestehendes PNG als Skin einlesen", "importieren")
    s.add_argument("datei")
    s.add_argument("--name")
    s.add_argument("--typ", "--type", dest="typ", choices=list(templates.TEMPLATES))
    s.add_argument("--force", action="store_true")
    s.set_defaults(func=cmd_import)

    s = add("loeschen", "Skin löschen", "delete", "rm")
    s.add_argument("name")
    s.add_argument("-y", "--yes", action="store_true")
    s.set_defaults(func=cmd_delete)

    s = add("umbenennen", "Skin umbenennen", "rename", "mv")
    s.add_argument("alt")
    s.add_argument("neu")
    s.set_defaults(func=cmd_rename)

    s = add("roblox", "Classic Shirt/Pants/T-Shirt per Asset-ID laden", "laden")
    s.add_argument("asset", help="Asset-ID oder Katalog-URL")
    s.add_argument("--name", help="Name des neuen Skins")
    s.add_argument("--typ", "--type", dest="typ", choices=list(templates.TEMPLATES),
                   help="Typ erzwingen, falls die Erkennung danebenliegt")
    s.add_argument("--force", action="store_true")
    s.set_defaults(func=cmd_roblox)

    s = add("sticker", "Sticker verwalten (PNGs zum Aufkleben)", "sticker")
    s.add_argument("aktion", nargs="?", default="liste",
                   help="liste | add <datei> | rm <name>")
    s.add_argument("datei", nargs="?")
    s.add_argument("--name")
    s.set_defaults(func=cmd_sticker)

    s = add("vorlagen", "Vorlagen, UV-Flächen und fertige Designs anzeigen", "templates")
    s.add_argument("--regions", action="store_true", help="Alle UV-Koordinaten mit ausgeben")
    s.add_argument("--export", metavar="ORDNER", help="Leere Vorlagen-PNGs dorthin kopieren")
    s.set_defaults(func=cmd_templates)

    s = add("update", "nikesPaint per git aktualisieren")
    s.add_argument("--check", action="store_true", help="Nur nachsehen, nichts installieren")
    s.set_defaults(func=cmd_update)

    s = add("doctor", "Installation prüfen", "check")
    s.set_defaults(func=cmd_doctor)
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        parser.print_help()
        return 0
    try:
        args.func(args)
    except KeyboardInterrupt:
        print()
        return 130
    except SystemExit:
        raise
    except (FileNotFoundError, FileExistsError, ValueError, KeyError) as e:
        fail(str(e).strip("'"))
    return 0
