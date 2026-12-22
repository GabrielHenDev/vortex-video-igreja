#!/usr/bin/env bash
# Instala o que a Vórtex Igreja precisa (uma vez por máquina). Windows (Git Bash), macOS ou Linux.
# Uso:  bash instalar.sh [--captura]      --captura: também instala a captura de tela (puppeteer + Chrome, ~150 MB)
set -euo pipefail
R="$(cd "$(dirname "$0")" && pwd)"; cd "$R"
. "$R/acha_python.sh"
HF="hyperframes@0.10.63"
export HYPERFRAMES_SKIP_SKILLS=1
ok(){ printf "  ✓ %s\n" "$1"; }; falta(){ printf "  ✗ %s — %s\n" "$1" "$2"; FALTOU=1; }
FALTOU=0
echo "Conferindo dependências…"
command -v node >/dev/null && [ "$(node -p 'process.versions.node.split(".")[0]')" -ge 22 ] && ok "Node $(node -v)" || falta "Node 22+" "nodejs.org (Windows: winget install OpenJS.NodeJS)"
command -v ffmpeg >/dev/null && ok "ffmpeg" || falta "ffmpeg" "Windows: winget install Gyan.FFmpeg · mac: brew install ffmpeg · Linux: apt install ffmpeg"
PYS="$(acha_python || true)"
[ -n "$PYS" ] && ok "Python ($($PYS --version 2>&1))" || falta "Python 3.9+" "python.org (no Windows, marque 'Add to PATH')"
[ "$FALTOU" = 0 ] || { echo "Instale o que falta e rode de novo."; exit 1; }

echo "Ambiente Python em .venv/ (numpy, scipy, soundfile, pillow)…"
[ -d .venv ] || $PYS -m venv .venv
PY="$(bash "$R/py.sh")"
"$PY" -m pip install -q --disable-pip-version-check numpy scipy soundfile pillow && ok "pacotes Python em .venv/"

echo "HyperFrames (motor de render HTML → MP4, versão fixa $HF)…"
npx -y "$HF" --version >/dev/null && ok "$HF"
echo "Transcrição local (Parakeet, entende português; roda no computador, sem custo)…"
npx -y "$HF" models install parakeet >/dev/null && ok "Parakeet instalado"

if [ "${1:-}" = "--captura" ]; then
  [ -d "$HOME/.cache/puppeteer/chrome" ] || npx -y @puppeteer/browsers install chrome@stable --path "$HOME/.cache/puppeteer" >/dev/null
  (cd captura && npm i -s >/dev/null) && ok "captura de tela (puppeteer-core)"
fi

echo "Sons (sintetizados), fontes e logos…"
if [ -f sons/kit/trilha.wav ] && [ -f sons/kit/whoosh.wav ]; then ok "kit de sons já incluído em sons/kit/ (trilha + efeitos)"
else "$PY" sons/gerar_sons.py sons/kit >/dev/null && ok "kit de sons gerado em sons/kit/"; fi
mkdir -p fonts
for w in 400 500 600 700 800; do
  [ -f fonts/inter-$w.woff2 ] || curl -sL -o fonts/inter-$w.woff2 "https://cdn.jsdelivr.net/npm/@fontsource/inter@5/files/inter-latin-$w-normal.woff2"
done; ok "fonte Inter"
bash scripts/baixar_logos.sh logos >/dev/null && ok "logos"
[ -f .env ] || cp .env.exemplo .env
echo
echo "Pronto. Transcrição padrão: Parakeet local. Opcional: ELEVENLABS_API_KEY no .env (use transcrever.py --motor elevenlabs)."
