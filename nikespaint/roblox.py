"""Klassische Roblox-Kleidung über die Asset-ID laden.

Ablauf (von Roblox so vorgesehen):
    1. https://assetdelivery.roblox.com/v1/asset/?id=<ID>
    2. Ist die Antwort ein Shirt/Pants/ShirtGraphic-Objekt (XML oder Binär-RBXM),
       steht darin die eigentliche Bild-ID -> Schritt 1 damit wiederholen.
    3. Die Bilddaten kommen teils gzip-verpackt zurück.

Hinweis: Fremde Kleidung ist urheberrechtlich geschützt. Zum Weiterverwenden
eigene Assets nehmen oder die Erlaubnis der Urheber:innen einholen.
"""

from __future__ import annotations

import gzip
import re
import urllib.error
import urllib.request
import zlib

from . import __version__, pngtools

ASSET_URL = "https://assetdelivery.roblox.com/v1/asset/?id={}"
DETAILS_URL = "https://economy.roblox.com/v2/assets/{}/details"
UA = f"nikesPaint/{__version__} (local clothing editor)"
TIMEOUT = 25
MAX_BYTES = 12 * 1024 * 1024

_ID_IN_URL = re.compile(r"(?:assets?|catalog|library|item)[/?=](?:\?id=)?(\d{3,})", re.I)
_ANY_ID = re.compile(r"(\d{3,})")
_TEMPLATE_REF = re.compile(
    rb"(?:ShirtTemplate|PantsTemplate|Graphic|Texture)[^0-9]{0,200}?id=(\d{3,})", re.S | re.I
)
_CLASS = re.compile(rb'class="(Shirt|Pants|ShirtGraphic|TShirt|Decal)"', re.I)

TYPE_BY_CLASS = {
    b"shirt": "shirt",
    b"pants": "pants",
    b"shirtgraphic": "tshirt",
    b"tshirt": "tshirt",
    b"decal": "tshirt",
}


class RobloxError(RuntimeError):
    pass


def parse_id(text: str) -> int:
    """Nimmt eine reine ID, eine Katalog-URL oder 'rbxassetid://123'."""
    text = (text or "").strip()
    if not text:
        raise RobloxError("Keine Asset-ID angegeben")
    if text.isdigit():
        return int(text)
    m = _ID_IN_URL.search(text) or _ANY_ID.search(text)
    if not m:
        raise RobloxError(f"Aus '{text[:60]}' lässt sich keine Asset-ID lesen")
    return int(m.group(1))


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            data = r.read(MAX_BYTES + 1)
            if r.headers.get("Content-Encoding", "").lower() == "gzip":
                data = gzip.decompress(data)
    except urllib.error.HTTPError as e:
        body = ""
        try:
            body = e.read(600).decode("utf-8", "replace")
        except Exception:
            pass
        if e.code in (401, 403, 409):
            raise RobloxError(
                "Roblox gibt dieses Asset nicht heraus (nicht öffentlich, gelöscht "
                "oder moderiert)."
            ) from None
        if e.code == 404:
            raise RobloxError("Asset nicht gefunden – stimmt die ID?") from None
        if e.code == 429:
            raise RobloxError("Zu viele Anfragen an Roblox – kurz warten.") from None
        raise RobloxError(f"Roblox antwortet mit HTTP {e.code}. {body[:200]}") from None
    except urllib.error.URLError as e:
        raise RobloxError(f"Keine Verbindung zu Roblox: {e.reason}") from None
    if len(data) > MAX_BYTES:
        raise RobloxError("Asset ist zu groß")
    return _unwrap(data)


def _unwrap(data: bytes) -> bytes:
    """Roblox liefert Bilder häufig gzip- oder zlib-verpackt aus."""
    if data[:2] == b"\x1f\x8b":
        try:
            return gzip.decompress(data)
        except OSError:
            pass
    elif data[:1] == b"\x78":
        try:
            return zlib.decompress(data)
        except zlib.error:
            pass
    return data


def _is_png(d: bytes) -> bool:
    return d.startswith(b"\x89PNG\r\n\x1a\n")


def _is_jpeg(d: bytes) -> bool:
    return d.startswith(b"\xff\xd8\xff")


def fetch(asset: str | int, want_type: str | None = None) -> dict:
    """Lädt ein klassisches Kleidungsstück und gibt die Bilddaten zurück.

    Rückgabe: {"imageId", "sourceId", "type", "bytes", "width", "height", "name"}
    """
    root_id = parse_id(str(asset))
    data = _get(ASSET_URL.format(root_id))
    detected = want_type
    image_id = root_id

    if not (_is_png(data) or _is_jpeg(data)):
        cls = _CLASS.search(data)
        if cls and not want_type:
            detected = TYPE_BY_CLASS.get(cls.group(1).lower())
        ref = _TEMPLATE_REF.search(data)
        if not ref:
            kind = cls.group(1).decode() if cls else "unbekannt"
            raise RobloxError(
                f"Asset {root_id} ist kein klassisches Kleidungsstück "
                f"(erkannt: {kind}). Bitte die ID eines Classic Shirt, "
                "Classic Pants oder Classic T-Shirt nehmen."
            )
        image_id = int(ref.group(1))
        data = _get(ASSET_URL.format(image_id))

    if _is_jpeg(data):
        raise RobloxError(
            "Diese Textur ist ein JPEG. Bitte in ein PNG umwandeln "
            "(z. B. mit GIMP) und über „Import“ laden."
        )
    if not _is_png(data):
        raise RobloxError("Die heruntergeladenen Daten sind kein Bild.")

    import tempfile
    from pathlib import Path

    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as fh:
        fh.write(data)
        tmp = Path(fh.name)
    try:
        w, h = pngtools.read_size(tmp)
    finally:
        tmp.unlink(missing_ok=True)

    if not detected:
        detected = "tshirt" if (w, h) == (512, 512) else "shirt"
    if (w, h) == (512, 512) and detected != "tshirt":
        detected = "tshirt"

    return {
        "sourceId": root_id,
        "imageId": image_id,
        "type": detected,
        "bytes": data,
        "width": w,
        "height": h,
        "name": asset_name(root_id) or f"Roblox {root_id}",
    }


def asset_name(asset_id: int) -> str | None:
    """Anzeigename best effort – scheitert still, wenn Roblox mauert."""
    try:
        req = urllib.request.Request(
            DETAILS_URL.format(asset_id), headers={"User-Agent": UA}
        )
        with urllib.request.urlopen(req, timeout=10) as r:
            import json

            d = json.loads(r.read(20000).decode("utf-8", "replace"))
        name = (d.get("Name") or "").strip()
        return name[:48] or None
    except Exception:
        return None
