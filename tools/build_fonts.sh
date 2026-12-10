#!/bin/zsh
# Recorta as fontes do jogo (OFL) para o site: woff2 só com as letras que as páginas usam.
#   - latinas (Alegreya, Alegreya Sans, Atkinson Hyperlegible Next, Bahianita): latim básico + acentos de pt/es + pontuação
#   - japonesas (Noto Serif JP): só os caracteres que aparecem na página ja (data/i18n/ja.json, data/site.json e o molde)
# Rode de novo sempre que mudar um texto em japonês: o tools/build.py avisa quando uma letra ficou fora do recorte.
#
# uso:  zsh tools/build_fonts.sh        (usa uv para baixar o fonttools; o repositório do jogo é só lido)
set -e
SITE=${0:A:h:h}
JOGO=${QUEBRANTO_JOGO:-/Users/vitormartins/projects/unity-host-world-dropin-data-plane}
B=$JOGO/Assets/_Project/Art/Fonts/Benzedura; J=$JOGO/Assets/_Project/Art/Fonts/Japones; F=$SITE/assets/fonts
mkdir -p $F
sub(){ uv run -q --with fonttools --with brotli pyftsubset "$@" --flavor=woff2 --layout-features='*' --no-hinting --desubroutinize; }

LATIM="U+0020-007E,U+00A0-00FF,U+0131,U+0152-0153,U+2013-2014,U+2018-201A,U+201C-201E,U+2022,U+2026,U+2190-2193"
for f in Alegreya-Regular Alegreya-Italic Alegreya-Bold Alegreya-Black AlegreyaSans-Medium AtkinsonHyperlegibleNext-Regular Bahianita-Regular; do
  sub $B/$f.ttf --unicodes="$LATIM" --output-file=$F/$f.woff2
  echo "$f.woff2 $(( $(stat -f%z $F/$f.woff2) / 1024 )) KB"
done

# as letras japonesas da página
python3 - "$SITE" <<'PY'
import sys, json, re
site = sys.argv[1]
texto = open(f'{site}/data/i18n/ja.json', encoding='utf-8').read() + open(f'{site}/data/site.json', encoding='utf-8').read() \
      + open(f'{site}/src/template.html', encoding='utf-8').read()
letras = sorted({ch for ch in texto if ord(ch) > 0x2E7F})
open(f'{site}/assets/fonts/ja-chars.txt', 'w', encoding='utf-8').write(''.join(letras))
print(len(letras), 'caracteres japoneses')
PY
for f in NotoSerifJP-Regular NotoSerifJP-Bold; do
  # sem as tabelas de variantes (vertical, largura...): elas puxam centenas de desenhos que a página não usa
  uv run -q --with fonttools --with brotli pyftsubset $J/$f.otf --text-file=$F/ja-chars.txt --flavor=woff2 --no-hinting --desubroutinize --layout-features= --output-file=$F/$f.ja.woff2
  echo "$f.ja.woff2 $(( $(stat -f%z $F/$f.ja.woff2) / 1024 )) KB"
done

cat > $F/LICENSES.txt <<'TXT'
Fonts of the QUEBRANTO landing page: subsets (woff2) of the typefaces used by the game's interface.
All of them are licensed under the SIL Open Font License, Version 1.1 (https://openfontlicense.org).

Alegreya            Copyright 2011 The Alegreya Project Authors (https://github.com/huertatipografica/Alegreya)
Alegreya Sans       Copyright 2013 The Alegreya Sans Project Authors (https://github.com/huertatipografica/Alegreya-Sans)
Atkinson Hyperlegible Next   Copyright 2020-2024 The Atkinson Hyperlegible Next Project Authors (https://github.com/googlefonts/atkinson-hyperlegible-next)
Bahianita           Copyright 2019 The Bahianita Project Authors (https://github.com/Omnibus-Type/Bahianita)
Noto Serif JP       Copyright 2014-2021 Adobe (http://www.adobe.com/), with Reserved Font Name 'Source'
TXT
echo "pronto: $F"
