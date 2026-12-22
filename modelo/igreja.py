# KIT IGREJA · Vórtex Igreja — cortes de pregação (sobre o Vórtex Edição, MIT © Grupo Vórtex)
#
# Não é importado direto: o build.py liga com  cn = carrega_cenas()  (cenas.py + este arquivo, no mesmo espaço).
# Usa as ferramentas do build.py e do cenas.py (clip, sfx, _som, JS, HTML, W, mostra, corre, check, selo, riscavel...).
#
#   rosto_em(t, x, y)                       → anota onde está o rosto do pregador no segundo t (px de 1920×1080)
#   bate_em(t, x, y, s=1.10)                → zoom seco na palavra forte em volta do rosto DAQUELE momento (o pregador anda)
#   cena_sobre(de, ate, titulo, plano, passos, lado=None) → a "cena" da igreja: painel de vidro escuro POR CIMA do vídeo,
#                                             no lado oposto ao pregador; o vídeo continua (escurecido e desfocado só
#                                             no lado do painel). Mesmos objetos da cena branca: riscavel/risca, corre, selo/check.
#   XP(k, dx=0)                             → x (px) do centro do passo k DENTRO do último painel (use no plano do cena_sobre)
#   versiculo(t, ref, texto="", ate=None)   → card de vidro com a referência na cor de destaque e o texto revelado palavra
#                                             a palavra (texto vazio = só a referência). Não passa pela trava de fala.
#   serie(de, ate, titulo=None, subtitulo=None) → lower third da mensagem/série (padrão: config.json → igreja.serie)
#   encerramento(dur=2.6)                   → cartela final sobre o vídeo escurecido: nome da igreja (+ logo e instagram se houver).
#                                             Entra só DEPOIS da última palavra (FIM_FALA); a cauda vem do cortar.py --cauda (padrão 2,8 s)
#   checa_igreja()                          → avisa sobreposição de painéis no mesmo lado e painel em cima do rosto
#
# Configuração (config.json → "igreja"): nome, logo, instagram, serie {titulo, subtitulo}, biblia, cena_branca (false).
# Campo null não aparece no vídeo. Nunca invente nome, @ ou versão da Bíblia: deixe null até a igreja confirmar.
# Regras de uso: guia/IGREJA.md
import html as _html

IG = {"nome": None, "logo": None, "instagram": None, "serie": {"titulo": None, "subtitulo": None}, "biblia": None, "cena_branca": False}
IG.update({k: v for k, v in (CFG.get("igreja") or {}).items() if not k.startswith("_")})
CENA_BRANCA = bool(IG.get("cena_branca"))
ROSTOS = []        # (t, x, y) medidos
PAINEIS = []       # (de, ate, lado, x0, x1, nome, y0, y1) — tudo que entra por cima do vídeo
_PAINEL = {"w": 820}
FIM_FALA = max((p["f"] for p in PAL), default=0.0)   # fim da última palavra no vídeo cortado (a cartela final só entra depois)

def _esc(s):
    return _html.escape(str(s), quote=False)

# ---------- cena branca: desligada por padrão (esconde o pregador) ----------
_cena_branca = cena
def cena(de, ate, *a, **k):
    if not CENA_BRANCA:
        raise SystemExit("build: a cena branca está DESLIGADA (config.json → igreja.cena_branca = false), porque esconde o pregador.\n"
                         "       Use cn.cena_sobre(de, ate, titulo, plano, passos) — mesmos objetos, por cima do vídeo —\n"
                         "       ou ligue a opção pondo \"cena_branca\": true no config.json do projeto.")
    return _cena_branca(de, ate, *a, **k)

# ---------- onde está o pregador ----------
def rosto_em(t, x, y):
    """Anota o rosto do pregador no segundo t (meça num quadro com grade: guia/IGREJA.md)."""
    ROSTOS.append((t, x, y))

def bate_em(t, x, y, s=1.10):
    """bate() com o rosto medido naquele trecho: o rosto só cresce, não anda (escala máx. 1,10)."""
    global ROSTO
    ROSTOS.append((t, x, y))
    ROSTO = (x, y)
    bate(t, s)

def rosto_x(t):
    """x do rosto mais perto (no tempo) de t; sem medida, o "rosto" do config.json."""
    if not ROSTOS: return ROSTO[0]
    return min(ROSTOS, key=lambda r: abs(r[0] - t))[1]

def _lado(de, ate, lado, rx):
    if lado in ("esq", "dir"): return lado
    x = rx if rx is not None else rosto_x((de + ate) / 2)
    return "esq" if x >= 960 else "dir"

def _veu(de, ate, lado, borda, forte=.72):
    """Escurece e desfoca SÓ o lado do painel (máscara que some antes do pregador). borda = x (px) onde o véu acaba."""
    f0, f1 = (borda - 120, borda) if lado == "esq" else (borda, borda + 120)
    dirc = "to right" if lado == "esq" else "to left"
    a, b = (f0, f1) if lado == "esq" else (1920 - f1, 1920 - f0)
    grad = f"linear-gradient({dirc},rgba(4,5,9,{forte}) 0px,rgba(4,5,9,{forte * .8:.2f}) {a}px,rgba(4,5,9,0) {b}px)"
    mask = f"linear-gradient({dirc},#000 0px,#000 {a}px,transparent {b}px)"
    i = nid("veu")
    HTML.append(f'<div class="clip ig-veu" data-start="{r3(de)}" data-duration="{r3(ate - de)}" data-track-index="9">'
                f'<div class="in" id="{i}" style="background:{grad};-webkit-mask-image:{mask};mask-image:{mask}"></div></div>')
    JS.append(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:.4,ease:"power2.out"}},{r3(de)});'
              f'tl.to("#{i}",{{opacity:0,duration:.3,ease:"power2.in"}},{r3(ate - .3)});')
    return i

# ---------- cena sobre o vídeo ----------
def XP(k, dx=0):
    """x (px) do centro do passo k dentro do painel do último cena_sobre()."""
    return _PAINEL["w"] / 2 + k * PASSO + dx

def cena_sobre(de, ate, titulo="", plano="", passos=1, fixo="", lado=None, rosto=None, largura=820, altura=660, y=200, longa=False):
    """Painel de vidro escuro por cima do vídeo, no lado oposto ao pregador (que continua visível).
    plano = objetos no plano largo do painel (passo k centrado em XP(k)); corre(i, t, k) anda com a câmera virtual.
    lado = "esq" | "dir" (padrão: o lado livre, pelo rosto medido com bate_em/rosto_em ou rosto=x).
    Chame cena_sobre ANTES de montar o plano com XP() — a largura do painel se ajusta pra não chegar perto do rosto."""
    if ate - de > 7.05 and not longa: aviso(f"cena_sobre de {ate - de:.1f} s (padrão 5 a 7 s; longa=True numa demonstração)", de)
    rx = rosto if rosto is not None else rosto_x((de + ate) / 2)
    lado = _lado(de, ate, lado, rx)
    margem, folga = 70, 250                              # folga = distância mínima entre a borda do painel e o rosto
    livre = (rx - folga - margem) if lado == "esq" else (1920 - rx - folga - margem)
    w = int(min(largura, livre))
    if w < 560: aviso(f"cena_sobre: só {w}px livres ao lado do pregador (x={rx}); escolha outro trecho ou lado", de); w = max(w, 480)
    _PAINEL["w"] = w
    x0 = margem if lado == "esq" else 1920 - margem - w
    x1 = x0 + w
    PAINEIS.append((de, ate, lado, x0, x1, "cena_sobre", y, y + altura))
    _veu(de, ate, lado, x1 + 40 if lado == "esq" else x0 - 40)
    i = nid("sb")
    tt, tempos, azs = _titulo(titulo, de - 8.0) if titulo else ("", None, [])
    HTML.append(f'<div class="clip ig-sobre" data-start="{r3(de)}" data-duration="{r3(ate - de)}" data-track-index="10">'
                f'<div class="in" style="left:{x0}px;top:{y}px;width:{w}px;height:{altura}px" id="{i}">'   # id por último: no_plano() procura id="…">
                f'<div class="cn-plano" style="width:{max(1, passos) * PASSO + w}px;height:{altura}px">{plano}</div>{tt}{fixo}</div></div>')
    dx = -60 if lado == "esq" else 60
    JS.append(f'tl.fromTo("#{i}",{{opacity:0,x:{dx},scale:.96,filter:"blur(12px)"}},{{opacity:1,x:0,scale:1,filter:"blur(0px)",duration:.5,ease:"power3.out"}},{r3(de)});'
              f'tl.to("#{i}",{{opacity:0,scale:1.03,filter:"blur(12px)",duration:.3,ease:"power2.in"}},{r3(ate - .3)});')
    for j, az in enumerate(azs):
        t = tempos[j] if tempos else de + 0.25 + j * 0.12
        JS.append(f'tl.fromTo("#{i} .cn-w{j}",{{opacity:0,y:6}},{{opacity:1,y:0,duration:.12}},{r3(t - .05)});'
                  f'tl.to("#{i} .cn-w{j}",{{color:"{DESTAQUE if az else "#f4f4f6"}",duration:.3}},{r3(t + .08)});')
    _som("whoosh_curto", de - 0.15, 0.4)
    return i

# ---------- versículo ----------
_LIVRO = ('<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
          'stroke-linejoin="round"><path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5z"/><path d="M4 20.5A2.5 2.5 0 0 0 6.5 23H20v-5"/>'
          '<path d="M12 7v6M9.5 9.5h5"/></svg>')

def versiculo(t, ref, texto="", ate=None, dur=5.0, versao=None, lado=None, rosto=None, x=None, y=690, w=660, fs=46):
    """Card de vidro com a referência (cor de destaque) e o texto revelado palavra a palavra.
    texto = trecho curto e conhecido; vazio = só a referência (quando não há certeza da redação).
    versao = sigla da tradução (padrão: config.json → igreja.biblia; null = não aparece).
    Fica fora da trava de fala (class citacao-ok): é citação, não transcrição.
    y=690 (padrão): abaixo do telão, pra não cobrir o texto do slide."""
    ate = ate if ate is not None else t + dur
    versao = versao if versao is not None else IG.get("biblia")
    rx = rosto if rosto is not None else rosto_x((t + ate) / 2)
    lado = _lado(t, ate, lado, rx)
    if x is None: x = 90 if lado == "esq" else 1920 - 90 - w
    alt = 130 + (max(1, -(-len(texto) * fs * .55 // (w - 92))) * fs * 1.18 if texto else 0)   # altura estimada do card
    PAINEIS.append((t, ate, lado, x, x + w, "versiculo", y, y + alt))
    i = nid("vs")
    pals = texto.split()
    n = len(pals)   # aspas grudadas na 1ª e na última palavra (aspa sozinha não quebra linha)
    corpo = "".join(f'<span class="ig-vw ig-vw{k}">{"“" if k == 0 else ""}{_esc(p)}{"”" if k == n - 1 else ""}</span>' for k, p in enumerate(pals))
    txt = f'<p class="ig-vt citacao-ok" style="font-size:{fs}px">{corpo}</p>' if pals else ""
    ver = f'<span class="ig-vv">{_esc(versao)}</span>' if versao else ""
    cab = f'<div class="ig-vr citacao-ok"><span class="ig-vi">{_LIVRO}</span><b>{_esc(ref)}</b>{ver}</div>'
    HTML.append(f'<div class="clip ig-vs" data-start="{r3(t)}" data-duration="{r3(ate - t)}" data-track-index="7" style="left:{x}px;top:{y}px;width:{w}px">'
                f'<div class="in" id="{i}"><div class="ig-vb"></div>{cab}{txt}</div></div>')
    JS.append(f'tl.fromTo("#{i}",{{opacity:0,y:30,scale:.94,filter:"blur(12px)"}},{{opacity:1,y:0,scale:1,filter:"blur(0px)",duration:.5,ease:"power3.out"}},{r3(t)});'
              f'tl.fromTo("#{i} .ig-vb",{{scaleY:0}},{{scaleY:1,duration:.6,ease:"power3.inOut"}},{r3(t + .15)});'
              f'tl.fromTo("#{i} .ig-vr",{{opacity:0,x:-16}},{{opacity:1,x:0,duration:.4,ease:"power3.out"}},{r3(t + .2)});'
              f'tl.fromTo("#{i}",{{y:0}},{{y:-10,duration:{r3(max(.5, ate - t - .9))},ease:"sine.inOut",immediateRender:false}},{r3(t + .6)});'
              f'tl.to("#{i}",{{opacity:0,scale:1.03,filter:"blur(14px)",duration:.3,ease:"power2.in"}},{r3(ate - .3)});')
    if pals:
        passo = min(.2, 1.8 / len(pals))
        JS.append(f'tl.fromTo("#{i} .ig-vw",{{opacity:0,y:12,filter:"blur(6px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.35,stagger:{r3(passo)},ease:"power2.out"}},{r3(t + .55)});')
    _som("whoosh_curto", t - .12, .35)
    _som("clique2", t + .2, .3)
    return i

# ---------- série / mensagem ----------
def serie(de, ate, titulo=None, subtitulo=None, kicker=None, lado=None, rosto=None, x=None, y=780):
    """Lower third da mensagem (título + subtítulo do slide). Padrão: config.json → igreja.serie; kicker = nome da igreja.
    Campo null não aparece. Use perto do começo, sem bater com o primeiro lettering."""
    s = IG.get("serie") or {}
    titulo = titulo if titulo is not None else s.get("titulo")
    subtitulo = subtitulo if subtitulo is not None else s.get("subtitulo")
    kicker = kicker if kicker is not None else IG.get("nome")
    if not titulo and not subtitulo:
        aviso("serie(): sem título nem subtítulo (config.json → igreja.serie) — nada entra", de); return None
    rx = rosto if rosto is not None else rosto_x((de + ate) / 2)
    lado = _lado(de, ate, lado, rx)
    w = int(min(640, max(len(titulo or "") * 66 * .62, len(kicker or "") * 20 * .8, min(len(subtitulo or ""), 34) * 28 * .52) + 110))   # largura estimada
    if x is None: x = 70 if lado == "esq" else 1920 - 70 - w
    PAINEIS.append((de, ate, lado, x, x + w, "serie", y, y + 230))
    i = nid("se")
    k = f'<div class="ig-sk">{_esc(kicker)}</div>' if kicker else ""
    t1 = f'<div class="ig-sm"><div class="ig-st">{_esc(titulo)}</div></div>' if titulo else ""
    t2 = f'<div class="ig-ss">{_esc(subtitulo)}</div>' if subtitulo else ""
    HTML.append(f'<div class="clip ig-se" data-start="{r3(de)}" data-duration="{r3(ate - de)}" data-track-index="7" style="left:{x}px;top:{y}px">'
                f'<div class="in" id="{i}"><div class="ig-sc citacao-ok"><i class="ig-sl"></i><div>{k}{t1}{t2}</div></div></div></div>')
    JS.append(f'tl.fromTo("#{i} .ig-sc",{{opacity:0,x:-40,clipPath:"inset(0% 100% 0% 0% round 24px)"}},{{opacity:1,x:0,clipPath:"inset(0% 0% 0% 0% round 24px)",duration:.6,ease:"power3.out"}},{r3(de)});'
              f'tl.fromTo("#{i} .ig-sl",{{scaleY:0}},{{scaleY:1,duration:.6,ease:"power3.inOut"}},{r3(de + .2)});'
              + (f'tl.fromTo("#{i} .ig-sk",{{opacity:0,y:8}},{{opacity:1,y:0,duration:.35}},{r3(de + .3)});' if kicker else "")
              + (f'tl.fromTo("#{i} .ig-st",{{yPercent:110}},{{yPercent:0,duration:.6,ease:"power4.out"}},{r3(de + .35)});' if titulo else "")
              + (f'tl.fromTo("#{i} .ig-ss",{{opacity:0,y:10}},{{opacity:1,y:0,duration:.45,ease:"power3.out"}},{r3(de + .6)});' if subtitulo else "")
              + f'tl.to("#{i} .ig-sc",{{clipPath:"inset(0% 0% 0% 100% round 24px)",duration:.4,ease:"power3.in"}},{r3(ate - .42)});')
    _som("whoosh_curto", de - .1, .35)
    _som("swish", ate - .45, .28)
    return i

# ---------- encerramento ----------
_IG_SVG = ('<svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round">'
           '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r=".9" fill="currentColor"/></svg>')

def encerramento(dur=2.6, nome=None, logo=None, instagram=None):
    """Cartela final sobre o vídeo escurecido (nunca tela branca): nome da igreja; logo e @ só se estiverem no config.
    Nunca cobre a fala: começa depois da última palavra (FIM_FALA + 0,15 s). Sem cauda suficiente, o build para."""
    nome = nome if nome is not None else IG.get("nome")
    logo = logo if logo is not None else IG.get("logo")
    instagram = instagram if instagram is not None else IG.get("instagram")
    if not (nome or logo):
        aviso("encerramento(): sem nome nem logo da igreja no config.json — nada entra"); return None
    de, ate = r3(max(DUR - dur, FIM_FALA + 0.15)), DUR
    if ate - de < 1.6:
        raise SystemExit(f"build: só {ate - FIM_FALA:.1f} s de vídeo depois da última palavra ({FIM_FALA:.2f} s): a cartela final cobriria a fala.\n"
                         f"       Rode de novo o cortar.py (padrão --cauda 2.8: usa a cauda da gravação e completa com o último quadro parado).")
    PAINEIS.append((de, ate, "tudo", 0, 1920, "encerramento", 0, 1080))
    i = nid("fim")
    lg = f'<img class="ig-fl" src="{_esc(logo)}">' if logo and (AQUI / logo).exists() else ""
    if logo and not lg: aviso(f"encerramento(): logo não encontrado: {logo}")
    nm = f'<div class="ig-fm"><div class="ig-fn">{_esc(nome)}</div></div>' if nome else ""
    arroba = ("@" + instagram.lstrip("@")) if instagram else ""
    ins = f'<div class="ig-fi">{_IG_SVG}<span>{_esc(arroba)}</span></div>' if arroba else ""
    HTML.append(f'<div class="clip ig-fim" data-start="{r3(de)}" data-duration="{r3(ate - de)}" data-track-index="12">'
                f'<div class="in" id="{i}"><div class="ig-fv"></div><div class="ig-fc citacao-ok">{lg}{nm}<i class="ig-fu"></i>{ins}</div></div></div>')
    JS.append(f'tl.fromTo("#{i} .ig-fv",{{opacity:0}},{{opacity:1,duration:.5,ease:"power2.out"}},{r3(de)});'
              + (f'tl.fromTo("#{i} .ig-fl",{{opacity:0,scale:.7}},{{opacity:1,scale:1,duration:.5,ease:"back.out(1.8)"}},{r3(de + .2)});' if lg else "")
              + (f'tl.fromTo("#{i} .ig-fn",{{yPercent:110}},{{yPercent:0,duration:.6,ease:"power4.out"}},{r3(de + .3)});' if nm else "")
              + f'tl.fromTo("#{i} .ig-fu",{{scaleX:0}},{{scaleX:1,duration:.6,ease:"power3.inOut"}},{r3(de + .6)});'
              + (f'tl.fromTo("#{i} .ig-fi",{{opacity:0,y:12}},{{opacity:1,y:0,duration:.4,ease:"power3.out"}},{r3(de + .8)});' if ins else "")
              + f'tl.fromTo("#{i} .ig-fc",{{scale:1}},{{scale:1.03,duration:{r3(dur)},ease:"none",immediateRender:false}},{r3(de)});')
    _som("whoosh", de - .1, .4)
    return i

# ---------- trava ----------
def checa_igreja():
    """Painéis no mesmo lado ao mesmo tempo e painel perto do rosto medido."""
    prob = 0
    ps = sorted(PAINEIS)
    for a in range(len(ps)):
        for b in range(a + 1, len(ps)):
            A, B = ps[a], ps[b]
            if B[0] < A[1] - .05 and (A[2] == B[2] or "tudo" in (A[2], B[2])):
                aviso(f"igreja: {A[5]} e {B[5]} ao mesmo tempo no mesmo lado", B[0]); prob += 1
    for de, ate, lado, x0, x1, nome, y0, y1 in ps:
        if lado == "tudo": continue
        for t, x, y in ROSTOS:
            if not (de - .2 <= t <= ate): continue
            if y1 < y - 90 or y0 > y + 460: continue           # acima da cabeça ou abaixo dos pés
            m = 140 if y0 < y + 110 else 70                    # na altura do rosto: 140 px · na altura do corpo: 70 px
            if x0 - m < x < x1 + m:
                aviso(f"igreja: {nome} perto do pregador (rosto x={x}, painel {x0}–{x1})", t); prob += 1
    print(f"igreja: {len(ps)} painel(is) por cima do vídeo · {len(ROSTOS)} posição(ões) do rosto · {prob} problema(s)")

_checa_ritmo = checa_ritmo
def checa_ritmo(respiro=8.0):
    _checa_ritmo(respiro)
    checa_igreja()
