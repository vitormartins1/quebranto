"""Converte o material do jogo (só LEITURA) para o site: AVIF + WebP nas larguras de uso, e escreve data/images.json,
o índice que o tools/build.py usa para montar <picture> com srcset.

uso:  uv run --with pillow python tools/build_images.py
      QUEBRANTO_JOGO=/caminho/do/repo uv run --with pillow python tools/build_images.py

Fontes:
  - capturas do press kit            docs/presskit/screenshots/*.jpg
  - a UI nas 4 línguas               Temp/e2e-shots/ux_{pt-BR,en,es,ja}_*.png
  - retratos do armário das lendas   Assets/_Project/Art/UI/Legends/Thumb_*.png
  - xilogravuras dos causos          Assets/_Project/Art/UI/Causos/Xilo_*.png
  - quadros de vídeo                 tools/_quadros/*.png (gerados por tools/build_video.sh)
  - peças retocadas à mão            tools/_fixos/ (a chapa do título sem logo nem menu, os ícones dos itens)
Para trocar uma imagem: mude a linha dela aqui, rode este script e depois o tools/build.py.
"""
import json, os, shutil, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, features

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
JOGO = os.environ.get('QUEBRANTO_JOGO', '/Users/vitormartins/projects/unity-host-world-dropin-data-plane').rstrip('/') + '/'
OUT, Q, FIXOS = SITE + 'assets/img/', SITE + 'tools/_quadros/', SITE + 'tools/_fixos/'
PRESS, UX = JOGO + 'docs/presskit/screenshots/', JOGO + 'Temp/e2e-shots/'
LENDAS, XILO = JOGO + 'Assets/_Project/Art/UI/Legends/', JOGO + 'Assets/_Project/Art/UI/Causos/'
FONTES, FONTES_JA = JOGO + 'Assets/_Project/Art/Fonts/Benzedura/', JOGO + 'Assets/_Project/Art/Fonts/Japones/'
AVIF = features.check('avif')
LINGUAS = {'en': 'en', 'pt-br': 'pt-BR', 'es': 'es', 'ja': 'ja'}   # pasta do site -> sufixo das capturas do jogo
FAIXA = (0, 131, 1920, 948)   # a área de imagem das cenas em 2,35:1 (sem as barras pretas)
os.makedirs(OUT, exist_ok=True)
indice = {}


def abre(p):
    return Image.open(p).convert('RGB')


def salva(im, nome, larguras, q=74, avif=True):
    """Grava nome-LARGURA.webp (e .avif) para cada largura pedida e anota no índice."""
    larguras = sorted({min(w, im.width) for w in larguras})
    for w in larguras:
        r = im if w == im.width else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        r.save(f'{OUT}{nome}-{w}.webp', quality=q, method=6)
        if AVIF and avif:
            r.save(f'{OUT}{nome}-{w}.avif', quality=max(q - 20, 42), speed=4)
    indice[nome] = {'w': im.width if im.width <= larguras[-1] else larguras[-1],
                    'h': round(im.height * larguras[-1] / im.width), 'widths': larguras, 'avif': bool(AVIF and avif)}
    kb = sum(os.path.getsize(f'{OUT}{nome}-{w}.webp') for w in larguras) // 1024
    print(f'{nome:28s} {im.size} {larguras} webp {kb} KB')


# ---------- a dobra ----------
salva(abre(FIXOS + 'hero-1920.webp'), 'hero-plate', [1920, 1280], 78)
salva(abre(FIXOS + 'hero-m.webp'), 'hero-plate-m', [800], 74)
salva(abre(Q + 'hero-still.png'), 'hero-still', [1280, 800], 70)
salva(abre(Q + 'hero-still-m.png'), 'hero-still-m', [480], 72)

# ---------- cartelas dos atos (2,39:1) ----------
salva(abre(PRESS + 'quebranto_prologue_4.jpg').crop(FAIXA), 'act-lullaby', [1920, 1280, 800], 72)
salva(abre(PRESS + 'quebranto_gameplay_4.jpg').crop(FAIXA), 'act-legends', [1920, 1280, 800], 72)
salva(abre(Q + 'card-fight.png').crop((0, 92, 1920, 896)), 'act-fight', [1920, 1280, 800], 70)
for pasta, sufixo in LINGUAS.items():
    salva(abre(f'{UX}ux_{sufixo}_23_vitoria_frase.png').crop((0, 44, 1920, 848)), f'act-demo-{pasta}', [1920, 1280, 800], 76)

# ---------- trailers (pôster 16:9) e quadros dos laços ----------
salva(abre(Q + 'shot-boitata.png'), 'poster-gameplay', [1600, 1280, 800], 72)
salva(abre(PRESS + 'quebranto_prologue_2.jpg').crop((0, 131, 1452, 948)), 'poster-story', [1280, 800], 74)
for n in ['lobisomem', 'boitata', 'mapinguari', 'cuca', 'combat']:
    salva(abre(Q + f'poster-{n}.png'), f'poster-{n}', [800], 66, avif=False)

# ---------- quem ficou no Sítio (retratos 4:5) ----------
def retrato(src, caixa, nome):
    salva(abre(src).crop(caixa).resize((480, 600), Image.LANCZOS), nome, [480], 76)
retrato(PRESS + 'quebranto_prologue_1.jpg', (604, 131, 1258, 948), 'elder-benta')
retrato(PRESS + 'quebranto_prologue_3.jpg', (667, 131, 1287, 906), 'elder-barnabe')
retrato(Q + 'nastacia.png', (455, 330, 835, 805), 'elder-nastacia')
retrato(UX + 'ux_en_25_legenda_cena.png', (700, 148, 1340, 948), 'elder-rabico')

# ---------- a prateleira do armário: as miniaturas do próprio jogo sobre a madeira verde ----------
for n in ['lobisomem', 'cuca', 'boitata', 'mapinguari', 'saci']:
    t = Image.open(f'{LENDAS}Thumb_{n}.png').convert('RGBA')
    fundo = Image.new('RGBA', t.size, (23, 37, 32, 255)); fundo.alpha_composite(t)
    salva(fundo.convert('RGB'), f'thumb-{n}', [288], 78, avif=False)

# ---------- os itens (recortes da mesa do inventário, feitos à mão) ----------
for f in sorted(os.listdir(FIXOS)):
    if f.startswith('item-'):
        shutil.copy(FIXOS + f, OUT + f)
        im = Image.open(FIXOS + f); indice[f[:-5]] = {'w': im.width, 'h': im.height, 'widths': [], 'avif': False}

# ---------- o mundo e as capturas ----------
salva(abre(PRESS + 'quebranto_gameplay_6.jpg'), 'shot-road', [1600, 800], 72)
salva(abre(Q + 'shot-lobisomem.png'), 'shot-lobisomem', [1600, 800], 72)
salva(abre(Q + 'shot-mapinguari.png'), 'shot-mapinguari', [1600, 800], 72)

# ---------- a UI do jogo, na língua da página (texto: qualidade alta) ----------
for pasta, sufixo in LINGUAS.items():
    for nome, tela in [('ui-legends', '13_lendas'), ('ui-inventory', '12_mesa'), ('ui-causos', '15_causos'), ('ui-title', '26_titulo')]:
        salva(abre(f'{UX}ux_{sufixo}_{tela}.png'), f'{nome}-{pasta}', [1600, 800], 80)

# ---------- xilogravuras dos causos: tinta com alfa, para assentar no papel ----------
for nome, arq in [('xilo-gente', 'Xilo_gente'), ('xilo-lugares', 'Xilo_lugares'), ('xilo-setimo', 'Xilo_OSetimoFilho')]:
    g = Image.open(f'{XILO}{arq}.png').convert('L')
    alfa = g.point(lambda v: max(0, min(255, round((0.62 - v / 255) / 0.34 * 255))))
    im = Image.new('RGBA', g.size, (28, 22, 17, 0)); im.putalpha(alfa); im = im.crop(im.getbbox())
    im.save(f'{OUT}{nome}.webp', lossless=True, method=6)
    indice[nome] = {'w': im.width, 'h': im.height, 'widths': [], 'avif': False}
    print(f'{nome:28s} {im.size} webp {os.path.getsize(f"{OUT}{nome}.webp") // 1024} KB')


# ---------- o olho do logo, desenhado (o mesmo traçado do SVG do site) ----------
def bezier(p0, p1, p2, p3, n=24):
    return [tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3))
            for t in (i / n for i in range(n + 1))]

def quad(p0, p1, p2, n=24):
    return [tuple((1 - t) ** 2 * a + 2 * (1 - t) * t * b + t * t * c for a, b, c in zip(p0, p1, p2)) for t in (i / n for i in range(n + 1))]

BOLA = bezier((60, 2), (100, 2), (118, 22), (118, 56)) + bezier((118, 56), (118, 90), (100, 110), (60, 110)) + \
       bezier((60, 110), (20, 110), (2, 90), (2, 56)) + bezier((2, 56), (2, 22), (20, 2), (60, 2))
PALPEBRA = quad((22, 59), (60, 70), (98, 59)) + quad((98, 59), (60, 83), (22, 59))
CILIOS = [[(35, 66), (32.5, 80), (39.5, 67.4)], [(46.4, 69.2), (46.9, 84), (51, 70.4)], [(57.8, 70.8), (61, 85.5), (62.4, 70.8)],
          [(69.2, 70.4), (76, 84), (73.7, 69.2)], [(80.6, 67.6), (91, 79.5), (85, 65.8)]]
CERA, BREU, BRASA = (242, 229, 204), (11, 14, 12), (233, 162, 59)

def olho(altura, cor=CERA, tinta=BREU):
    """O O de olho fechado, em RGBA, com a altura pedida (traçado 120x112)."""
    k = altura / 112 * 4
    im = Image.new('RGBA', (round(120 * k), round(112 * k)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    esc = lambda pts: [(x * k, y * k) for x, y in pts]
    d.polygon(esc(BOLA), fill=cor + (255,)); d.polygon(esc(PALPEBRA), fill=tinta + (255,))
    for c in CILIOS: d.polygon(esc(c), fill=tinta + (255,))
    return im.resize((round(120 * altura / 112), altura), Image.LANCZOS)

# ícones: o O de olho fechado sobre a noite
def icone(lado, nome, raio=0.22):
    k = 4; im = Image.new('RGBA', (lado * k, lado * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, lado * k - 1, lado * k - 1], radius=round(lado * k * raio), fill=BREU + (255,))
    o = olho(round(lado * k * 0.62)); im.alpha_composite(o, ((lado * k - o.width) // 2, (lado * k - o.height) // 2))
    im.resize((lado, lado), Image.LANCZOS).save(SITE + nome)
icone(32, 'assets/img/favicon-32.png'); icone(180, 'assets/img/apple-touch-icon.png', raio=0); icone(512, 'assets/img/icon-512.png')
svg_bola = 'M60 2C100 2 118 22 118 56s-18 54-58 54S2 90 2 56 20 2 60 2Z'
svg_cilios = 'M35 66l-2.5 14 7-12.6zM46.4 69.2l.5 14.8 4.1-13.6zM57.8 70.8l3.2 14.7 1.4-14.7zM69.2 70.4l6.8 13.6-2.3-14.8zM80.6 67.6l10.4 11.9-6-13.7z'
open(SITE + 'assets/img/favicon.svg', 'w').write(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 160"><rect width="160" height="160" rx="34" fill="#0b0e0c"/>'
    f'<g transform="translate(20 24)"><path fill="#f2e5cc" d="{svg_bola}"/><path fill="#0b0e0c" d="M22 59Q60 70 98 59Q60 83 22 59Z"/>'
    f'<path fill="#0b0e0c" d="{svg_cilios}"/></g></svg>\n')

# ---------- a imagem de compartilhamento (1200x630), uma por língua: o Lobisomem no curral, o logo e a frase ----------
def fonte(arq, tam, ja=False):
    return ImageFont.truetype((FONTES_JA if ja else FONTES) + arq, tam)

def espacado(d, xy, texto, f, cor, esp):
    x, y = xy
    for ch in texto:
        d.text((x, y), ch, font=f, fill=cor); x += d.textlength(ch, font=f) + esp

def largura_espacada(d, texto, f, esp):
    return sum(d.textlength(ch, font=f) + esp for ch in texto) - esp

textos = json.load(open(SITE + 'data/og.json', encoding='utf-8')) if os.path.exists(SITE + 'data/og.json') else {}
base = abre(PRESS + 'quebranto_gameplay_4.jpg').crop((430, 300, 1630, 930))
sombra = Image.new('L', (1, 630)); sombra.putdata([round(255 * max(0, min(1, (y - 330) / 190)) ** 1.1 * 0.96) for y in range(630)])
sombra = sombra.resize((1200, 630)); base.paste(Image.new('RGB', (1200, 630), BREU), (0, 0), sombra)
topo = Image.new('L', (1, 630)); topo.putdata([round(255 * max(0, 1 - y / 150) * 0.45) for y in range(630)])
base.paste(Image.new('RGB', (1200, 630), BREU), (0, 0), topo.resize((1200, 630)))
for pasta in LINGUAS:
    t = textos.get(pasta, {}); ja = pasta == 'ja'
    im = base.copy().convert('RGBA'); d = ImageDraw.Draw(im)
    S = 124; f = fonte('Alegreya-Black.ttf', S)
    larg = d.textlength('QUEBRANT', font=f); o = olho(round(S * 0.665)); total = larg + S * 0.035 + o.width
    x0 = (1200 - total) / 2; base_y = 528
    d.text((x0, base_y), 'QUEBRANT', font=f, fill=CERA, anchor='ls')
    im.alpha_composite(o, (round(x0 + larg + S * 0.035), round(base_y + S * 0.012 - o.height)))
    d = ImageDraw.Draw(im)
    if t.get('tagline'):
        ft = fonte('NotoSansJP-Bold.otf', 20, True) if ja else fonte('AlegreyaSans-Medium.ttf', 21)
        esp = 5 if ja else 5.2; w = largura_espacada(d, t['tagline'], ft, esp)
        espacado(d, ((1200 - w) / 2, 548), t['tagline'], ft, BRASA, esp)
    if t.get('genre'):
        fg = fonte('NotoSerifJP-Bold.otf', 26, True) if ja else fonte('Alegreya-Regular.ttf', 30)
        d.text((600, 606), t['genre'], font=fg, fill=CERA, anchor='ms')
    im.convert('RGB').save(f'{OUT}og-{pasta}.jpg', quality=86, optimize=True, progressive=True)
    print(f'og-{pasta}.jpg', os.path.getsize(f'{OUT}og-{pasta}.jpg') // 1024, 'KB')

json.dump(indice, open(SITE + 'data/images.json', 'w'), indent=1, sort_keys=True)
print('avif:', AVIF, '| imagens no índice:', len(indice))
