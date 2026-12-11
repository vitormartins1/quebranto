# QUEBRANTO, o site

A landing page do jogo, em quatro línguas, servida pelo GitHub Pages em `quebranto.causostudio.com.br` (o `CNAME` e o `.nojekyll` não mudam).

O site é HTML estático. As quatro páginas (`/`, `/pt-br/`, `/es/`, `/ja/`) são **geradas** de um molde e de um arquivo de textos por língua: não edite os `index.html` à mão, porque o próximo `build` apaga a mudança.

## Mudar um texto

1. Abra `data/i18n/<língua>.json` (`en`, `pt-br`, `es`, `ja`) e mude a frase. O inglês é a referência das chaves: uma chave nova entra primeiro lá e depois nas outras três.
2. Rode, na raiz do repositório:

   ```
   python3 tools/build.py
   ```

   Só precisa de Python 3, sem instalar nada. O script reescreve as quatro páginas, o `sitemap.xml`, o `robots.txt`, o `404.html` e o `site.webmanifest`, e avisa se faltar uma chave numa língua, se uma imagem não existir ou se uma letra japonesa ficou fora do recorte da fonte.
3. Mudou texto em **japonês**? Rode também `zsh tools/build_fonts.sh` e depois o `build.py` de novo (a fonte japonesa do site só carrega as letras que a página usa).
4. Veja antes de publicar: `python3 -m http.server 8800` e abra `http://localhost:8800/`.

`python3 tools/build.py --check` só confere, sem escrever.

## Ligar um link (demo, loja, e-mail)

Tudo que ainda não existe está em **um lugar só**: `data/site.json`, no bloco `links`. Preencha e rode o `build.py`.

| Campo | O que acontece quando preenchido |
|---|---|
| `demo` | Vira o botão principal ("Play the Act 1 demo") na barra, no meio da página e no bilhete da demo. O aviso "ainda não é pública" some e o lançamento passa a dizer "Out now". |
| `steam` | Sem `demo`, vira o botão principal ("Wishlist on Steam"). Com `demo`, aparece como botão secundário. |
| `itch` | Idem, na sequência. |
| `newsletter` | Idem ("Get the demo by email"). É o único canal que não depende de algoritmo: vale abrir antes do festival. |
| `youtube_channel`, `discord` | Botões ao lado do TikTok no bilhete da demo, na faixa do meio da página e nos créditos, e entram no `sameAs` do estúdio (JSON-LD). Hoje o TikTok é o único canal: o canal do YouTube que hospeda os dois trailers entra aqui, com o ok do dono. |
| `presskit` | Link "Press kit" na linha de imprensa dos créditos. |

A fila do botão principal é `demo > steam > itch > newsletter`. Com todos vazios (o estado de hoje), a barra diz "Follow the demo" e leva ao bilhete, e o bilhete leva ao TikTok.

**Os textos acompanham o link.** Toda frase que fala de data, loja ou demo tem uma versão por estado, e o `build.py` escolhe sozinho (função `estado`):

| Estado | Quando | Chaves usadas em `data/i18n/*.json` |
|---|---|---|
| `none` | nada preenchido (hoje) | `hero.status_demo`, `gate.title`, `gate.text`, `act4.release_dd`, `meta.description`, `meta.og_description` |
| `news` | só `newsletter` | `gate.text_news` (o resto como em `none`) |
| `store` | `steam` ou `itch`, sem `demo` | `gate.text_store`, `act4.release_dd_store` |
| `demo` | `demo` preenchido | `hero.status_demo_open`, `gate.title_open`, `gate.text_open`, `act4.release_dd_open`, `meta.description_open`, `meta.og_description_open` |

O link da loja entra também no JSON-LD (`sameAs` do jogo) e o da demo em `installUrl`. Mudou de estado? Leia as quatro frases na página antes de publicar.

No mesmo arquivo:

- `trailers`: os ids do YouTube, a duração e a data de publicação (vão para o JSON-LD).
- `flags.ai_note` e `flags.lobato_credit`: ligam e desligam a nota de uso de IA e o crédito a Monteiro Lobato no rodapé. Os dois textos são os da cartela do fim da demo do jogo, que lá estão marcados como rascunho à espera de decisão.
- `proof`: prova social (selo de festival, citação). Vazio, a faixa não aparece. O formato está comentado no próprio arquivo.

## Estrutura

```
index.html, pt-br/, es/, ja/   GERADOS (não editar)
404.html, sitemap.xml, robots.txt, site.webmanifest   GERADOS
src/template.html              o molde único das quatro páginas
data/i18n/*.json               os textos, um arquivo por língua
data/site.json                 links, trailers, interruptores, línguas
data/og.json                   as duas frases da imagem de compartilhamento, por língua
data/images.json               índice das imagens (escrito por tools/build_images.py)
assets/css/site.css            o estilo (um arquivo)
assets/js/site.js              o comportamento (um arquivo, sem texto dentro)
assets/img, assets/video, assets/fonts   mídia já convertida
tools/build.py                 gera as páginas
tools/build_video.sh           corta os laços de vídeo a partir do press kit do jogo
tools/build_images.py          converte as imagens (AVIF + WebP), os ícones e as imagens de compartilhamento
tools/build_fonts.sh           recorta as fontes do jogo (latinas e japonesa)
tools/_fixos/                  peças retocadas à mão: a chapa do título sem logo e os ícones dos itens
docs/PLANO-DE-VIDEO-E-VENDA.md o plano das peças de vídeo que faltam e onde entram
```

O molde entende quatro coisas: `{{chave}}` (texto com escape), `{{{chave}}}` (texto cru, pode ter `<i>`), `{{#each lista}}...{{/each}}`, `{{#if chave}}...{{else}}...{{/if}}`, e a etiqueta `<x-pic name="..." alt="...">`, que vira `<picture>` com AVIF, WebP, `srcset`, largura e altura. `@big:nome` vira o caminho do maior `.webp` da imagem (é o que o visor abre).

## Trocar imagem ou vídeo

O material vem do repositório do jogo, que os scripts só **leem** (`docs/presskit`, `Temp/e2e-shots`, as fontes e os retratos das lendas). O caminho padrão é `/Users/vitormartins/projects/unity-host-world-dropin-data-plane`; para outro, use `QUEBRANTO_JOGO=/caminho`.

```
zsh tools/build_video.sh                                  # laços .webm + .mp4 e os quadros parados (pede ffmpeg)
uv run --with pillow python tools/build_images.py         # imagens, ícones, og-*.jpg e data/images.json
zsh tools/build_fonts.sh                                  # fontes (usa uv para o fonttools)
python3 tools/build.py
```

- Cada corte de vídeo é uma linha do `build_video.sh` (arquivo, início, duração, x do recorte, peso em kbps). Se mudar os tempos do laço da dobra, mude também os `data-from` e `data-to` das legendas em `src/template.html`.
- **A HUD fica fora dos laços.** O material do press kit tem a HUD queimada (com o nome do chefe em inglês), e ela batia nos botões e nas legendas do site. Todo corte sai da faixa limpa do quadro (`Y0=130`, `ALT=770` no `build_video.sh`; `LIMPA_Y` no `build_images.py`). Material gravado sem HUD dispensa o recorte.
- Cada imagem é uma linha do `build_images.py` (arquivo, recorte, larguras). O script apaga de `assets/img` o que deixou de ser usado.
- **Três telas da UI estão recortadas de propósito** (`RECORTE_UI` no `build_images.py`), porque as capturas de hoje mostram estado de teste ou bug do jogo: Lendas (só o armário), Inventário (sem a matula) e Causos (só a página do folheto). Regravou as telas sem os defeitos? Troque a caixa por `None`.
- A UI do jogo aparece **na língua da página**: as capturas `ux_{pt-BR,en,es,ja}_*.png` viram `ui-*-{pt-br,en,es,ja}`. Regravou as telas no jogo? Rode o `build_images.py`.

## Como as línguas funcionam

- Cada língua tem URL própria e HTML próprio, com `hreflang` recíprocos, `x-default` no inglês, `canonical`, Open Graph, imagem de compartilhamento e JSON-LD na língua.
- O seletor da barra e os links do rodapé levam à URL da outra língua e guardam a escolha (`localStorage`).
- Na primeira visita, se o navegador prefere outra língua do site, aparece um convite pequeno no canto ("Esta página também existe em português"). **Nunca há redirecionamento**: quem recebeu um link em inglês abre a página em inglês. Dispensar o convite também é uma escolha e ele não volta.

## Parâmetros para testar e fotografar

- `?still` deixa tudo parado (a chapa do título, os laços em pausa, o botão dizendo "Ligar o movimento"); `?attract` começa o laço na hora.
- `?foto` carrega todas as imagens de uma vez e esconde o convite de língua, para a foto de página inteira.
- Os três valem pelo **nome exato** do parâmetro: um link de campanha como `?utm_campaign=fotos` não liga nenhum deles.
- Fotografar: `uv run -q --with playwright==1.65.3 python foto.py "http://localhost:8800/?foto" saida.png 1440 900 inteira`.

## Publicar

O GitHub Pages serve o branch `main`. Este trabalho está no branch `landing-nova`: publicar é juntar o branch na `main` e dar `push`, e isso é decisão do dono (nada aqui faz push sozinho).

## Antes de publicar, falta decidir

Ver a lista completa em `docs/PLANO-DE-VIDEO-E-VENDA.md` (seções 5 e 6). Em resumo: a redação do verbete "quebranto", a nota de IA e o crédito a Lobato, "teclado e mouse ou controle" na ficha, o canal do YouTube (`links.youtube_channel`), a revisão por nativo do espanhol e do japonês desta página, o teste em Safari, iPhone e leitor de tela, e as três telas do jogo que estão recortadas à espera de regravação (seção 6.1).
