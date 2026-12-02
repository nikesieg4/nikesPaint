"""Ablage der Skins im Benutzerverzeichnis (~/.nikespaint)."""

from __future__ import annotations

import base64
import json
import os
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

from . import pngtools, templates

_SAFE = re.compile(r"[^A-Za-z0-9 _.-]+")


def home() -> Path:
    env = os.environ.get("NIKESPAINT_HOME")
    base = Path(env).expanduser() if env else Path.home() / ".nikespaint"
    return base


def skins_dir() -> Path:
    d = home() / "skins"
    d.mkdir(parents=True, exist_ok=True)
    return d


def safe_name(name: str) -> str:
    name = _SAFE.sub("", (name or "").strip()).strip(" .")
    name = re.sub(r"\s+", " ", name)
    if not name:
        raise ValueError("Leerer oder ungültiger Skin-Name")
    return name[:64]


def skin_dir(name: str) -> Path:
    return skins_dir() / safe_name(name)


def exists(name: str) -> bool:
    return (skin_dir(name) / "skin.json").is_file()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _blank_layer(name: str = "Ebene 1") -> dict:
    return {"name": name, "visible": True, "opacity": 1.0, "data": None}


def create(name: str, template_id: str = templates.DEFAULT_TYPE, overwrite: bool = False) -> dict:
    name = safe_name(name)
    tpl = templates.get(template_id)
    if exists(name) and not overwrite:
        raise FileExistsError(f"Skin '{name}' gibt es schon (--force zum Überschreiben)")
    skin = {
        "name": name,
        "type": template_id,
        "width": tpl["width"],
        "height": tpl["height"],
        "created": _now(),
        "modified": _now(),
        "activeLayer": 0,
        "layers": [_blank_layer()],
    }
    save(skin)
    return skin


def save(skin: dict, flat_png_b64: str | None = None) -> Path:
    name = safe_name(skin["name"])
    d = skin_dir(name)
    d.mkdir(parents=True, exist_ok=True)
    skin["name"] = name
    skin["modified"] = _now()
    tmp = d / "skin.json.tmp"
    tmp.write_text(json.dumps(skin, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(d / "skin.json")
    if flat_png_b64:
        write_png_b64(d / "export.png", flat_png_b64)
    return d


def load(name: str) -> dict:
    p = skin_dir(name) / "skin.json"
    if not p.is_file():
        raise FileNotFoundError(f"Skin '{name}' nicht gefunden")
    return json.loads(p.read_text(encoding="utf-8"))


def delete(name: str) -> None:
    d = skin_dir(name)
    if not d.is_dir():
        raise FileNotFoundError(f"Skin '{name}' nicht gefunden")
    shutil.rmtree(d)


def rename(old: str, new: str) -> str:
    new = safe_name(new)
    src, dst = skin_dir(old), skin_dir(new)
    if not src.is_dir():
        raise FileNotFoundError(f"Skin '{old}' nicht gefunden")
    if dst.exists():
        raise FileExistsError(f"Skin '{new}' gibt es schon")
    src.rename(dst)
    skin = load(new)
    skin["name"] = new
    save(skin)
    return new


def write_png_b64(path: Path, data: str) -> None:
    if "," in data and data.strip().startswith("data:"):
        data = data.split(",", 1)[1]
    raw = base64.b64decode(data)
    if not raw.startswith(b"\x89PNG"):
        raise ValueError("Ungültige PNG-Daten")
    path.write_bytes(raw)


def export_path(name: str) -> Path:
    return skin_dir(name) / "export.png"


def listing() -> list[dict]:
    out = []
    for d in sorted(skins_dir().iterdir()):
        p = d / "skin.json"
        if not p.is_file():
            continue
        try:
            s = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        exp = d / "export.png"
        out.append(
            {
                "name": s.get("name", d.name),
                "type": s.get("type", "shirt"),
                "width": s.get("width"),
                "height": s.get("height"),
                "layers": len(s.get("layers", [])),
                "modified": s.get("modified", ""),
                "exported": exp.is_file(),
                "exportSize": exp.stat().st_size if exp.is_file() else 0,
                "path": str(d),
            }
        )
    out.sort(key=lambda s: s["modified"], reverse=True)
    return out


def import_png(src: str | Path, name: str, template_id: str | None = None,
               overwrite: bool = False) -> dict:
    """Importiert eine bestehende PNG-Datei als neuen Skin."""
    src = Path(src).expanduser()
    if not src.is_file():
        raise FileNotFoundError(f"Datei nicht gefunden: {src}")
    w, h = pngtools.read_size(src)
    if template_id is None:
        for tid, tpl in templates.TEMPLATES.items():
            if (tpl["width"], tpl["height"]) == (w, h):
                template_id = tid
                break
    if template_id is None:
        raise ValueError(
            f"{src.name} ist {w}x{h} – das passt zu keiner Roblox-Vorlage "
            "(585x559 Shirt/Hose, 512x512 T-Shirt). Mit --typ erzwingen."
        )
    tpl = templates.get(template_id)
    if (w, h) != (tpl["width"], tpl["height"]):
        raise ValueError(
            f"{src.name} ist {w}x{h}, '{template_id}' braucht "
            f"{tpl['width']}x{tpl['height']}"
        )
    name = safe_name(name)
    if exists(name) and not overwrite:
        raise FileExistsError(f"Skin '{name}' gibt es schon (--force zum Überschreiben)")
    raw = base64.b64encode(src.read_bytes()).decode("ascii")
    skin = {
        "name": name,
        "type": template_id,
        "width": w,
        "height": h,
        "created": _now(),
        "modified": _now(),
        "activeLayer": 0,
        "layers": [{"name": src.stem[:32] or "Import", "visible": True, "opacity": 1.0,
                    "data": "data:image/png;base64," + raw}],
    }
    save(skin, flat_png_b64=raw)
    return skin


# ───────────────────────────── Sticker ─────────────────────────────
def stickers_dir() -> Path:
    d = home() / "stickers"
    d.mkdir(parents=True, exist_ok=True)
    return d


def sticker_path(name: str) -> Path:
    n = safe_name(name)
    if not n.lower().endswith(".png"):
        n += ".png"
    return stickers_dir() / n


def sticker_list() -> list[dict]:
    out = []
    for p in sorted(stickers_dir().glob("*.png")):
        try:
            w, h = pngtools.read_size(p)
        except Exception:
            continue
        out.append({"name": p.name, "stem": p.stem, "width": w, "height": h,
                    "size": p.stat().st_size})
    return out


def sticker_save(name: str, data_b64: str) -> dict:
    p = sticker_path(name)
    write_png_b64(p, data_b64)
    if p.stat().st_size > 8 * 1024 * 1024:
        p.unlink()
        raise ValueError("Sticker ist größer als 8 MB")
    w, h = pngtools.read_size(p)
    return {"name": p.name, "stem": p.stem, "width": w, "height": h,
            "size": p.stat().st_size}


def sticker_delete(name: str) -> None:
    p = sticker_path(name)
    if not p.is_file():
        raise FileNotFoundError(f"Sticker '{name}' nicht gefunden")
    p.unlink()


def import_sticker_file(src: str | Path, name: str | None = None) -> dict:
    src = Path(src).expanduser()
    if not src.is_file():
        raise FileNotFoundError(f"Datei nicht gefunden: {src}")
    pngtools.read_size(src)  # wirft, wenn es kein PNG ist
    dst = sticker_path(name or src.stem)
    dst.write_bytes(src.read_bytes())
    w, h = pngtools.read_size(dst)
    return {"name": dst.name, "stem": dst.stem, "width": w, "height": h,
            "size": dst.stat().st_size}


def save_from_roblox(result: dict, name: str, overwrite: bool = False) -> dict:
    """Legt einen Skin aus einem heruntergeladenen Roblox-Asset an."""
    import base64 as _b64

    name = safe_name(name)
    if exists(name) and not overwrite:
        raise FileExistsError(f"Skin '{name}' gibt es schon (--force zum Überschreiben)")
    tpl = templates.get(result["type"])
    if (result["width"], result["height"]) != (tpl["width"], tpl["height"]):
        raise ValueError(
            f"Asset ist {result['width']}x{result['height']}, Typ '{result['type']}' "
            f"erwartet {tpl['width']}x{tpl['height']}"
        )
    raw = _b64.b64encode(result["bytes"]).decode("ascii")
    skin = {
        "name": name,
        "type": result["type"],
        "width": result["width"],
        "height": result["height"],
        "created": _now(),
        "modified": _now(),
        "source": {"robloxAssetId": result["sourceId"], "imageId": result["imageId"],
                   "assetName": result.get("name", "")},
        "activeLayer": 0,
        "layers": [{"name": f"Roblox {result['sourceId']}", "visible": True,
                    "opacity": 1.0, "data": "data:image/png;base64," + raw}],
    }
    save(skin, flat_png_b64=raw)
    return skin
