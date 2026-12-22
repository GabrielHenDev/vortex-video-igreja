# Cortes de pregação — regras do modo igreja

Leia junto com o [`APRENDIZADOS.md`](APRENDIZADOS.md) e o [`MOTIONS.md`](MOTIONS.md). **Quando discordarem, este arquivo vence nos cortes de culto**: o vídeo é do pregador e da palavra, não do editor.

## O que é diferente de um vídeo de YouTube

- **Plano aberto do palco.** A câmera é fixa e larga: o rosto tem uns 50 px de altura, o slide da mensagem fica atrás e o palco tem mesa, plantas, instrumentos e a logo da igreja num canto.
- **O pregador anda.** Ele atravessa o palco em poucos segundos. Uma medida só do rosto (`"rosto"` no config) não serve: meça o rosto **no segundo de cada efeito**.
- **O pregador nunca some.** Nada de tela cheia por cima dele. A cena branca (`cn.cena`) vem **desligada** (`config.json → igreja.cena_branca = false`) e o build para com uma mensagem se ela for usada. No lugar dela, use `cn.cena_sobre`.
- **O slide é fonte de verdade.** O título da mensagem, o subtítulo e as referências bíblicas saem do slide, lidos num recorte em resolução cheia. Não escreva de memória.

## Antes de editar: meça

1. Tire uma folha de quadros com grade do `media/base.mp4` nos segundos em que vai entrar efeito (grade de 100 px):
   ```bash
   ffmpeg -ss 12.9 -i media/base.mp4 -frames:v 1 -vf "drawgrid=w=100:h=100:c=red@0.6:t=2" grade.png
   ```
   Anote `(segundo, x do rosto)`. O y do rosto quase não muda (uns 540–560 px no plano aberto).
2. Leia o slide num recorte ampliado (título, subtítulo e referências):
   ```bash
   ffmpeg -ss 30 -i fonte/video.mp4 -frames:v 1 -vf "crop=760:300:580:330,scale=1520:-1" slide.png
   ```
3. No `build.py`, registre as medidas com `cn.rosto_em(t, x, y)`. O `bate_em`, o `cena_sobre`, o `versiculo` e a `serie` escolhem o lado livre por elas, e o `checa_ritmo()` avisa painel perto do pregador.

## Componentes

| Função | Quando | Regras |
|---|---|---|
| `cn.letreiro(...)` | gancho e frases-chave do começo | 2 a 5 palavras do núcleo, no **muro escuro** ao lado do slide (nunca em cima do slide claro), lado oposto ao pregador |
| `cn.bate_em(t, x, y)` | palavra forte | zoom seco de no máximo 1,10 em volta do rosto **daquele segundo** |
| `cn.serie(de, ate, titulo, subtitulo)` | perto do começo, antes ou depois do 1º lettering (nunca junto) | texto do slide; 3 a 5 s; canto inferior do lado livre; se o pregador estiver atravessando o palco, encurte |
| `cn.cena_sobre(de, ate, titulo, plano, passos)` | no fim de um raciocínio (5 a 7 s) | painel de vidro escuro no lado livre; o vídeo continua, escurecido e desfocado só desse lado; objetos em passos (`riscavel`/`risca`, `corre`, `selo`/`check`); posicione os objetos com `cn.XP(k)` |
| `cn.versiculo(t, ref, texto)` | quando o slide ou a fala cita um versículo | referência exata do slide; texto **curto e conhecido**; sem certeza da redação, passe só a referência (`texto=""`); a sigla da tradução vem de `igreja.biblia` (null = não aparece) |
| `cn.encerramento(dur=2.6)` | depois da **última palavra** | nome da igreja sobre o vídeo escurecido; logo e @ só se estiverem no config. **Nunca cobre a fala:** começa em `cn.FIM_FALA + 0,15 s` (o build para se não houver cauda). A cauda vem do `cortar.py --cauda 2.8` (padrão): usa o que a gravação tem depois da última palavra e completa com o último quadro parado |

Texto do versículo, do slide e o nome da igreja não são fala: o kit marca com `class="citacao-ok"` e a trava `checa_texto.py` não reclama.

## Ritmo de um corte de 30–70 s

- **Começo (0–15 s):** `serie` + 3 a 4 letterings com `bate_em` na palavra forte.
- **Meio:** uma `cena_sobre` no fim do raciocínio principal.
- **Segunda metade:** `versiculo` (se houver referência no slide) e um push-in lento (`zoom(..., 1.18, pip=False, lento=True)`) no pregador.
- **Fim:** `encerramento`, só depois da última palavra. A frase final do pregador (o arremate) fica limpa: nenhum painel ou versículo passa de `cn.FIM_FALA`.
- Dois painéis nunca ficam no mesmo lado ao mesmo tempo (`checa_igreja()` avisa). Entre um painel e outro, pelo menos 0,3 s.
- O telão fica no centro do quadro (x≈455–1445, y≈100–665 no palco da ICB). Card de versículo **abaixo do telão** (`y=690`) ou no muro escuro; lettering no muro escuro à esquerda (x≈60) ou à direita (x≈1505), nunca por cima do texto do slide.
- Corte longo (60 s ou mais): uma `cena_sobre` a cada 20–30 s, no máximo; o resto é pregador + letterings + zoom.

## A última frase é do pregador

- O arremate ("as pessoas vejam Deus na nossa vida") é o momento mais forte do corte: nada escurece, borra ou cobre a tela enquanto ele fala.
- O `cortar.py` guarda a cauda da gravação depois da última palavra (`--cauda`, padrão 2,8 s); se a gravação acabar antes, o último quadro fica parado embaixo da cartela.
- Use `cn.FIM_FALA` pra terminar o versículo e o push-in antes da cartela.
- Trecho que termina numa palavra pela metade ("Mois…"): remova com `--remover ini-fim`. A cauda passa a contar da última palavra que fica e para antes do trecho removido, então o áudio cortado não vaza embaixo da cartela.

## Nunca invente

- Nome do pregador, @ do Instagram, logo, cores e versão da Bíblia ficam **null** até a igreja mandar. Campo null não aparece no vídeo.
- Título e subtítulo vêm do slide daquele corte (cada corte passa os seus em `cn.serie(...)`).
- Versículo: só trecho que você tem certeza da redação, e liste no relatório pra igreja conferir na tradução dela.

## Som

- A trilha sintetizada fica no vídeo todo, baixa (0,16), e o master em −14 LUFS. A pessoa gostou: não troque sem pedir.
- Efeitos secos e discretos (`whoosh_curto`, `swish`, `clique2`, `check`). Nada de impacto forte em momento de oração.

## Checklist antes do render

1. `checa_texto`: 0 problema · `checa_ritmo`: 0 · `checa_igreja`: 0.
2. `npx -y hyperframes@0.10.63 lint`: 0 erro.
3. Snapshot nos segundos de cada painel: **o pregador aparece inteiro**, nada em cima do rosto, texto legível, lettering fora do slide claro.
4. `render_rapido.py --workers 2` (pouca RAM) e conferir duração, resolução, áudio e 3–4 quadros do arquivo final.
