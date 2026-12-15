#!/usr/bin/env python3
"""Gera o site estático do QUEBRANTO: uma página por língua, a partir de UM molde e de um arquivo de textos por língua.

    python3 tools/build.py            gera index.html, pt-br/, es/, ja/, 404.html, sitemap.xml, robots.txt, site.webmanifest
    python3 tools/build.py --check    só confere (chaves que faltam, imagens que faltam, letras japonesas fora da fonte)

Só usa a biblioteca padrão do Python 3. Entradas:
    src/template.html        o molde (um só para as 4 línguas)
    data/i18n/<língua>.json  os textos de cada língua (en é a referência das chaves)
    data/site.json           o ÚNICO lugar dos links (demo, loja, newsletter...), dos trailers e dos interruptores
    data/images.json         o índice das imagens (escrito por tools/build_images.py)

O molde entende quatro coisas:
    {{a.b}}                      o texto da chave a.b, com escape de HTML (serve em atributo)
    {{{a.b}}}                    o texto cru (a chave pode ter <i>, <br>...)
    {{#each lista}}..{{/each}}   repete o trecho; dentro dele, {{this.campo}}
    {{#if chave}}..{{else}}..{{/if}}
    <x-pic name="..." alt="..." sizes="..." class="..." eager>   vira <picture> com AVIF, WebP, srcset, largura e altura
"""
import hashlib, html, json, os, re, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ler = lambda *p: open(os.path.join(RAIZ, *p), encoding='utf-8').read()
carrega = lambda *p: json.loads(ler(*p))
avisos = []


# ---------------------------------------------------------------- o molde
class Faltou(KeyError):
    pass


def busca(ctx, caminho):
    """Procura a.b.c na pilha de contextos (o mais interno primeiro)."""
    partes = caminho.split('.')
    for escopo in reversed(ctx):
        v = escopo
        try:
            for p in partes:
                v = v[int(p)] if isinstance(v, list) else v[p]
            return v
        except (KeyError, IndexError, ValueError, TypeError):
            continue
    raise Faltou(caminho)


TOKEN = re.compile(r'\{\{\{\s*([\w.\-]+)\s*\}\}\}|\{\{\s*(#each|#if|/each|/if|else)\s*([\w.\-]*)\s*\}\}|\{\{\s*([\w.\-]+)\s*\}\}')


def analisa(fonte):
    """Transforma o molde numa árvore: texto, variável, each, if."""
    raiz = []; pilha = [raiz]; abertos = []; pos = 0
    for m in TOKEN.finditer(fonte):
        if m.start() > pos:
            pilha[-1].append(('txt', fonte[pos:m.start()]))
        pos = m.end()
        cru, bloco, arg, var = m.groups()
        if cru:
            pilha[-1].append(('raw', cru))
        elif var:
            pilha[-1].append(('var', var))
        elif bloco in ('#each', '#if'):
            no = [bloco[1:], arg, [], []]
            pilha[-1].append(no); abertos.append(no); pilha.append(no[2])
        elif bloco == 'else':
            pilha.pop(); pilha.append(abertos[-1][3])
        else:
            if not abertos or abertos[-1][0] != bloco[1:]:
                raise SyntaxError(f'molde: {{{{{bloco}}}}} sem abertura (perto do caractere {m.start()})')
            abertos.pop(); pilha.pop()
    if abertos:
        raise SyntaxError(f'molde: {{{{#{abertos[-1][0]} {abertos[-1][1]}}}}} não foi fechado')
    pilha[-1].append(('txt', fonte[pos:]))
    return raiz


def monta(arvore, ctx):
    out = []
    for no in arvore:
        tipo = no[0]
        if tipo == 'txt':
            out.append(no[1])
        elif tipo == 'var':
            out.append(html.escape(str(busca(ctx, no[1])), quote=True))
        elif tipo == 'raw':
            out.append(str(busca(ctx, no[1])))
        elif tipo == 'each':
            for item in busca(ctx, no[1]):
                out.append(monta(no[2], ctx + [{'this': item}]))
        elif tipo == 'if':
            try:
                v = busca(ctx, no[1])
            except Faltou:
                v = None
            out.append(monta(no[2] if v else no[3], ctx))
    return ''.join(out)


# ---------------------------------------------------------------- imagens
def picture(atribs, imagens, raiz_rel):
    a = dict(re.findall(r'([\w-]+)="([^"]*)"', atribs))
    soltos = set(re.sub(r'[\w-]+="[^"]*"', '', atribs).split())
    nome = a['name']
    if nome not in imagens:
        raise Faltou(f'imagem "{nome}" não está em data/images.json (rode tools/build_images.py)')
    im = imagens[nome]; base = f'{raiz_rel}assets/img/{nome}'
    classe = f' class="{a["class"]}"' if a.get('class') else ''
    carga = ' fetchpriority="high" decoding="async"' if 'eager' in soltos else ' loading="lazy" decoding="async"'
    alt = a.get('alt', '')
    if not im['widths']:       # arquivo único (ícones, xilogravuras)
        return f'<img{classe} src="{base}.webp" width="{im["w"]}" height="{im["h"]}" alt="{alt}"{carga}>'
    tamanhos = a.get('sizes', '100vw')
    conj = lambda ext: ', '.join(f'{base}-{w}.{ext} {w}w' for w in im['widths'])
    maior = im['widths'][-1]
    img = f'<img{classe} src="{base}-{maior}.webp" srcset="{conj("webp")}" sizes="{tamanhos}" width="{im["w"]}" height="{im["h"]}" alt="{alt}"{carga}>'
    if len(im['widths']) == 1:
        img = f'<img{classe} src="{base}-{maior}.webp" width="{im["w"]}" height="{im["h"]}" alt="{alt}"{carga}>'
    if not im['avif']:
        return img
    fonte_avif = f'<source type="image/avif" srcset="{conj("avif")}" sizes="{tamanhos}">'
    return f'<picture>{fonte_avif}{img}</picture>'


def maior(nome, imagens, raiz_rel):
    """@big:nome no molde vira o caminho do maior .webp da imagem (o que o visor abre)."""
    if nome not in imagens:
        raise Faltou(f'imagem "{nome}" não está em data/images.json (rode tools/build_images.py)')
    ws = imagens[nome]['widths']
    return f'{raiz_rel}assets/img/{nome}-{ws[-1]}.webp' if ws else f'{raiz_rel}assets/img/{nome}.webp'


# ---------------------------------------------------------------- contexto de cada página
def chaves(d, pref=''):
    for k, v in d.items():
        if isinstance(v, dict):
            yield from chaves(v, pref + k + '.')
        else:
            yield pref + k


def estado(site):
    """Em que pé está o lançamento, pelo que há em data/site.json. Cada texto que fala de data, loja ou demo tem uma versão por estado:
         demo   há link de demo                       -> hero.status_demo_open, gate.title_open, gate.text_open, act4.release_dd_open, meta.description_open
         store  há Steam ou itch.io, sem demo         -> gate.text_store, act4.release_dd_store
         news   só há newsletter                      -> gate.text_news
         none   nada publicado (o estado de hoje)     -> os textos sem sufixo
    """
    L = site['links']
    return 'demo' if L.get('demo') else 'store' if (L.get('steam') or L.get('itch')) else 'news' if L.get('newsletter') else 'none'


def textos_do_estado(t, est):
    escolhe = lambda grupo, chave, sufixos: t[grupo].get(chave + sufixos.get(est, ''), t[grupo][chave])
    return {
        'status': escolhe('hero', 'status_demo', {'demo': '_open'}),
        'gate_title': escolhe('gate', 'title', {'demo': '_open'}),
        'gate_text': escolhe('gate', 'text', {'demo': '_open', 'store': '_store', 'news': '_news'}),
        'release': escolhe('act4', 'release_dd', {'demo': '_open', 'store': '_store'}),
        'description': escolhe('meta', 'description', {'demo': '_open'}),
        'og_description': escolhe('meta', 'og_description', {'demo': '_open'}),
    }


def cta(site, t, raiz_rel):
    """A fila do botão principal: o primeiro link preenchido em data/site.json vence."""
    L = site['links']
    fila = [k for k in ('demo', 'steam', 'itch', 'newsletter') if L.get(k)]
    if fila:
        k = fila[0]
        principal = {'href': L[k], 'short': t['cta'][k + '_short'], 'external': True, 'main_href': L[k], 'main_label': t['cta'][k]}
    else:   # nada publicado ainda: a barra leva ao bilhete da demo, e o bilhete leva ao TikTok
        principal = {'href': '#follow', 'short': t['cta']['follow_short'], 'external': False,
                     'main_href': L['tiktok'], 'main_label': t['cta']['tiktok']}
    extras = [{'href': L[k], 'label': t['cta'][k]} for k in fila[1:]]
    if fila:
        extras.append({'href': L['tiktok'], 'label': t['cta']['tiktok']})
    outros = [{'href': L[k], 'label': t['cta'][k]} for k in ('youtube_channel', 'journiarc', 'discord') if L.get(k)]
    principal['extras'] = extras + outros
    principal['channels'] = outros      # os canais além do TikTok, para o rodapé e o meio da página
    return principal


def trailers_da_lingua(site, codigo):
    """O trailer na língua da página: `id_<código>` quando existe (o PT tem letreiros e falas em português), senão o `id` (inglês)."""
    out = {}
    for qual, tr in site['trailers'].items():
        tr = dict(tr)
        tr['lang'] = codigo if tr.get('id_' + codigo) else 'en'
        tr['id'] = tr.get('id_' + codigo, tr['id'])
        out[qual] = tr
    return out


def json_ld(site, t, lingua, url, og):
    base = site['base_url']
    def video(qual):
        tr = trailers_da_lingua(site, lingua['code'])[qual]
        v = {'@type': 'VideoObject', 'name': t['trailers'][f'ld_{qual}_name'], 'description': t['trailers'][f'ld_{qual}_description'],
             'thumbnailUrl': f'https://i.ytimg.com/vi/{tr["id"]}/maxresdefault.jpg', 'embedUrl': f'https://www.youtube-nocookie.com/embed/{tr["id"]}',
             'contentUrl': f'https://www.youtube.com/watch?v={tr["id"]}', 'duration': tr['iso'], 'inLanguage': 'pt-BR' if tr['lang'] == 'pt-br' else 'en'}
        if tr.get('upload_date'):
            v['uploadDate'] = tr['upload_date']
        return v
    L = site['links']
    estudio = {'@type': 'Organization', 'name': 'Causo Studio', 'url': L['studio'], 'email': L['email'],
               'sameAs': [L[k] for k in ('tiktok', 'youtube_channel', 'discord') if L.get(k)]}
    jogo = {'@context': 'https://schema.org', '@type': 'VideoGame', 'name': 'QUEBRANTO', 'url': url, 'image': og,
            'description': t['meta']['ld_description'], 'genre': t['meta']['genre'], 'gamePlatform': ['Windows', 'macOS'],
            'operatingSystem': 'Windows, macOS', 'applicationCategory': 'Game', 'playMode': 'SinglePlayer',
            'inLanguage': ['en', 'pt-BR', 'es', 'ja'], 'author': estudio, 'publisher': estudio,
            'trailer': [video('gameplay'), video('story')]}
    lojas = [L[k] for k in ('steam', 'itch') if L.get(k)]      # a página de loja, quando existir, entra nos dados estruturados
    if lojas:
        jogo['sameAs'] = lojas
    if L.get('demo'):
        jogo['installUrl'] = L['demo']
    return json.dumps(jogo, ensure_ascii=False, indent=1).replace('</', '<\\/')


def contexto(site, textos, lingua, imagens, versao):
    t = textos[lingua['code']]; base = site['base_url'].rstrip('/')
    raiz_rel = '../' if lingua['dir'] else ''
    url = f'{base}/{lingua["dir"]}'
    og = f'{base}/assets/img/og-{lingua["code"]}.jpg'
    langs = [{'code': l['code'], 'html_lang': l['html_lang'], 'label': l['label'], 'current': l['code'] == lingua['code'],
              'href': (raiz_rel + l['dir']) or './'} for l in site['languages']]
    alternates = [{'hreflang': l['html_lang'], 'url': f'{base}/{l["dir"]}'} for l in site['languages']]
    alternates.append({'hreflang': 'x-default', 'url': f'{base}/'})
    e = textos_do_estado(t, estado(site))
    c = cta(site, t, raiz_rel)
    # para a sugestão de língua: cada língua leva o seu próprio convite, escrito nela mesma
    lang_json = {'current': lingua['code'], 'langs': [
        {'code': l['code'], 'match': l['html_lang'].split('-')[0].lower(), 'href': (raiz_rel + l['dir']) or './',
         'text': textos[l['code']]['suggest']['text'], 'go': textos[l['code']]['suggest']['go'],
         'dismiss': textos[l['code']]['suggest']['dismiss'], 'html_lang': l['html_lang']} for l in site['languages']]}
    prova = [{'text': p['text'].get(lingua['code'], p['text'].get('en', '')), 'source': p.get('source', '')}
             for p in site.get('proof', []) if p.get('text')]
    extra = {
        'lang': lingua['code'], 'html_lang': lingua['html_lang'], 'og_locale': lingua['og_locale'], 'lang_label': lingua['label'],
        'lang_short': lingua['short'], 'root': raiz_rel, 'url': url, 'og_image': og, 'langs': langs, 'alternates': alternates,
        'og_alternates': [l['og_locale'] for l in site['languages'] if l['code'] != lingua['code']],
        'links': site['links'], 'flags': site.get('flags', {}), 'trailer': trailers_da_lingua(site, lingua['code']), 'cta': dict(t['cta'], **c),
        'meta': dict(t['meta'], description_now=e['description'], og_description_now=e['og_description']),
        'hero': dict(t['hero'], status_now=e['status']),
        'gate': dict(t['gate'], title_now=e['gate_title'], text_now=e['gate_text']),
        'act4': dict(t['act4'], release_now=e['release']),
        'proof': prova, 'version': versao, 'json_ld': json_ld(site, t, lingua, url, og),
        'lang_json': json.dumps(lang_json, ensure_ascii=False).replace('</', '<\\/'),
    }
    return [t, extra], raiz_rel


# ---------------------------------------------------------------- conferências
def confere_chaves(textos):
    ref = set(chaves(textos['en']))
    for cod, t in textos.items():
        ks = set(chaves(t))
        for k in sorted(ref - ks):
            avisos.append(f'{cod}: falta a chave {k}')
        for k in sorted(ks - ref):
            avisos.append(f'{cod}: chave a mais (não existe em en): {k}')
        if len(t.get('act4', {}).get('route', [])) != len(textos['en']['act4']['route']):
            avisos.append(f'{cod}: act4.route tem número diferente de paradas')


def confere_japones(pagina):
    """As fontes japonesas do site são um recorte: toda letra da página ja precisa estar no recorte."""
    lista = os.path.join(RAIZ, 'assets', 'fonts', 'ja-chars.txt')
    if not os.path.exists(lista):
        avisos.append('ja: assets/fonts/ja-chars.txt não existe (rode zsh tools/build_fonts.sh)'); return
    tem = set(open(lista, encoding='utf-8').read())
    texto = re.sub(r'<script.*?</script>', '', pagina, flags=re.S)
    falta = sorted({ch for ch in re.sub(r'<[^>]+>', '', texto) if ord(ch) > 0x2E7F and ch not in tem})
    if falta:
        avisos.append(f'ja: {len(falta)} letra(s) fora do recorte da fonte japonesa: {"".join(falta)}  -> rode zsh tools/build_fonts.sh')


def confere_arquivos(pagina, pasta, nome, gerados):
    """Todo src/href/srcset/poster local tem de existir no disco."""
    refs = set()
    for m in re.finditer(r'(?:src|href|poster|data-src|data-src-m)="([^"#?]+)(?:\?[^"]*)?"', pagina):
        refs.add(m.group(1))
    for m in re.finditer(r'(?:srcset|imagesrcset)="([^"]+)"', pagina):
        refs.update(p.strip().split(' ')[0] for p in m.group(1).split(','))
    for r in sorted(refs):
        if re.match(r'^(https?:|mailto:|data:)', r) or not r:
            continue
        alvo = os.path.normpath(os.path.join(RAIZ, pasta, r))
        if r.endswith('/') or os.path.isdir(alvo):
            alvo = os.path.join(alvo, 'index.html')
        if os.path.relpath(alvo, RAIZ) in gerados:      # página ou arquivo que este mesmo build escreve
            continue
        if 'data-src' in pagina and not os.path.splitext(alvo)[1]:    # base de vídeo: confere .webm e .mp4
            for ext in ('.webm', '.mp4'):
                if not os.path.exists(alvo + ext):
                    avisos.append(f'{nome}: arquivo que falta: {r}{ext}')
            continue
        if not os.path.exists(alvo):
            avisos.append(f'{nome}: arquivo que falta: {r}')


# ---------------------------------------------------------------- saída
def escreve(rel, conteudo):
    alvo = os.path.join(RAIZ, rel)
    os.makedirs(os.path.dirname(alvo), exist_ok=True)
    open(alvo, 'w', encoding='utf-8').write(conteudo)


def pagina_404(site, textos):
    blocos = ''.join(
        f'<p lang="{l["html_lang"]}"><b>{html.escape(textos[l["code"]]["notfound"]["title"])}{"。" if l["code"] == "ja" else "."}</b> '
        f'{html.escape(textos[l["code"]]["notfound"]["text"])} '
        f'<a href="/{l["dir"]}">{html.escape(textos[l["code"]]["notfound"]["back"])}</a></p>' for l in site['languages'])
    return ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<title>QUEBRANTO · 404</title>\n<meta name="robots" content="noindex">\n<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">\n'
            '<style>body{margin:0;min-height:100vh;display:grid;place-content:center;gap:1.2rem;padding:2rem;background:#0b0e0c;color:#f2e5cc;'
            'font:1.1rem/1.6 Georgia,"Noto Serif JP",serif;max-width:40rem;margin-inline:auto}h1{font-size:2.4rem;margin:0;letter-spacing:.04em}'
            'p{margin:0}a{color:#e9a23b}</style>\n</head>\n<body>\n<h1>QUEBRANTO</h1>\n' + blocos + '\n</body>\n</html>\n')


def main():
    so_confere = '--check' in sys.argv
    site = carrega('data', 'site.json'); imagens = carrega('data', 'images.json')
    textos = {l['code']: carrega('data', 'i18n', l['code'] + '.json') for l in site['languages']}
    confere_chaves(textos)
    molde = analisa(ler('src', 'template.html'))
    versao = hashlib.sha1((ler('assets', 'css', 'site.css') + ler('assets', 'js', 'site.js')).encode()).hexdigest()[:8]
    paginas = {}
    gerados = {l['dir'] + 'index.html' for l in site['languages']} | {'site.webmanifest', 'sitemap.xml', 'robots.txt', '404.html'}
    for lingua in site['languages']:
        ctx, raiz_rel = contexto(site, textos, lingua, imagens, versao)
        try:
            pagina = monta(molde, ctx)
            pagina = re.sub(r'<x-pic\s+([^>]*?)\s*/?>', lambda m: picture(m.group(1), imagens, raiz_rel), pagina)
            pagina = re.sub(r'@big:([\w\-]+)', lambda m: maior(m.group(1), imagens, raiz_rel), pagina)
        except Faltou as e:
            sys.exit(f'ERRO em {lingua["code"]}: falta {e}')
        resto = re.search(r'\{\{[^}]*\}\}|<x-pic|@big:', pagina)
        if resto:
            sys.exit(f'ERRO em {lingua["code"]}: sobrou no HTML: {resto.group(0)}')
        rel = lingua['dir'] + 'index.html'
        confere_arquivos(pagina, lingua['dir'], rel, gerados)
        if lingua['code'] == 'ja':
            confere_japones(pagina)
        paginas[rel] = pagina
    base = site['base_url'].rstrip('/')
    links = ''.join(f'    <xhtml:link rel="alternate" hreflang="{l["html_lang"]}" href="{base}/{l["dir"]}"/>\n' for l in site['languages'])
    links += f'    <xhtml:link rel="alternate" hreflang="x-default" href="{base}/"/>\n'
    mapa = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' +
            ''.join(f'  <url>\n    <loc>{base}/{l["dir"]}</loc>\n{links}  </url>\n' for l in site['languages']) + '</urlset>\n')
    paginas['sitemap.xml'] = mapa
    paginas['robots.txt'] = f'User-agent: *\nAllow: /\n\nSitemap: {base}/sitemap.xml\n'
    paginas['404.html'] = pagina_404(site, textos)
    paginas['site.webmanifest'] = json.dumps({
        'name': 'QUEBRANTO', 'short_name': 'QUEBRANTO', 'start_url': '/', 'display': 'browser',
        'background_color': '#0b0e0c', 'theme_color': '#0b0e0c',
        'icons': [{'src': '/assets/img/icon-512.png', 'sizes': '512x512', 'type': 'image/png'},
                  {'src': '/assets/img/apple-touch-icon.png', 'sizes': '180x180', 'type': 'image/png'}]}, indent=1) + '\n'
    for a in avisos:
        print('AVISO:', a)
    if so_confere:
        sys.exit(1 if avisos else 0)
    for rel, conteudo in paginas.items():
        escreve(rel, conteudo)
        print(f'{rel:22s} {len(conteudo.encode()) / 1024:6.1f} KB')
    print(f'pronto ({len(avisos)} aviso(s)); versão dos estáticos: {versao}')


if __name__ == '__main__':
    main()
