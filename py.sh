#!/usr/bin/env bash
# Roda um script com o Python do ambiente da Vórtex Igreja (.venv) — Windows (Git Bash), mac ou Linux.
# Uso:  bash py.sh <script.py> [args...]        sem argumentos: mostra o caminho do Python do ambiente
R="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY=""
for c in "$R/.venv/bin/python" "$R/.venv/Scripts/python.exe"; do [ -x "$c" ] && { PY="$c"; break; }; done
[ -n "$PY" ] || { echo "Ambiente Python não instalado. Rode:  bash \"$R/instalar.sh\"" >&2; exit 1; }
[ $# -eq 0 ] && { echo "$PY"; exit 0; }
exec "$PY" "$@"
