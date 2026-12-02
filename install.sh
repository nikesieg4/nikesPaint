#!/usr/bin/env bash
# nikesPaint – Installation für Kali Linux / Debian / Ubuntu
# Legt einen Starter unter ~/.local/bin/nikespaint an. Keine Pip-Pakete nötig.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN_DIR="${HOME}/.local/bin"
BIN="${BIN_DIR}/nikespaint"

g() { printf '\033[32m✔\033[0m %s\n' "$1"; }
w() { printf '\033[33m!\033[0m %s\n' "$1"; }
e() { printf '\033[31m✘\033[0m %s\n' "$1" >&2; exit 1; }

if [[ "${1:-}" == "--uninstall" ]]; then
  rm -f "$BIN" && g "Starter entfernt: $BIN"
  echo "  Deine Skins bleiben in ~/.nikespaint erhalten."
  exit 0
fi

echo "nikesPaint – Installation"
echo "  Quelle: $ROOT"

command -v python3 >/dev/null || e "python3 fehlt:  sudo apt update && sudo apt install -y python3"
PYV="$(python3 -c 'import sys;print("%d.%d"%sys.version_info[:2])')"
python3 -c 'import sys;raise SystemExit(0 if sys.version_info>=(3,9) else 1)' \
  || e "Python 3.9 oder neuer nötig (gefunden: $PYV)"
g "Python $PYV"

python3 -c 'import json,zlib,http.server,urllib.request' \
  || e "Die Python-Standardbibliothek ist unvollständig:  sudo apt install -y python3"
g "Standardbibliothek vollständig – keine weiteren Pakete nötig"

command -v git >/dev/null && g "git vorhanden – 'nikespaint update' funktioniert" \
  || w "git fehlt (nur fürs Update nötig):  sudo apt install -y git"

mkdir -p "$BIN_DIR"
cat > "$BIN" <<EOF
#!/usr/bin/env bash
# Starter für nikesPaint – erzeugt von install.sh
NP_ROOT="$ROOT"
exec env PYTHONPATH="\$NP_ROOT\${PYTHONPATH:+:\$PYTHONPATH}" python3 -m nikespaint "\$@"
EOF
chmod +x "$BIN"
g "Starter angelegt: $BIN"

if ! command -v nikespaint >/dev/null 2>&1; then
  w "$BIN_DIR liegt nicht im PATH. Einmalig anhängen:"
  echo "    echo 'export PATH=\"\$HOME/.local/bin:\$PATH\"' >> ~/.zshrc && source ~/.zshrc"
  echo "    (bei bash:  ~/.bashrc statt ~/.zshrc)"
fi

echo
"$BIN" doctor || true
cat <<'EOF'

Loslegen:
    nikespaint neu mein-skin --typ shirt     # neuen Skin anlegen
    nikespaint start                         # Editor im Browser öffnen
    nikespaint roblox 607785314              # Classic-Kleidung per Asset-ID laden
    nikespaint update                        # nikesPaint aktualisieren
EOF
