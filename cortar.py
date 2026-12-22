#!/usr/bin/env python3
"""2º passo: corta os erros e os respiros e monta a base da edição.

Uso:  python3 cortar.py <pasta_do_projeto> [--remover 134.3-139.8,158.25-162.7] [--pausa 0.32]
  --remover  trechos (tempo da gravação) com erro, falso começo ou repetição. REGRA: quando a pessoa repete,
             fica sempre a ÚLTIMA tentativa — remova as anteriores.
  --pausa    todo silêncio entre palavras maior que isso vira corte (respiro). Padrão 0,32 s.
  --cauda    segundos de vídeo DEPOIS da última palavra, pra cartela final entrar sem cobrir a fala. Padrão 2,8 s.
             Usa o que a gravação tiver depois da última palavra; o que faltar vira o último quadro parado + silêncio.
             (0.35 = o corte seco do Vórtex original, sem cartela final.)
             Se o trecho termina numa palavra pela metade, remova-a com --remover: a cauda passa a contar da
             última palavra que fica e para antes do trecho removido (o resto vira quadro parado).
Lê <projeto>/fonte/{video.mp4, voz.wav, palavras.json} e grava em <projeto>/media/:
  base.mp4 (30 fps constante, GOP 15), voz.wav, cortes.json, palavras_saida.json (tempo JÁ CORTADO)
"""
import argparse, json, subprocess
import sys as _sys_io
for _s in (_sys_io.stdout, _sys_io.stderr):   # Windows: terminal em cp1252 quebra com ✓ → ⚠
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("projeto"); ap.add_argument("--remover", default="")
ap.add_argument("--pausa", type=float, default=0.32)
ap.add_argument("--antes", type=float, default=0.07); ap.add_argument("--depois", type=float, default=0.12)
ap.add_argument("--cauda", type=float, default=2.8)
a = ap.parse_args()

P = Path(a.projeto); SRC = P / "fonte"; OUT = P / "media"; OUT.mkdir(parents=True, exist_ok=True)
w = json.load(open(SRC / "palavras.json", encoding="utf-8"))
rem = [tuple(map(float, x.split("-"))) for x in a.remover.split(",") if x]
fora = list(rem) + [(p["f"] + a.depois, q["t"] - a.antes) for p, q in zip(w, w[1:]) if q["t"] - p["f"] > a.pausa]
fora.sort(); m = []
for x, y in fora:
    if m and x <= m[-1][1]: m[-1] = (m[-1][0], max(m[-1][1], y))
    else: m.append((x, y))
# última palavra que FICA (ex.: o corte termina numa palavra pela metade "Mois…" → remova com --remover e a cauda
# passa a contar da palavra anterior, sem deixar o áudio removido vazar debaixo da cartela final)
fica = [p for p in w if not any(x <= (p["t"] + p["f"]) / 2 <= y for x, y in rem)] or w
ULT = fica[-1]
m = [(x, y) for x, y in m if x < ULT["f"]]
c, cortes = max(0, w[0]["t"] - 0.15), []
for x, y in m:
    if x > c: cortes.append((c, x))
    c = max(c, y)
DUR_SRC = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(SRC / "video.mp4")],
                               capture_output=True, text=True, encoding="utf-8", errors="replace").stdout)
depois = [x for x, y in rem if x >= ULT["f"]]                                  # trecho removido logo depois da última fala
cortes.append((c, min([DUR_SRC - 0.05, ULT["f"] + max(0.35, a.cauda)] + depois)))   # a cauda real que a gravação tiver
FPS = 30
cortes = [(round(x * FPS) / FPS, round(y * FPS) / FPS) for x, y in cortes if y - x > 0.15]
TOTAL = sum(y - x for x, y in cortes)
FIM_FALA = TOTAL - (cortes[-1][1] - min(ULT["f"], cortes[-1][1]))      # fim da última palavra, no vídeo cortado
PARADO = round(max(0.0, FIM_FALA + max(0.35, a.cauda) - TOTAL), 3)        # o que falta de cauda: último quadro parado

fv, fa = [], []
for i, (x, y) in enumerate(cortes):
    fv.append(f"[0:v]trim={x:.4f}:{y:.4f},setpts=PTS-STARTPTS[v{i}]")
    fa.append(f"[1:a]atrim={x:.4f}:{y:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.006,afade=t=out:st={y - x - 0.006:.4f}:d=0.006[a{i}]")
n = len(cortes)
fc = ";".join(fv + fa) + ";" + "".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]"
tmp = OUT / "_base.mov"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(SRC / "video.mp4"), "-i", str(SRC / "voz.wav"), "-filter_complex", fc,
                "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", str(tmp)], check=True)
# o concat sai com ~29,98 fps; o HyperFrames precisa de fps constante
VF = "fps=30" + (f",tpad=stop_mode=clone:stop_duration={PARADO}" if PARADO > 0.02 else "")
AF = ["-af", f"apad=pad_dur={PARADO}"] if PARADO > 0.02 else []
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-map", "0:v", "-vf", VF, "-c:v", "libx264", "-crf", "16",
                "-g", "15", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(OUT / "base.mp4")], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-map", "0:a", *AF, "-c:a", "pcm_s16le", "-ar", "48000", str(OUT / "voz.wav")], check=True)
tmp.unlink()

so, acc = [], 0.0
for x, y in cortes:
    for p in w:
        if p["t"] >= x - 0.02 and p["f"] <= y + 0.05:
            so.append({"w": p["w"], "t": round(p["t"] - x + acc, 3), "f": round(min(p["f"], y) - x + acc, 3)})
    acc += y - x
json.dump(so, open(OUT / "palavras_saida.json", "w", encoding="utf-8"), ensure_ascii=False)
json.dump([{"de": x, "ate": y} for x, y in cortes], open(OUT / "cortes.json", "w", encoding="utf-8"))
print(f"{n} cortes · {len(so)}/{len(w)} palavras · {acc + PARADO:.1f} s de vídeo (fala até {FIM_FALA:.2f} s · cauda {TOTAL - FIM_FALA + PARADO:.1f} s, {PARADO:.1f} s parado) → {OUT}")
