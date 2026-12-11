# QUEBRANTO: plano de vídeo e de venda

Consolidado em 10/12/2026, a partir das três propostas de landing (A, B, C) e dos dois juízes (venda e UX/SEO). É uma **fila**, na ordem de fazer: o único ponto fixo de fora é a inscrição no festival de perto de 15/01/2027.

## 1. O que existe hoje

| Peça | Onde está | Observação |
|---|---|---|
| Trailer de gameplay, 1:32 | YouTube `15CJXCvY8XA`, publicado em 04/12/2026 | Texto queimado em inglês. O trecho do Lobisomem tem a linha de depuração ("E2E · câmera: jogador") no topo do quadro. |
| Trailer de história, 1:24 | YouTube `ucA--rcyWEM`, publicado em 05/12/2026 | Frases queimadas em inglês no meio do quadro. O mesmo trecho do Lobisomem com a linha de depuração. |
| 4 lutas em 1080p com HUD | `docs/presskit/trailers/` do jogo: Boitatá (2), Mapinguari (2) | Limpas. Não há arquivo de luta do Lobisomem. |
| 12 verticais 9:16 | `TIKTOK_*.mp4` | Recortes dos trailers com legenda em cima. |
| Capturas | `docs/presskit/screenshots/` e a UI nas 4 línguas em `Temp/e2e-shots/` | As capturas de jogo são anteriores à passada de arte de 09 e 10/12. |

Dois vídeos **não bastam**. Eles respondem "quero ver o jogo", mas faltam: o laço curto (a primeira impressão no site e na loja), o corte de 30 s com gancho no começo (descoberta no TikTok, Reels e Shorts, e a inscrição do festival), o vídeo do que a demo entrega (o Lobisomem) e a versão em cada língua (o jogo tem voz em 4 línguas e os trailers só têm inglês queimado).

## 2. O que o site usa hoje, e o que troca quando a peça nova chegar

| Lugar no site | Arquivo | De onde veio hoje | Troca por |
|---|---|---|---|
| Dobra, primeiro segundo | `hero-plate*` | A captura do título com o logo e o menu apagados por retoque | Peça 2 (o título vivo gravado) |
| Dobra, modo de atração | `assets/video/hero.*` (16:10, 1280×800) e `hero-m.*` (4:5, 720×900) | Lobisomem do trailer de história, Boitatá e Mapinguari das lutas, **recortados na faixa sem HUD** | Peça 3 (laços limpos, o Lobisomem à noite com a arte nova) |
| Lobisomem, no armário | `lobisomem.*` | Trailer de gameplay, 34,0 s a 39,5 s, faixa sem HUD | Peça 3 |
| Cuca, no armário | `cuca.*` | A faixa limpa do vertical 1 do TikTok (o trailer tem a frase em cima do rosto dela) | Peça 1 (matriz sem texto) |
| Boitatá, Mapinguari, "A brecha" | `boitata.*`, `mapinguari.*`, `combat.*` | As lutas em 1080p, faixa sem HUD | Peça 3, quando houver corte melhor |
| "Veja o jogo andando" | fachada do YouTube | Os dois trailers; o pôster do de gameplay é o Boitatá do trailer (41,0 s), sem HUD | Peça 6 vira o principal no dia da demo; peça 7 troca o de história por língua |
| Cartela do Ato III | `act-fight*` | O Boitatá cuspindo fogo (trailer de gameplay, 45,8 s), sem HUD | Peça 3 |
| Quem ficou no Sítio | `elder-*` (medalhões de 360 px) | Quadros da conversa com o andarilho no trailer de história (Benta 44,5 s, Nastácia 37,5 s, Barnabé 31,5 s) e `conversa_rabico.jpg` | Retratos gravados de propósito no jogo |
| O mundo, as imagens | `shot-path`, `shot-gate`, `shot-trail`, `shot-road`, `shot-lobisomem`, `shot-mapinguari` | Quadros do trailer de história e capturas do press kit | Capturas novas depois da passada de arte |
| Telas da UI | `ui-*-{língua}` | A UI de 10/12 (`Temp/e2e-shots`), **com três recortes** (ver 6.1) | As mesmas telas regravadas sem os defeitos |
| Imagem de compartilhamento | `og-*.jpg` | O Lobisomem de frente, com a marca vermelha (trailer de história, 62,8 s) | Arte-chave, quando existir |

Os tempos de cada corte estão em `tools/build_video.sh`, uma linha por laço. **A HUD queimada ficou de fora de todos os laços**: cada corte usa só a faixa do quadro entre as linhas 130 e 900 (de 1080), o que custa a beirada de cima e de baixo da cena. Material gravado sem HUD devolve o quadro inteiro.

## 3. As peças que faltam, na ordem

| # | Peça | Formato | Por que nesta posição | Onde entra no site | Onde entra nas redes e fora |
|---|---|---|---|---|---|
| 1 | **Matrizes sem texto** dos dois trailers e **tomadas limpas** (sem a linha de depuração), o Lobisomem regravado à noite com a arte de 09 e 10/12 | 16:9, 1080p, sem legenda queimada | Custa uma reexportação e destrava todas as outras. Hoje a linha de depuração está nos dois trailers publicados | Substitui as fontes de `build_video.sh`; a Cuca deixa de depender do vertical | Base de todos os cortes; reenvio dos trailers ao YouTube sem a linha de depuração (decisão do dono) |
| 2 | **O título vivo gravado**: 20 a 30 s da tela de título sem interface, com o elenco na rotina da noite | 16:9 e um recorte 4:5 ou 9:16, mudo | A dobra abre com uma foto retocada; o jogo já tem a cena viva (item 13 da fila do jogo) | O primeiro segundo da dobra: a chapa vira vídeo, com a mesma imagem de pôster | Vídeo de capa do perfil, abertura de live |
| 3 | **Laços de 6 s** por lenda (Lobisomem primeiro, depois Boitatá, Mapinguari e a Cuca no covil) e 3 de mecânica (aparo e crítico, a troca de mãos do arsenal, o varal dos causos) | 16:9 e 9:16, mudos, 300 a 500 KB | É o que o site mais usa e o que a página de loja pede | Modo de atração, armário das lendas, pilares do Ato III | GIF para imprensa, X, Bluesky, página de loja |
| 4 | **Teaser de 30 s** com gancho em 2 ou 3 s (o olho abre, a caixinha de música, "the Cuca did not sleep") | 9:16 primeiro, depois 16:9 | É a peça de descoberta e a que falta para a **inscrição do festival de ~15/01** | Um terceiro botão na dobra ou o lugar do trailer de história, a decidir quando existir | TikTok, Reels e Shorts fixados no topo; inscrição do festival |
| 5 | **Trailer do Lobisomem, "The Seventh Son"**: o causo em uma frase, a porteira que fecha, a luta, o nome devolvido | 20 a 45 s, 16:9 e 9:16 | É o conteúdo da demo. Hoje o chefe da demo é o que tem o pior material | Botão no bloco do Lobisomem; candidato a trailer principal até a demo sair | Abre a série "uma lenda por semana"; cada vídeo explica uma lenda brasileira ao estrangeiro |
| 6 | **Trailer da demo** com chamada final ("Play the Act 1 demo") | 45 a 60 s, 16:9 e 9:16 | Só faz sentido com o link da demo: é o vídeo que converte | Vira o trailer principal da dobra no dia | Lançamento da demo, festivais, página de loja |
| 7 | **Trailer de história nas 4 vozes** (pt-BR, en, es, ja), com a voz do próprio jogo | 16:9 | Depende da peça 1. É argumento raro para Japão e América Latina | Cada página toca o vídeo da sua língua (hoje o site avisa que os trailers têm texto em inglês) | Faixas de áudio no YouTube ou um vídeo por língua |
| 8 | **Dez minutos sem corte** da demo | 16:9, com som | Imprensa e curadores pedem; não custa edição | Link na linha de imprensa | Envio direto a imprensa e a criadores |
| 9 | **Kit de imprensa em vídeo**: os laços, 3 GIFs e o logo com o olho abrindo | MP4, WebM, GIF | Fecha o pacote | Página `/press/` (ver 4.3) | Imprensa e criadores |

Regra para todas: o laço da dobra mostra o Boitatá e o Mapinguari, que **não estão na demo**. O site já rotula cada tomada ("demo do Ato 1" ou "depois da demo") e cada lenda no armário; os vídeos novos precisam do mesmo cuidado, para não vender o que a demo não entrega.

Para a peça 7 entrar no site, o `data/site.json` passa a aceitar um id de trailer por língua. É uma mudança pequena no `tools/build.py`; não foi feita porque os vídeos ainda não existem.

## 4. Venda

### 4.1 Como a página converte hoje

- **Ação principal**: ver o trailer de gameplay (botão cheio na dobra, repetido no meio da página e nos créditos). Toca na própria página.
- **Acompanhar**: sem link de demo, a barra diz "Acompanhar a demo" e leva ao bilhete; o bilhete e a faixa do meio levam ao TikTok. O texto diz com todas as letras que a demo ainda não é pública e que não há data nem loja.
- **Contato e imprensa**: e-mail com botão de copiar e a linha "Imprensa, festivais, curadoria".
- **Estúdio**: link para `causostudio.com.br` na ficha, nos créditos e na faixa de papel do rodapé.

### 4.2 O que mais muda a conversão, na ordem

1. **Canal próprio antes do festival.** Hoje todo visitante sai para o TikTok. Uma lista de e-mail ("receber a demo por e-mail") é o único canal que não depende de algoritmo. O lugar já existe: `links.newsletter` em `data/site.json`. O provedor é decisão do dono.
2. **Página de loja** (Steam ou itch.io), quando for decisão tomada: `links.steam` ou `links.itch`. A cartela do fim da demo, no jogo, já fala em lista de desejos na Steam; o site não fala, porque não está confirmado.
3. **Prova social**: selo de festival, citação, número de quem jogou. O lugar existe (`proof` em `data/site.json`) e fica escondido enquanto está vazio. Nada foi inventado.
4. **O link da demo**: `links.demo`. No dia, o botão da barra, o do meio e o do bilhete viram "Jogar a demo do Ato 1" sozinhos.

### 4.3 Peças de venda que faltam fora do vídeo

- **Página `/press/`**: ficha, descrições curta e longa, logo, capturas para baixar, os trailers e o contato. O texto-base já existe em `docs/presskit/PRESSKIT_EN.md` do jogo, mas está desatualizado (fala em vozes só em português e em multiplayer). Precisa de revisão do dono antes de virar página.
- **Capturas novas** depois da passada de arte de 09 e 10/12, sem HUD de depuração, em PNG.
- **Diário**: os 12 verticais que já existem podem virar uma faixa "do diário" na página, se o dono quiser manter o site vivo entre lançamentos.

## 5. Decisões que são do dono

1. **O verbete "quebranto"** (a definição popular, o "causo" e o "cordel") nas 4 línguas: confirmar a redação.
2. **A nota de uso de IA** e **o crédito a Monteiro Lobato** no rodapé: os textos são os da cartela do fim da demo, que no jogo estão marcados como rascunho. Ligam e desligam em `flags`.
3. **"Teclado e mouse, ou controle"** na ficha: vem do press kit e das telas do jogo, não da lista de fatos desta tarefa.
4. **O armário**: a página mostra 4 lendas abertas, o Saci como "ouvido, ainda não visto" e portas amarradas, sem dizer quantas faltam. A tela de Lendas do jogo, no estado de teste das capturas, mostra 15 nomes (Mula-sem-Cabeça, Curupira, Iara e outros): **revelar o elenco é decisão do dono**, e por isso o site recorta a prateleira (ver 6.1).
5. **Multiplayer e LIBRAS** ficaram de fora da página (estão no press kit e na visão, não nos fatos desta tarefa).
6. **Reenviar os trailers** sem a linha de depuração.
7. **Provedor de e-mail** e **página de loja**.
8. **O canal do YouTube.** Os dois trailers estão publicados num canal (o oEmbed deles devolve `https://www.youtube.com/@CausoStudio`). O campo `links.youtube_channel` está **vazio**: preenchido, o botão "Canal no YouTube" aparece ao lado do TikTok no bilhete, na faixa do meio e nos créditos. Hoje o TikTok é o único canal para acompanhar.
9. **Medição**: o site não tem nenhum contador de visitas. Se o dono quiser saber quantos clicam no trailer, a escolha de ferramenta (e o aviso de privacidade que ela pede) é dele.
10. **A cartela do Ato IV** usa a tela de vitória das capturas de UI ("O Sétimo Filho"), gravada numa estrada da mata, não no curral. É a única imagem da página que ainda vem de uma cena de teste; a captura real (`ux_real_pt-BR_04_vitoria.png`) tem o painel de DEV por cima.

## 6. Defeitos conhecidos do site, o pior primeiro

Revisto em 10/12/2026, depois da crítica adversarial final (31 defeitos). O que foi consertado está no histórico do git; aqui fica o que **sobrou**.

1. **Três telas da UI aparecem recortadas**, porque as capturas mostram estado de teste ou bug do jogo (6.1). O visitante vê menos do jogo do que poderia.
2. **O espanhol e o japonês desta página não passaram por nativo.** Os nomes, as epígrafes, as falas e as linhas das lendas são os do jogo (já revisados lá); o resto (chamadas, ficha, rota da demo, os textos alternativos das imagens e as frases por estado de lançamento) foi escrito para o site.
3. **Só testado no Chromium.** Safari, iPhone, Firefox, o navegador interno do TikTok e leitor de tela não foram abertos. Pontos de risco: `<dialog>`, `mask-image`, `clip-path` na faixa de estado, vídeo `.webm` (há `.mp4` de reserva) e a quebra de linha por frase do japonês (`word-break: auto-phrase`, que só o Chromium tem; nos outros a quebra cai na regra comum). `svh` e `dvh` têm `vh` de reserva.
4. **O único canal para acompanhar é o TikTok** (decisão 8 e item 4.2).
5. **A página é longa**: 13 telas no desktop (1440×900, 11,7 a 12,0 mil px) e 16,5 a 17,8 no celular (390×844). É a estrutura em quatro atos; encurtar de verdade é tirar um bloco, e isso é escolha editorial.
6. **Os trailers têm texto em inglês queimado**; nas páginas pt-BR, es e ja há um aviso disso. Os laços e os pôsteres do site já não têm.
7. **O laço da dobra perdeu as beiradas** de cima e de baixo da cena para tirar a HUD, e vem de 1232×770 px da fonte: em tela de 1920 ou mais ele é ampliado. A chapa parada do título continua mais nítida que o laço. Só material sem HUD resolve (peça 3).
8. **Quem ficou no Sítio são medalhões pequenos** (até 120 px), tirados de quadros de conversa do trailer: cada um no seu canto do Sítio, nítidos nesse tamanho, mas não são retratos. O Rabicó vem de uma captura de teste de dia (os outros três são de noite).
9. **O primeiro segundo da dobra é uma foto retocada** do título, não vídeo (peça 2).
10. **O Lobisomem ainda vem dos trailers** e é de antes da passada de arte (peça 1). A captura inteira do Lobisomem nas imagens tem a linha de depuração apagada por filtro.
11. **Material repetido**: com três chefes gravados, cada um aparece quatro vezes na página (dobra, laço da lenda e mais duas), em momentos diferentes. Eram cinco.
12. **A página pesa mais**: 2,4 MB nos primeiros 4 s no desktop e 1,4 MB no celular (eram 1,7 a 1,9 e 0,9 a 1,1), pelo laço da dobra maior (1280×800 e 720×900). A japonesa leva mais 0,2 MB de fonte.
13. **A página japonesa tem um salto de layout pequeno na carga** no celular (CLS de 0,01 a 0,02, pela troca da fonte japonesa); media 0,047 antes, pela mesma régua. As outras três medem 0.
14. **Três ícones do arsenal são remontados** (mel, rapadura e bodoque): o ícone do próprio jogo sobre o medalhão do recorte, para tirar o contador da HUD e o estado "em destaque".
15. **Sem `/press/`** e sem captura de e-mail (ver 4.2 e 4.3).

### 6.1 Defeitos do JOGO vistos nas capturas (consertar lá e regravar)

As capturas são `Temp/e2e-shots/ux_{pt-BR,en,es,ja}_*.png` de 10/12. O site contorna com recorte (`RECORTE_UI` em `tools/build_images.py`); o conserto é no jogo.

| Tela | O que aparece | Línguas | O que o site faz |
|---|---|---|---|
| Lendas (`13_lendas`) | O contador diz "15 desencantadas · 0 registradas · 0 por desencantar" e a prateleira mostra as 15 lendas abertas: é estado de teste, e contradiz a demo (1 desencantada) | as 4 | Mostra só o armário |
| Lendas (`13_lendas`) | As abas "WHAT THEY SAY" e "WHERE IT COMES FROM" encavalam | en | Nada (fica dentro do armário, pequeno) |
| Inventário (`12_mesa`) | Na matula, a linha de notas vaza marcação crua ("…HyperlegibleNextSoft SDF」…") | ja | Mostra o item em destaque e a mão direita, sem a matula |
| Inventário (`12_mesa`) | "fecha corte" e "2 nacos" colados ("fecha corte2 nacos") | pt-BR | Idem |
| Causos (`15_causos`) | No varal, o título da capa quebra no meio da palavra ("APENEIRA NO REDEMOINH O", "THESIEVEIN THE WHIRLWIN D") | pt-BR, en | Mostra só a página esquerda do folheto aberto |
| Causos (`15_causos`) | "Onde se ouviu" estoura a moldura da página (a última linha fica cortada; em japonês sai por baixo do folheto) | as 4 | Corta acima desse bloco |
| Vitória (`22`, `23`) | Gravada numa estrada da mata, não no curral | as 4 | Usa mesmo assim na cartela do Ato IV (decisão 10) |

Para regravar: o estado real da demo (1 lenda desencantada, o resto amarrado, 1 de 10 causos), nas 4 línguas, depois dos consertos. E retratos dos quatro mais velhos, de frente, à luz da fogueira.
