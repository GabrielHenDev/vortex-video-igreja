# Vórtex Igreja

**Edição de cortes de pregação com IA, dentro do Claude Code** — uma versão do [Vórtex Edição de Vídeo](https://github.com/matheustillimt-tech/vortex-edicao) (MIT © Grupo Vórtex) ajustada para igreja e para Windows.

Você entrega o corte da pregação (MP4) e pede em português; a IA transcreve, escolhe as frases fortes, monta os textos animados ao lado do pregador, o card do versículo, o título da mensagem, a trilha e os efeitos, e entrega o vídeo pronto.

## Começo rápido (primeira vez)

**1. Instale os programas** (uma vez). No Windows, abra o PowerShell e rode:

```powershell
winget install -e --id Git.Git
winget install -e --id OpenJS.NodeJS
winget install -e --id Gyan.FFmpeg
winget install -e --id Python.Python.3.12
```

No mac: `brew install git node ffmpeg python`. Depois instale o **[Claude Code](https://claude.com/claude-code)** (precisa de uma conta Claude) e feche/abra o terminal.

**2. Baixe o Vórtex Igreja como skill do Claude Code** — no Windows, abra o **Git Bash** (vem com o Git):

```bash
git clone https://github.com/GabrielHenDev/vortex-video-igreja.git ~/.claude/skills/vortex-igreja
bash ~/.claude/skills/vortex-igreja/instalar.sh
```

O instalador confere os programas, cria o ambiente Python e baixa o modelo de transcrição em português (~640 MB, só na primeira vez; o primeiro render baixa também o Chrome do HyperFrames, ~570 MB). Sons, trilha, fontes e ícones já vêm no repositório.

**3. Use.** Abra o Claude Code na pasta onde estão os seus cortes e peça:

> edita esse corte de culto: `Corte 1.mp4`. A igreja é a *Nome da Igreja*, Instagram @suaigreja, logo em `logo.png`, Bíblia ARA.

Nome, @, logo e versão da Bíblia só aparecem no vídeo se você informar — a IA nunca inventa. Antes de editar ela mostra o plano (quais textos, em que frase) pra você aprovar. O vídeo sai em `~/vortex-igreja-projetos/<nome>/renders/`.

**Computador:** 8 GB de RAM ou mais. Num i3 com 4 núcleos, um corte de 40 s leva uns 3 a 4 minutos pra renderizar.

## O que muda em relação ao original
- **Modo igreja** ([`guia/IGREJA.md`](guia/IGREJA.md)): o pregador **nunca some**. A cena branca de tela cheia vem desligada e no lugar dela entra a `cena_sobre` (painel de vidro escuro por cima do vídeo, no lado livre). Componentes novos: `versiculo` (card com referência e trecho), `serie` (título e subtítulo do slide da mensagem), `encerramento` (nome da igreja sobre o vídeo escurecido) e `bate_em` (zoom seco no rosto medido naquele segundo, porque o pregador anda pelo palco).
- **Configuração da igreja** no `config.json` (`"igreja"`): nome, logo, instagram, série, tradução da Bíblia e a chave `cena_branca`. Campo null não aparece no vídeo.
- **Windows (Git Bash) sem remendo**, e continua funcionando no mac e no Linux: detecção do Python de verdade (o `python3` do Windows costuma ser o atalho da Store), `.venv/Scripts` ou `.venv/bin` pelo `py.sh`, todos os arquivos lidos e gravados em UTF-8, `npx.cmd` no Windows e HyperFrames com versão fixa (`hyperframes@0.10.63`).
- **Transcrição local por padrão:** Parakeet (via HyperFrames), entende português e roda no computador, sem custo. ElevenLabs continua opcional (`--motor elevenlabs`) e o Whisper local é o último recurso.
- Continua igual: letterings, trilha e efeitos sintetizados, master em −14 LUFS, render rápido com cache, trava de texto.

> O motor de render é o [HyperFrames](https://github.com/heygen-com/hyperframes), open source (Apache 2.0), que transforma HTML em vídeo.

## Instalação (uma vez por máquina)

Precisa de **Node 22+**, **ffmpeg** e **Python 3.9+**. No Windows, rode no **Git Bash**.

```bash
bash vortex-igreja/instalar.sh            # cria .venv/, instala o Parakeet, gera sons, baixa fontes e logos
bash vortex-igreja/instalar.sh --captura  # opcional: captura de tela (puppeteer + Chrome, ~150 MB)
```

Nada é instalado fora da pasta, exceto o modelo Parakeet e o Chrome do HyperFrames, que ficam no cache do usuário.

## Como usar (corte de pregação)

```bash
S=caminho/para/vortex-igreja
export VORTEX_PROJETOS=caminho/para/projetos          # padrão: ~/vortex-igreja-projetos
bash $S/novo_projeto.sh corte1 "cortes/Corte 1.mp4"  # prepara o vídeo e transcreve (Parakeet)
bash $S/py.sh $S/cortar.py $VORTEX_PROJETOS/corte1    # tira respiros (e erros, com --remover)
cd $VORTEX_PROJETOS/corte1
# 1) meça o rosto do pregador e leia o slide (guia/IGREJA.md)
# 2) preencha config.json → "igreja" e escreva a LINHA DO TEMPO no build.py
bash $S/py.sh build.py                                # roda checa_texto, checa_ritmo e checa_igreja
HYPERFRAMES_SKIP_SKILLS=1 npx -y hyperframes@0.10.63 lint
HYPERFRAMES_SKIP_SKILLS=1 npx -y hyperframes@0.10.63 snapshot --at 2,10,30 --no-end --describe false -o snap
bash $S/py.sh render_rapido.py -o renders/v1.mp4 --workers 2
```

No Claude Code, peça em português: *"edita esse corte de culto: cortes/Corte 2.mp4"*.

### Componentes do modo igreja

```python
cn = carrega_cenas()                                   # cenas.py + igreja.py
cn.rosto_em(23.5, 1108, 550)                           # onde está o rosto no segundo 23,5
cn.bate_em(W("cai"), 880, 550)                         # zoom seco em volta do rosto daquele segundo
cn.serie(0.3, 3.5, "OIDA", "Experiência com Deus que Desfaz Traumas")
i = cn.cena_sobre(de, ate, "Transformação <em>real</em>", passos=1)   # painel no lado livre
cn.no_plano(i, f'<div style="position:absolute;left:{cn.XP(0)-300:.0f}px;top:300px">…</div>')
cn.versiculo(W("vejam nosso"), "Romanos 12:2", "Transformai-vos pela renovação da vossa mente")
cn.encerramento(2.6)                                   # nome da igreja (+ logo e @ se houver)
```

## O que ela faz

| Etapa | Como |
|---|---|
| Transcrição palavra a palavra | Parakeet local (padrão, grátis); ElevenLabs Scribe opcional; Whisper local como último recurso |
| Corte de erros e respiros | lê a fala, fica sempre com a **última tentativa** quando você repete, tira pausas > 0,3 s |
| Motions ancorados na fala | cada efeito entra na palavra exata (`W("frase")`), com saída animada |
| Motions **ilustrados** | pílula com logo real, ícone que se desenha, card com print ou gravação de tela, prompt digitando, demonstração com cursor, parede de thumbnails, objeto 3D, moldura HUD |
| Prints e gravações de tela | abre páginas sozinha num Chrome isolado, tira print ou grava seguindo um roteiro de cliques |
| Zoom inteligente | zoom na tela com a sua câmera em janelinha, sem zoom e sem aparecer duplicada; círculo limpo em número da tela |
| Som | kit de efeitos e trilha **sintetizados** (sem direitos autorais), master em −14 LUFS |
| Render rápido | só os trechos com motion passam pelo navegador, em paralelo e com cache. Um ajuste refaz só o trecho alterado |
| **Princípios de motion** | o motion não transcreve a fala: adjetivo vira prova, cena é objeto em passos com check, ao lado do rosto só logo, número e inscrição ([`guia/MOTIONS.md`](guia/MOTIONS.md)) |
| **Trava de texto** | `checa_texto.py` roda no fim do build e recusa palavra vazia e frase copiada da transcrição |
| **Kit igreja** | `cena_sobre` (painel por cima do vídeo, pregador visível), `versiculo`, `serie`, `encerramento`, `bate_em`, trava `checa_igreja` ([`guia/IGREJA.md`](guia/IGREJA.md)) |
| **Kit de cenas** | cena branca (desligada no modo igreja) com câmera virtual correndo, gráfico que enche como água, celular com conversa e notificação, terminal digitando, barras, pontos, chip riscado, lettering do gancho, lower third, zoom seco centrado no rosto, checagem de ritmo |
| **B-roll grátis** | busca e baixa b-roll do Pexels sozinha (`scripts/broll_pexels.py`) e põe em tela cheia ou num card (`broll()`) |
| **Webcam fixa** | na gravação com a webcam dentro da tela, o zoom não amplia a webcam: ela fica parada e inteira por cima |
| **Seu design system** | os motions já vêm treinados com regras de ritmo e estética; cor de destaque e fonte no `config.json` (`marca`), o resto no CSS |

## O processo em 9 etapas

**Referência → Memória → Gravação → Transcrição → Cortes de erros → Planejamento de motions → Edição → Renderização → Organização e postagem.**

Não existe prompt mágico: a skill segue cada etapa sempre do mesmo jeito, você aprova o plano antes da edição, e toda correção sua vira regra no [`guia/APRENDIZADOS.md`](guia/APRENDIZADOS.md). A cada vídeo ela erra menos. Detalhe de cada etapa no [`SKILL.md`](SKILL.md).

## Novidades (novembro/2026)

- **[Referência](guia/REFERENCIA.md):** `bash scripts/referencia.sh <link do YouTube>` baixa o vídeo, calcula o score (views ÷ inscritos), puxa a transcrição e monta folhas de quadros. O Claude analisa a estrutura e a edição e adapta ao seu design system, sem copiar.
- **[Memória](guia/APRENDIZADOS.md):** regras aprendidas em dezenas de vídeos (motion no fim da fala, zoom sem mexer o rosto, círculo vermelho, cortes que não comem palavra, voz sem tratamento pesado) e o lugar onde entram as suas.
- **Gravando com iPhone:** conversão do HDR sem lavar a pele ([`guia/GRAVACAO.md`](guia/GRAVACAO.md)).

## Novidades (outubro/2026)

- **[Princípios de motion](guia/MOTIONS.md):** o texto na tela nunca repete a fala. Palavra vazia não vai pra tela, adjetivo vira prova (contador, gráfico, chip riscado), cada cena é um objeto em 3 a 5 passos com a câmera correndo e check no fim, ao lado do rosto só logo, número e inscrição, letterings só nas frases-chave do início, lower third no nome, painéis quando a explicação é um mecanismo prático, e a tela que a pessoa mostra fica sem motion.
- **`checa_texto.py`:** trava que roda no fim do `build.py`. Fala citada de propósito (prompt, pergunta do público) vai com `class="fala-ok"`.
- **Kit de cenas (`modelo/cenas.py` + `cenas.css`), opcional:** `cn = carrega_cenas()` no `build.py` e use `cn.cena`, `cn.agua`, `cn.term`, `cn.cel`/`cn.bolhas`/`cn.notif`, `cn.barras`, `cn.pontos`, `cn.risca`, `cn.letreiro`, `cn.lower_third`, `cn.broll`, `cn.bate` e `cn.checa_ritmo`. Sem mídia própria: ícone é emoji (ou o seu PNG em `midia/icones/`), logos e avatar entram por parâmetro.
- **Zoom no rosto sem mexer o rosto:** `cn.bate()` dá o zoom em volta do centro do rosto (`"rosto": [x, y]` no `config.json`), com escala de no máximo 1,10.
- **Webcam fixa (`modelo/webcam_fixa.py`):** zoom de câmera dentro da tela não leva mais a webcam junto. Lê o retângulo da webcam e os trechos de tela do `config.json`.
- **B-roll grátis pelo Pexels (`scripts/broll_pexels.py`).**
- **[Guia de gravação](guia/GRAVACAO.md):** câmera e tela em arquivos separados com o plugin Source Record do OBS.
- **Render rápido:** clip que começa antes do trecho é cortado no início (antes ficava visível fora de hora); trechos de no máximo 90 s (não enche o disco); quadro extra do fim aparado.
- **Som de "deu certo"** (`check.wav`) no kit sintetizado.

## B-roll

- **Recomendado: Pexels, grátis.** Crie a chave em [pexels.com/api](https://www.pexels.com/api/) e cole no `.env` (`PEXELS_API_KEY=...`). O Claude busca e baixa sozinho quando a fala pede uma imagem ("cidade", "dinheiro", "escritório"), com o termo em inglês, que dá mais resultado:
  ```bash
  bash $S/py.sh $S/scripts/broll_pexels.py "city night" -o midia/broll -n 2
  ```
  Ele escolhe o arquivo HD mais próximo de 1920×1080 (ou 1080×1920 com `--orientacao portrait`) e grava `creditos.json` com autor e link. O Pexels recomenda o crédito, mas não exige.
- **Avançado: b-roll gerado por IA** (Higgsfield ou similares). É pago e mais trabalhoso; vale quando não existe imagem de banco pro que a fala pede. Dá pra plugar pela API do provedor escolhido: gere o clipe, salve em `midia/` e use o mesmo `cn.broll()`.

## Seu design system

Os motions já vêm treinados com regras de ritmo e estética (densidade, saída animada, sons discretos, cena no fim do raciocínio). A identidade é sua:
- `config.json` → `"marca": {"destaque": "#1d7cf2", "fonte": "Inter"}`: a cor de destaque das cenas e a fonte;
- `estilo.css` (vidro escuro, câmera, zoom) e `cenas.css` (cena branca, objetos): cores, raios, sombras e tamanhos;
- a sua logo entra como imagem ou SVG nos componentes que recebem `logo_html` (lower third, terminal, conversa).

## Estrutura

```
SKILL.md              instruções pro Claude Code
guia/ESTILO.md        as regras de estilo (o que vira qual motion, densidade, som, armadilhas)
guia/MOTIONS.md       os princípios de motion (o que NÃO vira motion; vale mais que a tabela do ESTILO)
guia/GRAVACAO.md      como gravar: câmera e tela separadas (OBS + Source Record), enquadramento, fala
guia/IGREJA.md        regras dos cortes de pregação (modo igreja)
py.sh                 roda scripts com o Python do .venv (Windows, mac, Linux)
acha_python.sh        acha um Python 3.9+ de verdade (usado pelo instalar.sh)
instalar.sh           instala tudo (uma vez)
novo_projeto.sh       cria o projeto de um vídeo
transcrever.py        1) prepara a gravação e transcreve
cortar.py             2) corta erros e respiros
modelo/build.py       3) a edição: ferramentas + LINHA DO TEMPO
modelo/ilustra.py     motions ilustrados
modelo/cenas.py       kit de cenas e demonstrações (+ cenas.css)
modelo/igreja.py      kit igreja: cena_sobre, versiculo, serie, encerramento, bate_em (+ igreja.css)
modelo/checa_texto.py trava contra motion que transcreve a fala
modelo/webcam_fixa.py zoom de câmera dentro da tela sem ampliar a webcam
scripts/broll_pexels.py  b-roll grátis do Pexels
modelo/render_rapido.py  4) render rápido com cache + master
captura/capturar.mjs  print e gravação de tela de páginas públicas
sons/gerar_sons.py    kit de efeitos e trilha, sintetizados
exemplos/vinheta/     vinheta do canal + música eletrônica sintetizada
```

## Sons incluídos (`sons/kit/`)

Todos sintetizados por código (`sons/gerar_sons.py`, semente fixa) — sem direitos autorais de terceiros, livres pra usar nos vídeos.

| Arquivo | O que é | Onde entra |
|---|---|---|
| `trilha.wav` | trilha de fundo: pad grave + pulso leve, 100 bpm, 4,5 min, sem melodia | o vídeo todo, volume 0,16 por baixo da voz |
| `whoosh.wav`, `whoosh_curto.wav`, `swish.wav` | passagem de ar | entrada/saída de lettering, painel e card |
| `impacto_grave.wav` | batida grave | zoom seco na palavra forte |
| `check.wav` | confirmação | o ✓ do painel |
| `clique.wav`, `clique2.wav` | clique | passos do painel, cursor |
| `digitacao_*.wav`, `contador_*.wav` | teclado / contador | texto digitando, número subindo |

Já vêm no repositório; o `instalar.sh` só gera de novo se a pasta estiver vazia.

## Créditos e licenças

- **Baseado no [Vórtex Edição de Vídeo](https://github.com/matheustillimt-tech/vortex-edicao)**, MIT © Grupo Vórtex (veja `LICENSE`, mantida como no original). As mudanças do modo igreja e de Windows seguem a mesma licença MIT.
- [HyperFrames](https://github.com/heygen-com/hyperframes) (Apache 2.0) e [GSAP](https://gsap.com) são baixados na hora de renderizar.
- Fonte [Inter](https://rsms.me/inter/) (OFL, licença em `fonts/OFL-Inter.txt`) e ícones [Simple Icons](https://simpleicons.org) (CC0) vêm incluídos em `fonts/` e `logos/`; o ícone do Codex é baixado na instalação.
- As logos de empresas pertencem aos seus donos. Use-as só pra se referir ao produto de que você está falando.
- Os efeitos e a trilha em `sons/kit/` foram gerados por código (sem direitos de terceiros).
- B-roll do [Pexels](https://www.pexels.com/license/) segue a licença do Pexels (uso grátis, crédito recomendado); o script só baixa pra sua máquina.
