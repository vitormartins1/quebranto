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
# A faixa SEM HUD das capturas de gameplay (1080 linhas): acima de 130 fica a barra de vida, abaixo de 900 os itens e a barra
# do chefe, com o nome dele em inglês. É a mesma faixa dos laços (tools/build_video.sh).
LIMPA_Y = (130, 900)
def limpa(x0=0, larg=1920):
    return (x0, LIMPA_Y[0], x0 + larg, LIMPA_Y[1])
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
salva(abre(Q + 'card-fight.png').crop(limpa()), 'act-fight', [1920, 1280, 800], 70)   # o Boitatá cuspindo fogo
for pasta, sufixo in LINGUAS.items():
    salva(abre(f'{UX}ux_{sufixo}_23_vitoria_frase.png').crop((0, 44, 1920, 848)), f'act-demo-{pasta}', [1920, 1280, 800], 76)

# ---------- trailers (pôster 16:9) e quadros dos laços ----------
salva(abre(Q + 'shot-boitata.png').crop(limpa(420, 1368)), 'poster-gameplay', [1368, 800], 72)   # 16:9 da faixa sem HUD
salva(abre(PRESS + 'quebranto_prologue_2.jpg').crop((0, 131, 1452, 948)), 'poster-story', [1280, 800], 74)
for n in ['lobisomem', 'boitata', 'mapinguari', 'curupira', 'cuca', 'combat']:
    salva(abre(Q + f'poster-{n}.png'), f'poster-{n}', [800], 66, avif=False)

# ---------- quem ficou no Sítio: medalhões (1:1, mostrados redondos), cada um no seu canto, na conversa com o andarilho ----------
# São quadros do jogo andando (tools/build_video.sh), não closes de cutscene: nítidos no tamanho em que aparecem (até 152 px).
# Retratos gravados de propósito no jogo trocam estas quatro linhas (e podem voltar a ser grandes).
def medalhao(src, caixa, nome):
    salva(abre(src).crop(caixa).resize((360, 360), Image.LANCZOS), nome, [360], 80)
medalhao(Q + 'benta.png', (1130, 420, 1450, 740), 'elder-benta')
medalhao(Q + 'barnabe.png', (400, 390, 760, 750), 'elder-barnabe')
medalhao(Q + 'nastacia.png', (460, 330, 820, 690), 'elder-nastacia')
medalhao(JOGO + 'Temp/e2e-shots/conversa_rabico.jpg', (765, 385, 995, 615), 'elder-rabico')
# AS CRIANÇAS DO SÍTIO (11/12/2026, o dono: "os outros 4 personagens ali embaixo também"): recortes já quadrados (360 px) dos closes
# do prólogo (o perfil gravar_trecho na cena prologo_paralelo, no ponto da fala de cada uma), guardados em tools/_fixos
for k in ['emilia', 'narizinho', 'pedrinho', 'visconde']:
    salva(abre(FIXOS + f'elder-{k}.png'), f'elder-{k}', [360], 80)

# ---------- a prateleira do armário: as miniaturas do próprio jogo sobre a madeira verde ----------
for n in ['lobisomem', 'cuca', 'boitata', 'mapinguari', 'curupira', 'saci']:
    t = Image.open(f'{LENDAS}Thumb_{n}.png').convert('RGBA')
    fundo = Image.new('RGBA', t.size, (23, 37, 32, 255)); fundo.alpha_composite(t)
    salva(fundo.convert('RGB'), f'thumb-{n}', [288], 78, avif=False)

# ---------- os itens (recortes da mesa do inventário, feitos à mão) ----------
for f in sorted(os.listdir(FIXOS)):
    if f.startswith('item-'):
        shutil.copy(FIXOS + f, OUT + f)
        im = Image.open(FIXOS + f); indice[f[:-5]] = {'w': im.width, 'h': im.height, 'widths': [], 'avif': False}

# Três ícones são REMONTADOS a partir do ícone do próprio jogo (Assets/_Project/Art/Icons, com alfa), porque o recorte da mesa
# trazia o que é da HUD e não do item: o contador "3" e "2" do mel e da rapadura, e o bodoque no estado "em destaque".
ICONES = JOGO + 'Assets/_Project/Art/Icons/'
def disco(im, cx, cy, raio, centro, borda):
    """Repinta o miolo do medalhão (um degradê radial do centro para a borda), com a beirada suavizada."""
    k = 4; lado = raio * 2 * k
    grad = Image.new('RGB', (lado, lado)); px = grad.load()
    for y in range(lado):
        for x in range(lado):
            t = min(1, (((x - lado / 2) ** 2 + (y - lado / 2) ** 2) ** .5) / (lado / 2)) ** 1.6
            px[x, y] = tuple(round(a + (b - a) * t) for a, b in zip(centro, borda))
    masc = Image.new('L', (lado, lado), 0); ImageDraw.Draw(masc).ellipse([0, 0, lado - 1, lado - 1], fill=255)
    im.paste(grad.resize((raio * 2, raio * 2), Image.LANCZOS), (cx - raio, cy - raio), masc.resize((raio * 2, raio * 2), Image.LANCZOS))

def cola_icone(im, arq, altura, cx, cy, recorte=None):
    ic = Image.open(ICONES + arq).convert('RGBA'); ic = ic.crop(ic.getbbox())
    if recorte:   # (frações da caixa do ícone: a peça comprida mostra só a ponta, o que a identifica, no medalhão de 100 px)
        x0, y0, x1, y1 = recorte; ic = ic.crop((round(ic.width * x0), round(ic.height * y0), round(ic.width * x1), round(ic.height * y1)))
    ic = ic.resize((round(ic.width * altura / ic.height), altura), Image.LANCZOS)
    im.paste(ic, (round(cx - ic.width / 2), round(cy - ic.height / 2)), ic)

def item_da_matula(base, icone, altura, cy, nome):
    """Mel e rapadura: o aro do recorte fica; o quadrante de baixo à direita (onde estava o número) vem espelhado da esquerda."""
    im = Image.open(FIXOS + base).convert('RGB'); cx = 86; ccy = 86; px = im.load(); orig = im.copy().load()
    for y in range(ccy, im.height):
        for x in range(cx, im.width):
            if ((x - cx) ** 2 + (y - ccy) ** 2) ** .5 >= 56: px[x, y] = orig[2 * cx - x, y]
    disco(im, cx, ccy, 63, (58, 38, 26), (38, 24, 17))
    cola_icone(im, icone, altura, cx, cy)
    im.save(f'{OUT}{nome}.webp', quality=90, method=6); indice[nome] = {'w': im.width, 'h': im.height, 'widths': [], 'avif': False}
item_da_matula('item-honey.webp', 'Resources/Matula/Mel.png', 112, 88, 'item-honey')
item_da_matula('item-rapadura.webp', 'Resources/Matula/Rapadura.png', 84, 88, 'item-rapadura')
# o bodoque em repouso: a toalhinha do recorte da faca, com o miolo repintado e o ícone do jogo por cima
im = Image.open(FIXOS + 'item-knife.webp').convert('RGB'); disco(im, 86, 82, 50, (34, 52, 45), (22, 35, 31))
cola_icone(im, 'Equip/Weapon_Bodoque.png', 84, 86, 82)
im.save(f'{OUT}item-slingshot.webp', quality=90, method=6); indice['item-slingshot'] = {'w': im.width, 'h': im.height, 'widths': [], 'avif': False}
# AS ARMAS NOVAS do "arsenal humilde" (11/12/2026, depois da demo): a mesma toalhinha do bodoque com o ícone do jogo por cima
# (Assets/_Project/Art/Icons/Equip, renderizados pelo tools/blender/icone_item.py do jogo). Os escudos e a roda pedem o ícone
# maior (são redondos); as armas compridas vão na diagonal, como o facão
for nome in [('item-lid', 'Equip/Shield_TampaDePanela.png', 92), ('item-wheel', 'Equip/Shield_RodaDeCarro.png', 92),
                          ('item-trowel', 'Equip/Weapon_ColherDePedreiro.png', 96), ('item-sickle', 'Equip/Weapon_FoiceDeBananeira.png', 96),
                          ('item-bamboo', 'Equip/Weapon_BambuDePegarFruta.png', 96, (0.42, 0.0, 1.0, 0.58)),
                          ('item-lantern', 'Equip/Weapon_Lampiao.png', 92), ('item-torch', 'Equip/Weapon_TochaDePalha.png', 96, (0.25, 0.0, 1.0, 0.75))]:
    # (o bambu inteiro vira um risco no medalhão: vai só a ponta com as três lascas; a tocha, os três quartos de cima)
    nome, arq, altura, *rec = nome
    im = Image.open(FIXOS + 'item-knife.webp').convert('RGB'); disco(im, 86, 82, 50, (34, 52, 45), (22, 35, 31))
    cola_icone(im, arq, altura, 86, 82, rec[0] if rec else None)
    im.save(f'{OUT}{nome}.webp', quality=90, method=6); indice[nome] = {'w': im.width, 'h': im.height, 'widths': [], 'avif': False}

# ---------- o mundo e as capturas ----------
salva(abre(Q + 'shot-path.png').crop(limpa(276, 1368)), 'shot-path', [1368, 800], 74)     # a trilha do Sítio (o pilar do mundo)
salva(abre(PRESS + 'quebranto_landing_trilha_barranco.jpg'), 'shot-trail', [1600, 800], 72)   # (11/12) a trilha do barranco, HUD nova
salva(abre(PRESS + 'quebranto_landing_caminho_pasto.jpg'), 'shot-road', [1600, 800], 72)     # (11/12) o caminho do pasto e a serra (a entrada antiga tinha o poste na frente)
salva(abre(PRESS + 'quebranto_landing_porteira_veu.jpg').crop(FAIXA), 'shot-gate', [1600, 800], 72)   # (11/12) a porteira e o véu roxo
salva(abre(PRESS + 'quebranto_landing_lobisomem_curral.jpg'), 'shot-lobisomem', [1600, 800], 72)   # (11/12) a luta no curral, HUD nova, o véu roxo (o nome é igual nas 4 línguas)
salva(abre(Q + 'shot-mapinguari.png').crop(limpa(276, 1368)), 'shot-mapinguari', [1368, 800], 72)

# ---------- a UI do jogo, na língua da página (texto: qualidade alta) ----------
# RECORTES que tiram o que hoje é estado de teste ou bug do jogo nas capturas de Temp/e2e-shots (ver docs/PLANO-DE-VIDEO-E-VENDA.md):
#   Lendas:     só o armário. Fora o contador ("15 desencantadas") e a prateleira com as 15 lendas, que são o estado de teste.
#   Inventário: o item em destaque e a mão direita. Fora a matula, cuja linha de notas vaza marcação em ja e encavala em pt-BR.
#   Causos:     a página da esquerda do folheto (xilogravura, título e mote). Fora o varal, onde o título da capa quebra no meio
#               da palavra, e o pé da página, onde "Onde se ouviu" estoura a moldura.
# Quando as telas forem regravadas sem esses defeitos, troque cada caixa por None para voltar à tela inteira.
RECORTE_UI = {
    'ui-legends':   lambda pasta: (76, 128, 1844, 853),
    'ui-inventory': lambda pasta: (650, 150, 1848, 824),
    'ui-causos':    lambda pasta: (243, 458, 943, 908 if pasta == 'ja' else 885),
    'ui-title':     lambda pasta: None,
}
for pasta, sufixo in LINGUAS.items():
    for nome, tela in [('ui-legends', '13_lendas'), ('ui-inventory', '12_mesa'), ('ui-causos', '15_causos'), ('ui-title', '26_titulo')]:
        im = abre(f'{UX}ux_{sufixo}_{tela}.png'); caixa = RECORTE_UI[nome](pasta)
        if caixa: im = im.crop(caixa)
        salva(im, f'{nome}-{pasta}', [1600, 800], 82)

# ---------- xilogravuras dos causos: tinta com alfa, para assentar no papel ----------
for nome, arq in [('xilo-gente', 'Xilo_gente'), ('xilo-lugares', 'Xilo_lugares')]:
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

# ---------- a imagem de compartilhamento (1200x630), uma por língua: o Lobisomem de frente no curral, o logo e a frase ----------
def fonte(arq, tam, ja=False):
    return ImageFont.truetype((FONTES_JA if ja else FONTES) + arq, tam)

def espacado(d, xy, texto, f, cor, esp):
    x, y = xy
    for ch in texto:
        d.text((x, y), ch, font=f, fill=cor); x += d.textlength(ch, font=f) + esp

def largura_espacada(d, texto, f, esp):
    return sum(d.textlength(ch, font=f) + esp for ch in texto) - esp

textos = json.load(open(SITE + 'data/og.json', encoding='utf-8')) if os.path.exists(SITE + 'data/og.json') else {}
# O Lobisomem DE FRENTE, de pé sobre o andarilho, com a marca vermelha do crítico aberta no peito (trailer de história, 62,8 s):
# a faixa sem HUD ocupa os 472 px de cima; embaixo o quadro some no breu, onde entram o logo e as duas frases.
quadro = abre(Q + 'og-lobisomem.png').crop((160, LIMPA_Y[0], 1760, 760)).resize((1200, 472), Image.LANCZOS)
base = Image.new('RGB', (1200, 630), BREU); base.paste(quadro, (0, 0))
sombra = Image.new('L', (1, 630)); sombra.putdata([round(255 * max(0, min(1, (y - 300) / 172)) ** 1.25) for y in range(630)])
sombra = sombra.resize((1200, 630)); base.paste(Image.new('RGB', (1200, 630), BREU), (0, 0), sombra)
topo = Image.new('L', (1, 630)); topo.putdata([round(255 * max(0, 1 - y / 120) * 0.35) for y in range(630)])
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

# ---------- faxina: o que sobrou de versões anteriores (outra largura, outro nome) sai da pasta ----------
esperados = {'favicon.svg', 'favicon-32.png', 'apple-touch-icon.png', 'icon-512.png'} | {f'og-{p}.jpg' for p in LINGUAS}
for nome, im in indice.items():
    if not im['widths']: esperados.add(f'{nome}.webp')
    for w in im['widths']:
        esperados.add(f'{nome}-{w}.webp')
        if im['avif']: esperados.add(f'{nome}-{w}.avif')
for f in sorted(os.listdir(OUT)):
    if f not in esperados and not f.startswith('.'):
        os.remove(OUT + f); print('apagado (não é mais usado):', f)

json.dump(indice, open(SITE + 'data/images.json', 'w'), indent=1, sort_keys=True)
print('avif:', AVIF, '| imagens no índice:', len(indice))
