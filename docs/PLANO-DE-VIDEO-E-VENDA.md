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
| Dobra, modo de atração | `assets/video/hero.*` (16:9) e `hero-m.*` (4:5) | Lobisomem do trailer de história (com a linha de depuração apagada por filtro), Boitatá e Mapinguari das lutas | Peça 3 (laços limpos, o Lobisomem à noite com a arte nova) |
| Lobisomem, no armário | `lobisomem.*` | Trailer de gameplay, 34,0 s a 39,5 s, com o mesmo filtro | Peça 3 |
| Cuca, no armário | `cuca.*` | A faixa limpa do vertical 1 do TikTok (o trailer tem a frase em cima do rosto dela) | Peça 1 (matriz sem texto) |
| Boitatá, Mapinguari, "A brecha" | `boitata.*`, `mapinguari.*`, `combat.*` | As lutas em 1080p | Peça 3, quando houver corte melhor |
| "Veja o jogo andando" | fachada do YouTube | Os dois trailers | Peça 6 vira o principal no dia da demo; peça 7 troca o de história por língua |
| Capturas | `shot-*`, `ui-*-{língua}` | Quadros dos vídeos e a UI de 10/12 | Capturas novas depois da passada de arte |

Os tempos de cada corte estão em `tools/build_video.sh`, uma linha por laço.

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
4. **O armário**: a página mostra 4 lendas abertas, o Saci como "ouvido, ainda não visto" e 2 portas amarradas, sem dizer quantas faltam (a tela do jogo mostra 15 nomes).
5. **Multiplayer e LIBRAS** ficaram de fora da página (estão no press kit e na visão, não nos fatos desta tarefa).
6. **Reenviar os trailers** sem a linha de depuração.
7. **Provedor de e-mail** e **página de loja**.
8. **Medição**: o site não tem nenhum contador de visitas. Se o dono quiser saber quantos clicam no trailer, a escolha de ferramenta (e o aviso de privacidade que ela pede) é dele.

## 6. Defeitos conhecidos do site, o pior primeiro

1. **O espanhol e o japonês desta página não passaram por nativo.** Os nomes, as epígrafes, as falas e as linhas das lendas são os do jogo (já revisados lá); o resto (chamadas, ficha, rota da demo) foi escrito para o site.
2. **Só testado no Chromium.** Safari, iPhone, Firefox, o navegador interno do TikTok e leitor de tela não foram abertos. Pontos de risco: `<dialog>`, `mask-image`, `svh`, vídeo `.webm` (há `.mp4` de reserva) e a quebra de linha por frase do japonês (`word-break: auto-phrase`, que só o Chromium tem; nos outros a quebra cai na regra comum).
3. **A página é longa**: cerca de 13 telas no desktop (1440×900) e 16,5 no celular (390×844). As quatro lendas abertas em sequência custam altura; no celular cada lenda mostra só a epígrafe e a linha "No mundo".
4. **O primeiro segundo da dobra é uma foto retocada** do título, não vídeo (peça 2).
5. **O Lobisomem ainda vem dos trailers**, com a linha de depuração apagada por filtro (`delogo`): olhei o topo do quadro nos dois laços e a linha sumiu, mas o trecho por baixo fica levemente borrado. O material é de antes da passada de arte (peça 1).
6. **Os trailers têm texto em inglês queimado**; nas páginas pt-BR, es e ja há um aviso disso.
7. **No celular o laço da dobra é um recorte 4:5** do quadro 16:9: a HUD fica cortada nas bordas (peça 3).
8. **Os retratos** da Tia Nastácia (quadro ampliado do trailer) e do Rabicó (atrás das tábuas da cerca) são os mais fracos.
9. **A página japonesa pesa mais**: cerca de 190 KB de fonte japonesa (recorte de Noto Serif JP em dois pesos).
10. **Sem `/press/`** e sem captura de e-mail (ver 4.2 e 4.3).
