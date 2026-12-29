# A Media Cronômetro — versão melhorada v1.2.0

Cronômetro e relógio para apresentação (telão / projeção), com pré-visualização
(PVW), captura de câmera/placa 1920×1080, textos de aviso, dia da semana e
tradução de avisos em 7 idiomas.

## O que há neste pacote

- `A_Media_Cronometro` — executável **Linux** compilado (este computador é
  Linux; o binário **não** é um .exe de Windows — ver "Versão para Windows").
- `A_Media_Cronometro.py` — código-fonte melhorado (v1.2.0).
- `A_Media_Cronometro.original.py` — código original, sem alterações, para referência.
- `requirements.txt` — dependências Python.
- `build_windows.bat` — script para gerar o .exe (rodar num Windows).
- `build_mac.sh` — script para gerar a versão Mac (rodar num Mac).
- Este `README.md`.

## Novidade da v1.8.1 (sobre a v1.8.0) — entrega Mac

**Mesma v1.8.0 no macOS, motor GPU ligado por padrão também no
Mac** (Alan confirmou o GPU no Windows e pediu a mesma versão no
Mac, perfeita). OpenGL 3.3 core roda no macOS (depreciado, mas
presente) e a reserva CPU automática é a mesma do Windows.

- **VAO próprio** na superfície GPU: o core profile do macOS é
  estrito e recusa desenhar sem VAO (drivers Windows aceitam).
- **Formatos RGB empacotados do AVFoundation** (BGRA/ARGB/RGBA/
  RGBX/BGRX/XRGB/XBGR) direto para textura, com troca R/B no
  shader — sem `toImage()` por frame quando o Mac entrega RGB.
- **Migração de settings:** Mac que rodou a v1.8.0 gravou
  `gpu_monitor_b=false` pelo padrão antigo (GPU só Windows);
  settings de versão <1.8.1 no Mac nasce com GPU ligada.
  Desligar na caixa **Motor GPU** depois grava e passa a valer.
- Reverificado sem mudança: telão estendido sem apagar o painel
  (janela sem moldura na geometria da tela externa, nunca
  `showFullScreen`), abertura maximizada/layout 1440×900 sem
  corte, câmera FaceTime com permissão explícita
  (`QCameraPermission` + descrições no Info.plist + assinatura
  ad-hoc no workflow), logo embutido e ícone `logo.icns`.
- Primeira abertura no Mac: botão direito > **Abrir**
  (Gatekeeper, app não notarizado). Prova final do render GPU é
  no MacBook/telão do Alan; se cair p/ "motor CPU (reserva)",
  foto da tela com o diagnóstico.

## Novidade da v1.8.0 (sobre a v1.7.4) — entrega Windows

**Motor GPU do Monitor B, estilo vMix/OBS** (Alan autorizou a
mudança de arquitetura: fluidez ainda picotada em produção máxima
e resolução degradada pelo modo adaptativo).

- PVW e telão apresentam a cena em **OpenGL 3.3**: os planos YUV
  dos vídeos/câmera (NV12, YUV420P/422P, P010/10-bit, YUYV/UYVY)
  viram **texturas** e o shader faz conversão de cor (BT.601/709/
  2020, faixa limitada/cheia), crop/fit, rotação de celular,
  formas (círculo/quadrado/vertical) e a composição das camadas.
  Sem conversão YUV->RGB, sem escala e sem composto QImage na CPU.
- **Sem queda adaptativa de resolução** no motor GPU: nitidez
  cheia sempre. O mesmo motor escala com a placa — Iris Xe
  integrada no notebook atual ou RTX dedicada num PC robusto,
  sem configuração.
- Todas as funções do Monitor B preservadas: mosaico com
  sequências/loop/troca de posição/desligar vertical/foto em
  sequência/texto, câmera, vídeo de fundo, vídeo sobre, fila,
  overlays de cronômetro/relógio/texto, blackout, desligar tela
  e roteamento.
- **Reserva automática:** o motor CPU anterior continua inteiro.
  Se o contexto/shader falhar, a apresentação parar ou a tela
  ficar preta com vídeo claro (watchdog de luminância), volta
  sozinho ao motor CPU e avisa. Caixa **Motor GPU** nos controles
  do Monitor B liga/desliga (preferência salva); diagnóstico
  mostra motor GPU/CPU, fps e p95.
- Prova final é no notebook/telão do Alan (headless não tem GL).

## Novidade da v1.7.4 (sobre a v1.7.3) — entrega Windows

**Produção máxima no Monitor B** (Alan: vários vídeos verticais
carregados, frames retardados/picados). Medição da v1.7.3: cada
vertical acordava o motor separadamente — 60 apresentações/s
fora de fase para fontes de 30 fps, com composto escalado +
texto de overlay + PVW + telão na GUI a cada uma.

- **Pacing sincronizado:** as verticais (e câmera/fundo/vídeo
  sobre) apresentam **juntas no ritmo da fonte** (~30/s,
  deadline preciso, sem rajada de recuperação). Medido: p50
  33,5 ms, p95 34,6 ms com 2×1080x1920 defasadas.
- **Composto direto:** canvas do motor 1:1 + overlay
  **cacheado** (texto só re-renderiza quando muda; sem overlay
  o canvas vai direto, zero cópia). PVW em meia taxa quando o
  telão está aberto — telão tem prioridade.
- **Modo produção adaptativo automático:** se o p95 de
  apresentação ou o custo da GUI estourarem, o canvas interno
  cai para 75% e depois 50% (fluidez primeiro) e volta sozinho
  quando folgar. Diagnóstico mostra fps, p95, descartes e o
  nível do modo produção.
- Buffers de conversão reutilizados; threads dos motores em
  prioridade alta.

## Novidade da v1.7.3 (sobre a v1.7.2) — entrega Windows

**Revisão profunda da reprodução do Monitor B** (pedido do Alan:
tudo liso, sem micro-travamentos — mosaico, câmera, vídeo da
captura e fila ＋Vídeos, verticais e horizontais). Gargalos
medidos e corrigidos:

- **Motores acordam no frame:** antes só processavam no timer
  de 33 ms — frame que chegava logo depois do tick esperava
  até 33 ms (jitter de apresentação). Agora o frame acorda o
  motor na hora; o timer é só rede de segurança.
- **Cadência alinhada à fonte:** o teto de 25 fps p/ vídeo
  1080p30 descartava 1 a cada 6 frames (engasgo ritmado) e o
  aceite punia jitter de chegada. Agora 30 fps inteiros até
  1080p (25 a 1440p, 20 a 4K) com aceite por balde de fichas.
- **Captura mais leve:** frame da câmera/vídeo ≤1280x720
  (era 1600x900, ~8-14 ms/frame de conversão), composto ao
  vivo 1280x720 sem suavização (cena estática segue
  1920x1080), PVW/telão só redesenham com cena nova.
- **Conversão por planos** desenhando já no stride de saída
  (sem loop Python linha a linha); mosaico compõe só a
  vertical que mudou.
- **Câmera negociada** ≤1920x1080 ~30 fps em formato YUV
  (o padrão do driver pode ser 4K/60/MJPEG e saturar tudo).
- **Diagnóstico discreto** nos controles do Monitor B: fps
  real entregue + frames descartados, p/ conferir no teste.

## Novidade da v1.7.2 (sobre a v1.7.1) — entrega Windows

Alan testou a v1.7.1: vídeos verticais fluem, mas **repetir em
sequência/loop ainda não funcionava**; **câmera e vídeo da
captura travando/lentos**; dígitos do cronômetro do Monitor B
espalhados; botões de cor do Monitor C não encontrados.

- **Sequência/loop de verdade:** nunca mais loop nativo do
  backend Windows (ele reiniciava sozinho sem avisar o fim e a
  posição pulava o limiar). Agora quem repete/avança é o
  programa, com watchdog de 100 ms lendo posição/duração/
  estado de cada vertical (fim, posição no fim, posição que
  voltou, player parado no fim). Provado com vídeos reais
  curtos tocando até o fim: 1º → 2º → volta ao 1º.
- **Câmera e vídeo da captura leves:** câmera saiu da thread
  da interface (convertia frame cheio + cópia a cada frame) e
  entrou no motor da captura (mailbox, redução por planos,
  teto de fps por pixels), igual ao mosaico; vídeo da captura
  idem. Composição da captura a ~30x/s também só com câmera.
- **Dígitos do Monitor B** no mesmo tamanho/visual do
  cronômetro principal, centrados (play foi para a linha de
  cores/zoom).
- **Cores do Monitor C visíveis:** "Cor do dia da semana",
  "Cor da data" e "Cor do relógio" juntos, grandes, logo no
  topo da seção (antes espalhados/escondidos no grid).

## Novidade da v1.7.1 (sobre a v1.7.0) — entrega Windows

Alan testou a v1.7.0: escolhendo dois vídeos na vertical do
Monitor B, eles **não tocavam em sequência nem entravam em
loop**. Causa real encontrada: o tratamento de fim de vídeo
fazia `int(status)` no enum do PySide6 (erro engolido), então o
fim nunca avançava a sequência. Corrigido, com rede de
segurança por posição/duração e proteção contra sinal velho do
vídeo anterior. Nomes claros nos controles: **＋ Vários
vídeos**, **Somente um vídeo em loop**, **Dois vídeos em loop
na sequência** (vira **Vários vídeos...** com 3+) e **Vários
vídeos uma vez (sem loop)**.

**Monitor C:** agora são **12 fundos abstratos mais coloridos**
(ondas, partículas, grade neon, círculos, aurora, linhas,
chuva de pontos, espiral, triângulos, bolhas, faixas
diagonais e caleidoscópio), fundo preto atrás da escrita, com
**velocidade do movimento ajustável** (50-300%, padrão 160%) e
botões de **cor individual do dia, da data e do relógio**.

## Novidade da v1.7.0 (sobre a v1.6.4) — entrega Windows

Pedido do Alan (28/12/2026), em três partes:

1. **Trio alinhado à direita em cada monitor:** em todos os
   controles, **→ Telão / ⏻ Desligar esta tela / Blackout** ficam
   em coluna alinhada sempre do lado direito, mesmo tamanho e
   formato (152px), cada monitor com o seu trio no seu lugar
   (Monitor A: um trio em cada linha de roteamento, com o mesmo
   blackout do A sincronizado). **Cada monitor tem seu blackout
   individual** funcionando — e reprojetar não apaga mais o
   blackout acionado de B/C. A barra superior (INICIAR/PAUSAR/
   ZERAR/BLACKOUT) serve o **Monitor A**; **ABRIR SAÍDAS** abre
   A+B+C e **FECHAR SAÍDAS** fecha A+B+C (resetando blackouts e
   botões de desligar), sem fechar o painel.
2. **Mosaico do Monitor B com setups:** cada insert de vídeo tem
   **fila individual** (＋ Fila: um só em loop, ou vários em
   sequência com loop da fila ou uma vez só; ⏮/⏭ e ✕ fila). As
   3 verticais **trocam de posição** com ◀ ▶ (incluindo a de
   foto) e qualquer uma pode ser **desligada** ("Ligada na
   tela"): 2 na tela dividem metade/metade (639px) e 1 sozinha
   fica em **tela cheia** (1278px), sem distorcer. A vertical de
   foto aceita **várias fotos em sequência** (Fotos… sequência,
   1 a 10 s/foto, ⏸/⏮/⏭) ou **uma estática**, com fundo/texto
   dinâmico como antes. Sem repetir os travamentos: motor em
   thread própria, mailbox sem fila, redução por planos YUV,
   teto de fps por pixels, inserção não-bloqueante, foto
   cacheada e áudio de cada vídeo nascendo mutado.
3. **Monitor C com fundos abstratos:** 7 fundos animados estilo
   Resolume (ondas, partículas, grade, círculos, aurora, linhas,
   chuva de pontos), **fundo preto e discretos** atrás do
   dia/data/hora/texto, com controle de discrição. São gerados
   de forma **procedural** no programa (ciclo visual de ~3,5 min,
   equivalente a loops de 3-4 min) para não pesar o executável
   com 7 arquivos de vídeo; desligado, custo zero.

## Novidade da v1.6.4 (sobre a v1.6.3)

Alan testou e relatou: **"os videos quando inseridos na vertical
estão travando como antes"** — e pediu para poder rodar **qualquer
vídeo, de qualquer resolução e formato** (celular na vertical,
vídeo normal, o programa ajusta sozinho), sem travar nem ficar
lento, com **resolução estável** e **volume/mudo independente
para cada vídeo** do mosaico.

- **Causa medida:** cada frame era convertido **inteiro**
  (1080×1920 = 2,07 milhões de pixels) para aproveitar só a faixa
  de 426×720; vídeo de celular guardado deitado, com rotação nos
  metadados, ainda era **girado em resolução cheia** a cada frame.
  E o teto de ritmo pelo maior lado tratava 1080×1920/1440×2560
  como fonte leve.
- **Correção:** o motor reduz os **planos YUV direto para o
  tamanho da faixa** (rotação aplicada nessa escala barata) e só
  converte para RGB nos 426×720 finais — ~3 ms/frame medido,
  independente da fonte (2160×3840: ~90 ms → ~3,5 ms). Vale para
  YUV420P, NV12/NV21 (decoder por hardware), P010 e HEVC 10-bit
  (YUV420P10, que antes nem aparecia); formato sem esse caminho
  cai no caminho antigo, sem quebrar.
- **Ajuste automático e estável:** o teto de ritmo da faixa é
  calculado pelos **pixels totais** da fonte (até ~720p: ~30 fps;
  1080p/1080×1920: ~25 fps; 1440×2560: ~20 fps; 4K/2160×3840:
  ~15 fps), **definido na inserção e mantido** durante a
  reprodução — a faixa exibida é sempre **426×720**, sem oscilar
  de tamanho/qualidade. Fonte pesada gera o aviso discreto na
  barra de status, com a resolução exibida (ex.: 1080x1920).
- **Som independente por vídeo:** debaixo de cada vídeo há
  **Som 1** e **Som 2**, cada um com seu botão de mudo e volume,
  **nascendo mutado**. Subir o som de um não desmuta o outro;
  trocar um vídeo remuta **só ele**. O volume geral do mosaico
  foi substituído por esses dois controles.

## Novidade da v1.6.3 (sobre a v1.6.2)

Pedido do Alan: **"debaixo de cada botão de telão coloque um botão
independente de desligar aquela tela especifica, esse botão pode
ser amarelo claro e quando acionado ficar vermelho"**.

- Debaixo de **cada** botão **→ Telão** (só cronômetro, só relógio,
  juntos, captura/Monitor B e dia/data/hora/Monitor C) há um botão
  **⏻ Desligar esta tela** em **amarelo claro**.
- Acionado, ele **desliga só aquela tela** e fica **vermelho**
  (**⏻ DESLIGADA — religar**): não mexe nas outras telas, não fecha
  o painel e não para cronômetro, vídeos nem mosaico.
- Acionar de novo **religa aquela tela** no mesmo monitor/roteamento
  (o botão volta ao amarelo). Clicar no **→ Telão** também religa.
- **ABRIR SAÍDAS** religa todas; **FECHAR SAÍDAS** fecha todas e
  volta todos os botões ao amarelo. O blackout de cada saída é
  respeitado ao religar (religar não desfaz blackout).

## Novidade da v1.6.2 (sobre a v1.6.1)

Alan testou e relatou: **"ao carregar um video pelo botão + videos,
o video fica travando e demora para carregar"**. Corrigido no mesmo
espírito do motor do mosaico — nada pesado na thread da interface:

- **Causa principal:** ao clicar em **＋ Vídeos**, a duração de
  **todos** os vídeos da fila era sondada na hora, bloqueando a
  interface (até ~1,2 s por arquivo) e competindo com o player que
  estava abrindo o mesmo arquivo. Agora a duração é sondada de
  forma **assíncrona e escalonada** (um arquivo por vez, nunca com
  vídeo carregando/tocando); a timeline completa sozinha.
- **Frames fora da interface:** a conversão de cada frame do vídeo
  de fundo e do vídeo sobre/fila roda num **motor em thread
  própria** (mailbox sem fila — frame atrasado é descartado, nunca
  enfileira), com teto de ritmo/resolução conforme o peso da fonte
  e **aviso discreto** se o vídeo for pesado (>1080p).
- **Primeiro frame de verdade:** a fila mostra **"carregando…"**
  na hora e pausa **no primeiro frame quando ele chega** (antes
  pausava aos 40 ms, muitas vezes antes do frame — tela preta e
  sensação de travado). Sem seeks redundantes na abertura.
- **Composição econômica** com vídeo tocando: sem suavização cara,
  ~30 composições/s no máximo.
- Mosaico, áudio, fila (loop/sequencial/um só, próximo/anterior,
  volume), câmera/fundo, celular e FECHAR/ABRIR SAÍDAS intactos.

## Novidade da v1.6.1 (sobre a v1.6.0)

Pedido do Alan: no mosaico, **dois lugares para vídeos e um terceiro
para foto, imagem, fundo e texto — tudo dinâmico e sem travar nada**.

- **3 espaços verticais lado a lado** no Monitor B (PVW e telão
  iguais, overlays por cima): **Vídeo 1 | Vídeo 2 | foto/fundo/texto**.
- **3º espaço com controles próprios e independentes** (início da
  seção CAPTURAS): escolher/remover foto, cor de fundo, encaixe da
  foto (preencher cortando, sem distorcer, ou inteira sobre o fundo),
  **texto dinâmico** que muda ao vivo enquanto digita, cor do texto,
  tamanho da fonte −/+ e posição do texto (topo/meio/base). O texto
  quebra linhas dentro do espaço e não vaza para os vídeos.
- **Sem travar**: foto/fundo/texto são um tile estático **cacheado** —
  a base (fundo+foto) renderiza 1× por mudança e o texto é desenhado
  sobre cópia dela 1× por mudança; o tile pronto vai ao motor e é só
  copiado no canvas quando ele compõe. Zero redesenho por frame. A
  foto é decodificada já reduzida (teto de 2× o tamanho do espaço).
- **Canvas interno 1278×720** (3 faixas iguais de 426×720):
  praticamente os mesmos pixels dos 1280×720 da v1.6.0, então o motor
  dedicado segue leve (GUI nunca converte/compõe vídeo, mailbox sem
  fila, teto de fps por peso, inserção sem bloquear).
- **Áudio dos vídeos continua nascendo MUTADO**; independência
  mantida (desligado = Monitor B como antes; configurações do 3º
  espaço não mexem na captura/Monitor A/C); migração segura de
  estado v1.6.0 (2 vídeos) e v1.5.x (3 vídeos), sem crash.

Mesmo código para **Windows e Mac**, sem dependência nova.

## Novidade da v1.6.0 (sobre a v1.5.1)

O Alan testou a v1.5.1 no Windows e o mosaico **ainda travava e
ficava pesado**. Pedido dele: mosaico para **somente 2 vídeos** e um
**motor dedicado** para esse input, que rode liso e não trave.

Causa do peso restante: a conversão de cada frame (imagem em
resolução cheia + escala) e a composição 1920×1080 ainda rodavam na
thread da interface (~7,5 ms por frame 1080p detalhado só de
conversão, medido). O motor novo tira isso da interface:

- **Mosaico de 2 vídeos** (esquerda/direita) no Monitor B, com os
  mesmos controles próprios: escolher/trocar/remover, play/pause por
  faixa e de todos, loop, encaixe Preencher/Ajustar, volume próprio.
  **Áudio continua nascendo MUTADO** em cada vídeo.
- **Motor em thread própria**: o callback de vídeo só guarda o frame
  mais novo numa caixa de correio (frame atrasado é descartado, nada
  enfileira); conversão, corte/escala da faixa e composição das 2
  faixas rodam fora da interface, em ritmo fixo de ~30×/s e só quando
  há frame novo (pausado = custo zero).
- **Canvas interno 1280×720** (faixa de 640×720) com o mosaico
  ligado: a faixa vertical cortada de um vídeo 1080p não tem mais
  detalhe que isso, e o trabalho de composição/exibição cai pela
  metade. Overlays mantêm a mesma proporção; PVW e telão ampliam na
  exibição. Sem mosaico, a cena segue 1920×1080 como sempre.
- **Teto de ritmo por peso da fonte**: vídeo normal ~30 fps na
  faixa, >720p ~25, >1080p ~20, 4K ~15, com aviso discreto na barra
  de status quando o arquivo é pesado — sem travar.
- Inserção escalonada sem bloquear a interface; migração segura de
  estado antigo com 3 vídeos (mantém os 2 primeiros).
- Independência mantida: mosaico desligado = Monitor B exatamente
  como antes; nenhum efeito/controle existente foi alterado.

Mesmo código para **Windows e Mac**, sem dependência nova.

## Novidade da v1.5.1 (sobre a v1.5.0)

O Alan testou o mosaico no Windows e o programa **travava e ficava
pesado ao inserir os vídeos**. Causa: o mosaico não entrava no cálculo
de carga, então a cena 1920×1080 era recomposta com suavização cara a
até ~60×/s na thread da interface, somada à conversão de cada frame
em resolução cheia dos 3 vídeos. Correções:

- Frames de cada faixa limitados a **640×720 e ~25 fps** (fontes
  maiores, menos fps); frame atrasado é pulado, nunca enfileirado;
  redução rápida antes de converter formato.
- Composição **coalescida a ~25×/s**, sem suavização de pixmap com o
  mosaico ligado, buffer 1080p reutilizado e carga do mosaico contada.
- **Inserir/trocar vídeo não bloqueia a interface**: a abertura é
  agendada e escalonada (os 3 vídeos não abrem no mesmo instante).
- Câmera pausada enquanto o mosaico ocupa a cena; mosaico desligado
  não decodifica à toa.
- **Áudio do mosaico nasce MUTADO** ao ligar e ao inserir cada vídeo —
  o Alan sobe o som manualmente no volume/botão do mosaico (subir o
  volume desmuta).

Mesmo visual, mesmos controles, mesma independência. Windows e Mac.

## Novidade da v1.5.0 (sobre a v1.4.3)

Pedido do Alan: **mosaico de 3 vídeos no Monitor B** e a barrinha
roxa mais para cima. Ferramenta **adicional e independente** — todos
os efeitos e controles existentes continuam como estavam:

1. **Mosaico 3 vídeos** (controles no início da seção CAPTURAS;
   clique no Monitor B rola até lá): ligue **"Ligar mosaico no
   Monitor B"** e escolha o vídeo de cada faixa. Os 3 vídeos tocam
   ao mesmo tempo em **faixas verticais lado a lado**
   (esquerda/meio/direita) na cena 1920×1080 do Monitor B e vão
   assim para o telão da captura, com os overlays de
   cronômetro/relógio/texto por cima. Controles próprios:
   escolher/trocar/remover cada vídeo, play/pause por faixa e de
   todos, **loop**, encaixe **Preencher (cortar)** sem distorcer ou
   **Ajustar inteiro**, e **volume/mudo só do mosaico**. Se um vídeo
   falhar, a faixa mostra o aviso e os outros continuam.
2. **Independência**: com o mosaico desligado, o Monitor B funciona
   exatamente como antes (câmera/placa, imagem, vídeo único, fundo,
   overlays). Ligar não apaga nenhuma configuração existente (só
   pausa os vídeos atuais da captura para não duplicar o áudio);
   desligar pausa o mosaico e volta ao comportamento atual.
3. **Barrinha roxa no topo**: a faixa roxa **ROTEAMENTO — monitores
   externos** (que ficava ~600 px abaixo do topo da coluna) subiu
   para logo abaixo do logo, no topo dos controles, com as linhas
   de roteamento junto. Os controles são os mesmos, só mudaram de
   lugar.

Mesmo código para **Windows e Mac**.

## Correção da v1.4.3 (sobre a v1.4.2)

O Alan percebeu que o botão **■ FECHAR SAÍDAS** não fechava tudo:
ele fechava o cronômetro/relógio e o dia da semana, mas a **captura
ficava aberta no telão**. Agora o botão fecha **todas** as janelas de
saída (cronômetro, dia da semana e captura, inclusive abertas
individualmente), limpa o estado dos botões/blackout, mostra
"nada projetado no telão" na barra de status e mantém o painel de
controle aberto — e **▶ ABRIR SAÍDAS** reabre tudo normalmente depois.
Mesmo código para **Windows e Mac**.

## Melhorias da v1.4.2 (sobre a v1.4.1)

Pedido do Alan após aprovar o controle no celular ("muito bom ficou
no celular"): mais recursos na página do celular, na nova seção
**Aparência** (abaixo do aviso, sem esconder os controles do timer):

1. **Cor de fundo** do Monitor A/telão — **1 cor ou 2 cores
   (metade/metade)**, igual ao desktop: botões 1 cor / 2 cores,
   paleta + seletor para a cor de cima e para a cor de baixo
   (escolher a de baixo liga as 2 faixas horizontais), pelo mesmo
   mecanismo do programa (`bg_color_a`/`bg_color_a_bottom`/
   `bg_dual_a`), com o modo sincronizado na página.
2. **Cor do número** (dígitos do cronômetro) — paleta + seletor,
   na cor real do programa (amarelo/vermelho de alerta continuam).
3. **Cor da escrita do aviso** — paleta + seletor, na cor real.
4. **Tamanho das fontes** — botões −/+ separados para **número**
   (±20 px) e **aviso** (±10 px), com o tamanho atual visível,
   respeitando os limites dos controles do programa.
5. **Linguagem da escrita** — botões Português/English/Español/
   Français/Deutsch/Italiano/中文 mostrando o idioma atual; troca
   pelo mecanismo real de tradução do aviso (offline na hora,
   online em segundo plano quando preciso).

Tudo reflete de verdade no programa/telão e o estado atual
(cores/fontes/idioma) vem do programa, sincronizado na página.
Entradas são validadas no servidor (cor só `#RRGGBB`, fonte dentro
dos limites, idioma só da lista). A página continua universal
(qualquer celular/navegador, ES5/XHR, sem tela preta, logo grande).

## Melhorias da v1.4.1 (sobre a v1.4.0)

Correção pedida pelo Alan após testar a v1.4.0 ("o navegador não abre,
a tela está preta"):

1. **Controle remoto universal, sem tela preta** — a página agora
   funciona em **qualquer celular** (iPhone ou Android) e **qualquer
   navegador** (Safari, Chrome, Samsung Internet, Firefox), inclusive
   navegadores antigos: JavaScript simples (ES5 + XMLHttpRequest, sem
   `async/fetch`/sintaxe moderna) e layout sem depender de CSS grid ou
   safe-area. O conteúdo (logo, nome, "conectando…") já aparece no HTML
   inicial, mesmo se o JavaScript falhar; se não conectar, a página
   mostra o que conferir (mesma rede Wi-Fi, programa aberto, firewall)
   e tenta reconectar sozinha. Todas as funções do remoto continuam:
   cronômetro gigante sincronizado, cores, TEMPO ESGOTADO + excedente,
   iniciar/pausar, zerar, blackout, ajustes, tempos prontos,
   personalizado, regressiva/progressiva e aviso ao telão, sem
   internet.
2. **Logo maior** — no topo da coluna de controles do programa
   (de ~220×60 para ~420×118) e grande no topo da página do celular.
3. **Textos genéricos** — o botão do topo virou **📱 CELULAR** e a
   janela do QR code explica o uso em qualquer celular/navegador.

## Melhorias da v1.4.0 (sobre a v1.3.8)

Junta duas novidades pedidas pelo Alan, ainda não entregues — a entrega
é a versão **Windows**:

1. **Clique no monitor leva aos controles dele** — clicando (sem
   arrastar) numa das telas da direita — **Monitor A**
   (cronômetro/relógio/aviso), **Monitor B** (captura/câmera) ou
   **Monitor C** (dia/data/hora) — ou no cabeçalho do monitor, a coluna
   de controles da esquerda **rola sozinha, com animação, até a seção
   correspondente**, alinhando-a no topo e destacando-a com borda
   dourada por ~1,5 s (o cabeçalho do monitor também destaca). Assim dá
   para mexer com rapidez sem procurar e rolar na mão. Arrastar
   textos/elementos/câmera dentro dos PVWs continua igual e **não**
   rola os controles; play/pause do PVW captura, dígitos clicáveis e
   scroll para tamanho também não mudaram.
2. **Controle remoto do iPhone refeito** (detalhes na seção da v1.3.9
   abaixo — o código nasceu como v1.3.9 e entra entregue nesta v1.4.0).

## Melhorias da v1.3.9 (sobre a v1.3.8) — entregue junto na v1.4.0

**Controle remoto do iPhone refeito** (pedido do Alan; esta entrega é a
versão **Windows**). O programa continua servindo a página na rede local
(porta 8765, reserva 8766–8769), mas agora ela tem cara de aplicativo:

1. **Botão 📱 iPHONE no topo do programa** — abre uma janela com o
   **QR code** e o endereço do controle: basta apontar a câmera do
   iPhone (mesma rede Wi-Fi) e tocar no link. O endereço também pode
   ser copiado com um clique. O QR é gerado pelo próprio programa, sem
   biblioteca nova no build.
2. **Visual de app no Safari** — ícone do logo e nome "A Media
   Cronômetro" ao usar **Compartilhar → Adicionar à Tela de Início**;
   abre em tela cheia, sem zoom acidental, botões grandes para o dedo,
   no padrão visual A Media (preto, laranja/azul).
3. **Cronômetro gigante sincronizado** (atualiza ~2–3×/s), com o
   relógio embaixo, estado claro (rodando/pausado), cor amarela abaixo
   de 5 min, vermelha abaixo de 1 min e **TEMPO ESGOTADO piscando com o
   tempo excedente (+MM:SS)** quando zera.
4. **Controles completos pelo celular** — iniciar/pausar, zerar,
   blackout, −1 min/−10 s/+10 s/+1 min, tempos prontos
   (1/3/5/10/15/30 min), tempo personalizado (minutos e segundos),
   modo regressiva/progressiva e **aviso ao telão** (escrever, enviar e
   esconder pelo iPhone).
5. **Robustez** — indicador de conexão, reconexão automática se o
   Wi-Fi oscilar, confirmação visual ao tocar e funcionamento **sem
   internet** (tudo embutido na página, nenhuma fonte/CDN externa).

A prova final é no uso real: programa aberto no Windows, iPhone no
mesmo Wi-Fi, QR lido pela câmera e comandos conferidos no telão.

## Melhorias da v1.3.8 (sobre a v1.3.7)

1. **Painel continua visível no Mac ao abrir as saídas** — ao escolher a
   placa de saída (telão em tela estendida), o conteúdo vai para o telão
   e a tela do Mac continua mostrando o painel de controle, operável,
   igual ao Windows. Antes a tela do Mac ficava preta.
2. **Sem fullscreen nativo do macOS nas saídas** — a janela do telão
   agora é sem moldura ocupando exatamente a tela externa, sem criar um
   Space próprio (era isso que podia apagar a outra tela, a do painel).
3. **Roteamento que nunca cobre o painel por padrão** — os seletores de
   monitor nascem na primeira tela externa (marcada "· telão"; a do Mac
   é "· painel"), "Todos (exceto painel)" manda só para as externas e
   roteamento antigo apontando para a tela do Mac é corrigido sozinho.
   Mirar a tela do painel só acontece se você escolher isso na mão — e
   aí a barra de status avisa (Esc ou FECHAR SAÍDAS devolve o painel).
4. **Diagnóstico na barra de status** — ao abrir as saídas ela mostra as
   telas detectadas e o destino de cada saída, ex.: "SAÍDAS ABERTAS ·
   tela 1 1440×900 (painel) · tela 2 1920×1080 (telão) ·
   cronômetro/relógio → tela 2 · painel na tela do Mac". Se o telão
   estiver espelhado (o programa vê 1 tela só), ela avisa para mudar
   para tela estendida.
5. **Migração** — quem vem de versão anterior à 1.3.8 abre maximizado uma
   vez; depois o programa respeita o tamanho que o usuário deixar.

## Melhorias da v1.3.7 (sobre a v1.3.6)

1. **Logo no topo (Mac)** — a imagem do logo (`a_media_presenter_logo.png`)
   agora vai embutida no aplicativo do Mac e aparece no topo da coluna de
   controles, como na versão Windows. Antes, sem o arquivo ao lado do
   programa, o Mac mostrava só o texto “A Media Presenter”.
2. **Ícone do aplicativo (Mac)** — o `.app` agora tem o ícone do programa
   (`logo.icns`, gerado a partir do logo), então o atalho no Finder/Dock
   mostra o logo em vez do ícone genérico.
3. **Migração** — quem vem de versão anterior à 1.3.7 abre maximizado uma
   vez; depois o programa respeita o tamanho que o usuário deixar.

## Melhorias da v1.3.6 (sobre a v1.3.5)

1. **Correção do pedido de permissão de câmera (Mac)** — a chamada de
   permissão do Qt no PySide6 exige três argumentos
   (`requestPermission(permissão, contexto, retorno)`); com dois, ela
   levantava erro e o macOS nunca mostrava o pedido, então a captura
   abria sem imagem. O diagnóstico da v1.3.5 mostrou o erro exato na
   barra de status. Agora o pedido é feito do jeito certo e o Mac
   mostra “Permitir” ao chamar a câmera.
2. **Migração** — quem vem de versão anterior à 1.3.6 abre maximizado uma
   vez; depois o programa respeita o tamanho que o usuário deixar.

## Melhorias da v1.3.5 (sobre a v1.3.4)

1. **Identidade própria do aplicativo no Mac** — a build agora usa um
   identificador de pacote fixo (`com.amedia.presenter`). Sem isso, o
   macOS não registrava o pedido de permissão de câmera: o programa nem
   aparecia na lista de Ajustes do Sistema > Privacidade e Segurança >
   Câmera, e a captura abria sem imagem. A build também confere no log
   o identificador, as descrições de permissão e a assinatura do `.app`.
2. **Diagnóstico da câmera na tela** — se a imagem não chegar, o aviso
   na barra de status agora mostra o estado da permissão e o erro real
   da câmera, e tudo fica registrado no log de erros do programa.
3. **Migração** — quem vem de versão anterior à 1.3.5 abre maximizado uma
   vez; depois o programa respeita o tamanho que o usuário deixar.

## Melhorias da v1.3.4 (sobre a v1.3.3)

1. **Pedido explícito de permissão de câmera (Mac)** — ao chamar a
   câmera, o programa agora pede a autorização ao macOS do jeito certo
   (API de permissão do Qt). Sem isso, o Mac podia negar em silêncio —
   por exemplo, se uma versão antiga sem a descrição de uso gravou a
   negação — e a caixa da captura abria sem imagem e sem aviso nenhum.
   Se a permissão estiver bloqueada, o programa avisa e mostra o caminho
   para liberar (Ajustes do Sistema > Privacidade e Segurança > Câmera).
2. **Aviso de câmera sem imagem** — se nenhum frame chegar em 4 segundos
   após chamar a câmera, a barra de status avisa para verificar a
   permissão, em vez de deixar só a caixa vazia no Monitor B.
3. **Migração** — quem vem de versão anterior à 1.3.4 abre maximizado uma
   vez; depois o programa respeita o tamanho que o usuário deixar.

## Melhorias da v1.3.3 (sobre a v1.3.2)

1. **Câmera automática** — ao escolher a câmera/placa na lista, a captura
   começa sozinha e aparece no Monitor B, sem precisar clicar no botão
   “▶ Câmera” (o botão continua existindo para reiniciar a captura).
   A lista de câmeras agora preserva a seleção ao recarregar (hot-plug);
   antes ela voltava para a primeira câmera e a captura podia abrir o
   dispositivo errado.
2. **Permissão de câmera no Mac** — a build do Mac agora declara o uso de
   câmera e microfone no `Info.plist` do `.app`
   (`NSCameraUsageDescription`/`NSMicrophoneUsageDescription`). Sem isso o
   macOS bloqueava a captura e a câmera não aparecia no Monitor B. Na
   primeira chamada da câmera, o Mac pede a autorização do usuário.
3. **Botão universal de saídas** — novo botão **▶ ABRIR SAÍDAS** na barra
   superior, ao lado do **■ FECHAR SAÍDAS**: um clique projeta tudo de uma
   vez (cronômetro+relógio juntos, dia da semana e captura), cada saída no
   monitor roteado na sua seção.
4. **Migração** — quem vem de versão anterior à 1.3.3 abre maximizado uma
   vez; depois o programa respeita o tamanho que o usuário deixar.

## Melhorias da v1.3.2 (sobre a v1.3.1)

1. **Corrige o corte dos controles no Mac em tela cheia** — na v1.3.1, ao
   maximizar a janela, os campos de número (spins) eram restaurados com
   640 px de largura por engano, e o painel de controles ficava com 1377 px
   de largura dentro de um espaço de ~685 px: os monitores cortavam os
   controles, o logo aparecia só como “A Med” e só dois dígitos do
   cronômetro ficavam visíveis. Agora a largura dos campos é sempre a
   polida (78/88 px), em qualquer tamanho de janela.
2. **Migração** — quem vem de versão anterior à 1.3.2 abre maximizado uma
   vez; depois o programa respeita o tamanho que o usuário deixar.

## Melhorias da v1.3.1 (sobre a v1.3.0)

1. **Abre em tela cheia (maximizado) no Mac** — antes abria numa janela de
   50% que parecia minimizada; agora ocupa a tela toda na abertura, como no
   Windows e no Linux. Quem vem de versão anterior abre maximizado uma vez;
   depois o programa respeita o tamanho que o usuário deixar.
2. **Layout responsivo** — os dígitos do cronômetro e da captura passam a
   ser dimensionados pela largura real do painel de controles, e as fileiras
   mais largas (captura, fila de vídeos, botões de saída, aviso, texto do
   Painel C e timeline) foram divididas em duas ou três linhas — nada mais
   corta nem sobrepõe nada, em qualquer tamanho de janela. Em janelas
   estreitas os campos de número e as listas também encolhem
   automaticamente. Os painéis continuam lado a lado, 50/50, dentro da
   janela.

## Melhorias da v1.3.0 (sobre a v1.2.1)

1. **Controle remoto pelo iPhone** — o programa agora serve uma página de
   controle na rede local (Wi-Fi). Com o programa aberto no computador, o
   endereço aparece na barra inferior da janela, algo como
   `http://192.168.0.10:8765`: é só abrir esse endereço no Safari do iPhone
   (na mesma rede Wi-Fi) e controlar o cronômetro do desktop — iniciar,
   pausar, zerar, +1/−1 min, tempos prontos (5 a 60 min), blackout e o modo
   regressiva/progressiva. A página mostra o tempo ao vivo. Na primeira vez,
   o Mac ou o Windows pode pedir permissão para o programa receber conexões
   na rede local: é só permitir. O controle só funciona na mesma rede
   Wi-Fi do computador (não é pela internet).

## Melhorias da v1.2.1 (sobre a v1.2.0)

1. **Instalação no Linux com um clique** — o build do Linux agora gera também
   um pacote `.deb`: é só clicar duas vezes nele que o sistema instala o
   programa e ele aparece no menu de aplicativos, com a mesma facilidade do
   `.app` no Mac. O `.zip` com o binário continua disponível como alternativa.
2. **Pasta de dados do usuário no Linux** — quando instalado via `.deb`, o
   executável fica em `/usr/bin` (só de leitura); as configurações e o log
   passam a ficar em `~/.local/share/A_Media_Presenter`, para tudo continuar
   funcionando sem permissão de administrador.

## Melhorias da v1.2.0 (sobre a v1.1.0)

1. **Abertura no Mac em janela** — no macOS o programa agora abre em janela
   com ~50% da largura da tela e 80% da altura, com os controles e os painéis
   lado a lado 50/50, sem cortar nada. Antes ele abria maximizado e os painéis
   podiam ficar cortados em telas menores. No Windows/Linux continua abrindo
   maximizado como antes. Quem já tinha o app maximizado no Mac passa a abrir
   em janela uma vez; depois o programa respeita a escolha do usuário.
2. **Janela restaurada limitada à tela** — a geometria salva nunca mais abre
   maior que a área visível do monitor (antes, uma geometria salva num monitor
   grande podia abrir cortada num Mac menor).
3. **Divisória 50/50 com a largura real** — o equilíbrio dos painéis agora usa
   a largura real da janela, sem um piso fixo que estourava janelas menores.

## Melhorias da v1.1.0 (sobre a versão original)

1. **Log de erros em arquivo** — erros inesperados agora são gravados em
   `A_Media_Presenter_Data/app_errors.log`, ao lado do executável, com data e
   hora (o arquivo é aparado automaticamente em ~200 KB). Antes os erros só
   apareciam no console e se perdiam.
2. **Configurações salvas em JSON** — ao fechar, o programa salva
   `A_Media_Presenter_Data/settings.json` com o tamanho/posição da janela,
   se estava maximizado, o idioma e o modo de preenchimento da saída. Na
   próxima abertura, tudo é restaurado (a posição é limitada à área visível
   do monitor, para a janela não abrir fora da tela se o monitor mudou).
3. **Versão no título** — a janela principal agora mostra `v1.1.0`, para
   saber de imediato qual versão está rodando.
4. **Compatibilidade com macOS** — no Mac em formato .app, os dados
   (configurações, backups e log) passam a ficar em
   `~/Library/Application Support/A_Media_Presenter`, pois o pacote .app pode
   estar em local só de leitura. No Windows e no Linux nada mudou.
5. **Verificado, sem mudança necessária** — a tradução online já roda numa
   thread separada e com timeout curto (3 s), então uma falha de rede não
   trava a interface; a abertura da câmera já trata câmera ausente com
   mensagem; o backup automático da cena a cada 30 s já existia e foi mantido.

Nada do comportamento original foi alterado: mesmos botões, atalhos e telas.

## Como rodar no Linux

1. Descompacte este zip.
2. Dê permissão de execução (só na primeira vez):
   `chmod +x A_Media_Cronometro`
3. Rode: `./A_Media_Cronometro`
   (ou clique duas vezes no arquivo no gerenciador de arquivos).

Também é possível rodar direto do código-fonte:
`python3 A_Media_Cronometro.py` (precisa de Python 3.12 e `pip install PySide6`).

Em Linux, o programa usa as bibliotecas gráficas do sistema (Mesa/libEGL),
presentes na maioria das distribuições com interface gráfica.

Na primeira execução é criada a pasta `A_Media_Presenter_Data` ao lado do
executável, com as configurações, o backup da última cena e o log de erros.

## Versão para Windows (.exe)

O PyInstaller **só compila para o sistema onde ele roda**. Como este pacote
foi gerado num Linux, não foi possível gerar o .exe aqui. O pacote já inclui
o script `build_windows.bat` para gerar no Windows:

1. Instale o Python 3.12 (https://www.python.org/downloads/windows/) e
   marque a opção "Add Python to PATH" durante a instalação.
2. Copie para o Windows: `A_Media_Cronometro.py`, `requirements.txt` e
   `build_windows.bat` (todos na mesma pasta).
3. Clique duas vezes em `build_windows.bat` (ou rode no Prompt de Comando).
   O script instala as dependências e compila sozinho.
4. O .exe fica em `dist\A_Media_Cronometro.exe`.

Se preferir compilar manualmente, o comando é o mesmo:
`python -m PyInstaller --noconfirm --onefile --windowed --name "A_Media_Cronometro" A_Media_Cronometro.py`

## Versão para Mac (.app)

Também não foi possível gerar o .app nesta máquina Linux — o PyInstaller só
compila para o sistema onde roda. O pacote já inclui tudo para gerar no Mac:

1. Num Mac, instale o Python 3.12 (https://www.python.org/downloads/macos/).
2. Copie para o Mac: `A_Media_Cronometro.py`, `requirements.txt` e
   `build_mac.sh` (todos na mesma pasta).
3. No Terminal, na pasta dos arquivos:
   `chmod +x build_mac.sh`
   `./build_mac.sh`
   O script instala as dependências e compila sozinho. O aplicativo fica em
   `dist/A_Media_Cronometro.app`.
4. Para distribuir, comprima a pasta `.app` em .zip antes de enviar.

Também dá para rodar direto do código-fonte no Mac, sem compilar:
`pip3 install PySide6` e depois `python3 A_Media_Cronometro.py`.

Observações do Mac:
- As fontes "Segoe UI" não existem no macOS; o sistema substitui
  automaticamente por uma fonte equivalente — nada quebra.
- Na primeira vez que usar a câmera/placa de captura, o macOS pede permissão.
  Se a câmera não abrir, gere o app com um arquivo Info.plist contendo a
  chave `NSCameraUsageDescription` (descrição do uso da câmera) e recompile.
- Os dados do app ficam em
  `~/Library/Application Support/A_Media_Presenter`.

## Versão para iPhone (iOS) — não é possível com este código

Este programa usa PySide6/Qt, com captura de câmera/placa, saídas externas
para telão e janelas de projeção — recursos que não existem no iPhone, e o
PySide6 não tem versão para iOS. Não há como compilar este código para
iPhone, nem com PyInstaller nem com outra ferramenta de empacotamento.

Uma versão para iPhone teria que ser um aplicativo novo, feito do zero em
outra tecnologia (por exemplo, Swift/SwiftUI nativo, ou Flutter), com um
escopo menor — por exemplo, só o cronômetro e o relógio, sem captura de
câmera nem saída para telão. Se quiser, dá para pensar nesse app separado
depois, como um projeto à parte.

## Suporte

Dúvidas ou erros: envie o arquivo
`A_Media_Presenter_Data/app_errors.log` (ou, no Mac,
`~/Library/Application Support/A_Media_Presenter/app_errors.log`) junto com
a descrição do que aconteceu.
