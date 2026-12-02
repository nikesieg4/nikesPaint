"""Lokaler HTTP-Server, der die Editor-Oberfläche und die JSON-API bereitstellt.

Lauscht standardmäßig nur auf 127.0.0.1 und verlangt für jeden API-Zugriff ein
beim Start erzeugtes Zufalls-Token (schützt vor Zugriffen anderer Webseiten).
"""

from __future__ import annotations

import json
import mimetypes
import secrets
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from . import __version__, logo, presets, roblox, storage, templates

WEB_DIR = Path(__file__).parent / "web"
MAX_BODY = 64 * 1024 * 1024  # 64 MiB – reicht für große Ebenen-Stapel


class _Handler(BaseHTTPRequestHandler):
    server_version = "nikesPaint/" + __version__
    token = ""

    # ------------------------------------------------------------- Hilfsmittel
    def log_message(self, fmt, *args):  # noqa: A003 - leiser Server
        if self.server.verbose:  # type: ignore[attr-defined]
            super().log_message(fmt, *args)

    def _send(self, code: int, body: bytes, ctype: str, extra: dict | None = None) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _json(self, data, code: int = 200) -> None:
        self._send(code, json.dumps(data, ensure_ascii=False).encode("utf-8"),
                   "application/json; charset=utf-8")

    def _err(self, code: int, msg: str) -> None:
        self._json({"ok": False, "error": msg}, code)

    def _body(self) -> dict:
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0:
            return {}
        if n > MAX_BODY:
            raise ValueError("Anfrage zu groß")
        return json.loads(self.rfile.read(n).decode("utf-8"))

    def _authed(self, query: dict) -> bool:
        given = self.headers.get("X-NP-Token") or (query.get("token", [""])[0])
        return secrets.compare_digest(given or "", self.token)

    # ----------------------------------------------------------------- Routing
    def do_GET(self):  # noqa: N802
        self._route("GET")

    def do_HEAD(self):  # noqa: N802
        self._route("GET")

    def do_POST(self):  # noqa: N802
        self._route("POST")

    def do_PUT(self):  # noqa: N802
        self._route("PUT")

    def do_DELETE(self):  # noqa: N802
        self._route("DELETE")

    def _route(self, method: str):
        parsed = urlparse(self.path)
        path = unquote(parsed.path)
        query = parse_qs(parsed.query)
        try:
            if path.startswith("/api/"):
                if not self._authed(query):
                    return self._err(403, "Falsches oder fehlendes Token")
                return self._api(method, path[5:].strip("/").split("/"), query)
            return self._static(path)
        except FileNotFoundError as e:
            self._err(404, str(e))
        except FileExistsError as e:
            self._err(409, str(e))
        except (ValueError, KeyError) as e:
            self._err(400, str(e))
        except BrokenPipeError:
            pass
        except Exception as e:  # pragma: no cover - Schutznetz
            self._err(500, f"{type(e).__name__}: {e}")

    # ------------------------------------------------------------------ Dateien
    def _static(self, path: str):
        if path in ("/", "/index.html"):
            rel = "index.html"
        else:
            rel = path.lstrip("/")
        target = (WEB_DIR / rel).resolve()
        if not str(target).startswith(str(WEB_DIR.resolve())) or not target.is_file():
            return self._err(404, "Nicht gefunden")
        ctype = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype.endswith("javascript"):
            ctype += "; charset=utf-8"
        self._send(200, target.read_bytes(), ctype)

    # ---------------------------------------------------------------------- API
    def _api(self, method: str, parts: list[str], query: dict):
        head = parts[0] if parts else ""

        if head == "config" and method == "GET":
            return self._json(
                {
                    "ok": True,
                    "version": __version__,
                    "templates": templates.TEMPLATES,
                    "presets": presets.PRESETS,
                    "logos": logo.LOGOS,
                    "palette": [{"hex": h, "name": n} for h, n in presets.PALETTE],
                    "home": str(storage.home()),
                    "pixelsPerStud": templates.PIXELS_PER_STUD,
                }
            )

        if head == "skins" and len(parts) == 1:
            if method == "GET":
                return self._json({"ok": True, "skins": storage.listing()})
            if method == "POST":
                b = self._body()
                skin = storage.create(
                    b.get("name", ""), b.get("type", templates.DEFAULT_TYPE),
                    overwrite=bool(b.get("force")),
                )
                return self._json({"ok": True, "skin": skin})

        if head == "skins" and len(parts) >= 2:
            name = parts[1]
            tail = parts[2] if len(parts) > 2 else ""

            if tail == "export.png" and method == "GET":
                p = storage.export_path(name)
                if not p.is_file():
                    raise FileNotFoundError("Noch kein Export vorhanden – einmal speichern")
                return self._send(
                    200, p.read_bytes(), "image/png",
                    {"Content-Disposition": f'attachment; filename="{storage.safe_name(name)}.png"'},
                )
            if tail == "rename" and method == "POST":
                new = storage.rename(name, self._body().get("name", ""))
                return self._json({"ok": True, "name": new})
            if tail == "copy" and method == "POST":
                skin = storage.load(name)
                skin["name"] = storage.safe_name(self._body().get("name", name + " Kopie"))
                if storage.exists(skin["name"]):
                    raise FileExistsError(f"Skin '{skin['name']}' gibt es schon")
                storage.save(skin)
                return self._json({"ok": True, "skin": skin})
            if tail:
                raise FileNotFoundError("Unbekannter API-Pfad")

            if method == "GET":
                return self._json({"ok": True, "skin": storage.load(name)})
            if method == "PUT":
                b = self._body()
                skin = b.get("skin") or {}
                skin["name"] = name
                storage.save(skin, flat_png_b64=b.get("flat"))
                return self._json({"ok": True, "modified": skin["modified"]})
            if method == "DELETE":
                storage.delete(name)
                return self._json({"ok": True})

        # ── Sticker ───────────────────────────────────────────────
        if head == "stickers":
            if len(parts) == 1 and method == "GET":
                return self._json({"ok": True, "stickers": storage.sticker_list()})
            if len(parts) == 1 and method == "POST":
                b = self._body()
                return self._json({"ok": True,
                                   "sticker": storage.sticker_save(b.get("name", ""),
                                                                   b.get("data", ""))})
            if len(parts) == 2:
                if method == "DELETE":
                    storage.sticker_delete(parts[1])
                    return self._json({"ok": True})
                if method == "GET":
                    p = storage.sticker_path(parts[1])
                    if not p.is_file():
                        raise FileNotFoundError("Sticker nicht gefunden")
                    return self._send(200, p.read_bytes(), "image/png")

        # ── Import aus der Roblox-Bibliothek ──────────────────────
        if head == "roblox" and method == "POST":
            b = self._body()
            try:
                res = roblox.fetch(b.get("asset", ""), b.get("type") or None)
            except roblox.RobloxError as e:
                return self._err(502, str(e))
            import base64 as _b64
            payload = {
                "ok": True,
                "type": res["type"],
                "width": res["width"],
                "height": res["height"],
                "sourceId": res["sourceId"],
                "imageId": res["imageId"],
                "assetName": res["name"],
                "data": "data:image/png;base64," + _b64.b64encode(res["bytes"]).decode(),
            }
            if b.get("saveAs"):
                skin = storage.save_from_roblox(res, b["saveAs"], bool(b.get("force")))
                payload["skin"] = skin["name"]
            if b.get("asSticker"):
                payload["sticker"] = storage.sticker_save(
                    b["asSticker"], payload["data"])
            return self._json(payload)

        if head == "quit" and method == "POST":
            threading.Timer(0.3, self.server.shutdown).start()  # type: ignore[attr-defined]
            return self._json({"ok": True})

        raise FileNotFoundError("Unbekannter API-Pfad")


class PaintServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, host: str, port: int, verbose: bool = False):
        self.verbose = verbose
        self.token = secrets.token_urlsafe(24)
        handler = type("Handler", (_Handler,), {"token": self.token})
        super().__init__((host, port), handler)

    @property
    def url(self) -> str:
        host, port = self.server_address[0], self.server_address[1]
        if host in ("0.0.0.0", "::"):
            host = "127.0.0.1"
        return f"http://{host}:{port}/?token={self.token}"


def serve(host: str = "127.0.0.1", port: int = 8777, open_browser: bool = True,
          verbose: bool = False) -> None:
    srv = PaintServer(host, port, verbose)
    url = srv.url
    print(f"\n  nikesPaint {__version__} läuft")
    print(f"  Editor:  {url}")
    print(f"  Skins:   {storage.skins_dir()}")
    print("  Beenden: Strg+C\n")
    if open_browser:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n  Beendet.")
    finally:
        srv.server_close()
