#!/bin/zsh
# Corta os laços mudos do site a partir dos vídeos do press kit do jogo (o repositório do jogo é só LIDO).
# Saída: assets/video/*.webm + *.mp4 e os quadros parados em tools/_quadros/ (usados por tools/build_images.py).
#
# uso:  zsh tools/build_video.sh            (pede ffmpeg com libvpx-vp9 e libx264)
# O peso de cada laço é o alvo em kbps passado a "codifica" (mp4, webm): a dobra fica perto de 1,8 MB no desktop (1280x800) e 0,9 MB no celular (720x900).
#       QUEBRANTO_JOGO=/caminho/do/repo zsh tools/build_video.sh
# Para trocar um corte: mude o tempo (-ss, duração) na linha do laço, rode de novo e depois rode build_images.py.
set -e
SITE=${0:A:h:h}
JOGO=${QUEBRANTO_JOGO:-/Users/vitormartins/projects/unity-host-world-dropin-data-plane}
T=$JOGO/docs/presskit/trailers
V=$SITE/assets/video; Q=$SITE/tools/_quadros; TMP=$(mktemp -d)
mkdir -p $V $Q

HIST=$T/QUEBRANTO_trailer_1_story_EN.mp4
GAME=$T/QUEBRANTO_trailer_2_gameplay_EN.mp4
BOI=$T/BOITATA_luta1_1080p_HUD_EN.mp4
MAPI=$T/MAPINGUARI_luta1_1080p_HUD_EN.mp4
MAPI2=$T/MAPINGUARI_luta2_fase2_1080p_HUD_EN.mp4

# A linha de depuração ("E2E · câmera: jogador ...") aparece no topo das tomadas do Lobisomem: o delogo a apaga nas capturas inteiras.
SEM_DEBUG="delogo=x=770:y=4:w=380:h=32"

# A HUD do jogo vem queimada nas tomadas (vida em cima à esquerda, itens e barra do chefe embaixo, com o nome do chefe em inglês).
# No site ela batia nos botões e nas legendas, então todo corte sai da FAIXA LIMPA do quadro de 1080 linhas:
#   y de 130 a 900 (770 linhas): acima fica a barra de vida (y 40 a 125) e a linha de depuração do E2E (y 8 a 30);
#   abaixo ficam os itens (y 905 a 1035) e o nome e a barra do chefe (y 925 a 985).
# Material sem HUD (gravado com a HUD desligada) dispensa este recorte: troque a fonte e ponha Y0=0 e ALT=1080.
Y0=130; ALT=770
# recorte da faixa limpa: largura, x inicial
faixa(){ echo "crop=$1:$ALT:$2:$Y0"; }

# corte sem perdas visíveis (intermediário): fonte, início, duração, filtro, saída
corta(){ ffmpeg -v error -y -ss $2 -t $3 -i "$1" -an -vf "$4,fps=30,format=yuv420p" -c:v libx264 -crf 14 -preset fast "$5"; }
# codifica webm (VP9) + mp4 (H.264) em duas passadas, com o peso mandando: entrada, base de saída, kbps do mp4, kbps do webm
codifica(){
  ffmpeg -v error -y -i "$1" -an -c:v libx264 -b:v ${3}k -preset slow -profile:v high -pix_fmt yuv420p -pass 1 -passlogfile $TMP/x264 -f null /dev/null
  ffmpeg -v error -y -i "$1" -an -c:v libx264 -b:v ${3}k -preset slow -profile:v high -pix_fmt yuv420p -pass 2 -passlogfile $TMP/x264 -movflags +faststart "$2.mp4"
  ffmpeg -v error -y -i "$1" -an -c:v libvpx-vp9 -b:v ${4}k -row-mt 1 -cpu-used 1 -pass 1 -passlogfile $TMP/vp9 -f null /dev/null
  ffmpeg -v error -y -i "$1" -an -c:v libvpx-vp9 -b:v ${4}k -row-mt 1 -cpu-used 1 -pass 2 -passlogfile $TMP/vp9 "$2.webm"
  echo "$(basename $2): mp4 $(( $(stat -f%z $2.mp4) / 1024 )) KB, webm $(( $(stat -f%z $2.webm) / 1024 )) KB"
}
junta(){ local lista=$TMP/lista.txt; : > $lista; for f in "${@:2}"; do echo "file '$f'" >> $lista; done
         ffmpeg -v error -y -f concat -safe 0 -i $lista -c copy "$1"; }

# ---------- a dobra: o modo de atração (Lobisomem, Boitatá, Mapinguari) ----------
# Os tempos de troca (3.6 e 7.4 s) estão também em src/template.html (data-from / data-to das legendas do laço).
# desktop 16:10, 1280x800: recorte de 1232x770 da faixa limpa (quase 1:1 com a fonte, por isso não há variante maior:
# acima disso seria só ampliar). O x de cada tomada põe a luta à DIREITA do logo (a 61% da largura), olhando o quadro.
corta $HIST 62.6 3.6 "$(faixa 1232 210),scale=1280:800:flags=lanczos" $TMP/h1.mp4
corta $BOI   3.6 3.8 "$(faixa 1232 200),scale=1280:800:flags=lanczos" $TMP/h2.mp4
corta $MAPI 15.2 3.4 "$(faixa 1232 250),scale=1280:800:flags=lanczos" $TMP/h3.mp4
junta $TMP/hero.mp4 $TMP/h1.mp4 $TMP/h2.mp4 $TMP/h3.mp4
codifica $TMP/hero.mp4 $V/hero 1500 1300
# celular 4:5, 720x900: recorte de 616x770 em volta da luta
corta $HIST 62.6 3.6 "$(faixa 616 660),scale=720:900:flags=lanczos" $TMP/m1.mp4
corta $BOI   3.6 3.8 "$(faixa 616 640),scale=720:900:flags=lanczos" $TMP/m2.mp4
corta $MAPI 15.2 3.4 "$(faixa 616 640),scale=720:900:flags=lanczos" $TMP/m3.mp4
junta $TMP/hero-m.mp4 $TMP/m1.mp4 $TMP/m2.mp4 $TMP/m3.mp4
codifica $TMP/hero-m.mp4 $V/hero-m 760 660

# ---------- um laço por lenda (800x450, recorte 16:9 de 1368x770 da faixa limpa) ----------
corta $GAME 34.0 5.5 "$(faixa 1368 276),scale=800:450:flags=lanczos" $TMP/lobisomem.mp4;  codifica $TMP/lobisomem.mp4 $V/lobisomem 520 440
corta $BOI   3.8 6.4 "$(faixa 1368 276),scale=800:450:flags=lanczos" $TMP/boitata.mp4;    codifica $TMP/boitata.mp4 $V/boitata 460 400
corta $MAPI 13.0 6.0 "$(faixa 1368 276),scale=800:450:flags=lanczos" $TMP/mapinguari.mp4; codifica $TMP/mapinguari.mp4 $V/mapinguari 420 330
# a Cuca: o trailer de história tem a frase queimada em cima do rosto dela; o vertical 1 do TikTok tem a mesma cena limpa numa faixa
CUCA=$T/TIKTOK_1_cuca.mp4
corta $CUCA 0.3 5.2 "crop=1080:440:0:733,scale=800:-2:flags=lanczos" $TMP/cuca.mp4;  codifica $TMP/cuca.mp4 $V/cuca 440 380
# o combate: o aparo, a marca vermelha do crítico, o golpe (Mapinguari, fase 2)
corta $MAPI2 33.6 6.2 "$(faixa 1368 276),scale=800:450:flags=lanczos" $TMP/combat.mp4; codifica $TMP/combat.mp4 $V/combat 300 230

# ---------- quadros parados (PNG) para o build_images.py ----------
quadro(){ ffmpeg -v error -y -ss $2 -i "$1" -frames:v 1 ${3:+-vf} ${3:+"$3"} "$Q/$4.png"; }
quadro $TMP/hero.mp4   0.5 "" hero-still
quadro $TMP/hero-m.mp4 0.5 "" hero-still-m
# o quadro de espera de cada laço (o tempo foi escolhido olhando: a lenda inteira no quadro)
quadro $TMP/lobisomem.mp4  1.2 "" poster-lobisomem
quadro $TMP/boitata.mp4    3.4 "" poster-boitata
quadro $TMP/mapinguari.mp4 3.2 "" poster-mapinguari
quadro $TMP/cuca.mp4       2.6 "" poster-cuca
quadro $TMP/combat.mp4     2.7 "" poster-combat
# capturas inteiras (1920x1080): o build_images.py recorta a faixa limpa onde há texto em inglês queimado
quadro $HIST 65.0  "$SEM_DEBUG" shot-lobisomem
quadro $GAME 41.0  ""           shot-boitata
quadro $GAME 45.83 ""           card-fight
quadro $MAPI 16.2  ""           shot-mapinguari
quadro $HIST 57.5  ""           shot-gate
quadro $HIST 68.2  ""           shot-path
quadro $HIST 62.8  ""           og-lobisomem
# quem ficou no Sítio: cada um no seu canto, na conversa com o andarilho (o build_images.py recorta o medalhão)
quadro $HIST 44.5  ""           benta
quadro $HIST 31.5  ""           barnabe
quadro $HIST 37.5  ""           nastacia
rm -rf $TMP
echo "pronto: $V e $Q"
