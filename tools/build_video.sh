#!/bin/zsh
# Corta os laços mudos do site a partir dos vídeos do press kit do jogo (o repositório do jogo é só LIDO).
# Saída: assets/video/*.webm + *.mp4 e os quadros parados em tools/_quadros/ (usados por tools/build_images.py).
#
# uso:  zsh tools/build_video.sh            (pede ffmpeg com libvpx-vp9 e libx264)
# O peso de cada laço é o alvo em kbps passado a "codifica" (mp4, webm): a dobra fica perto de 1,1 MB no desktop e 0,45 MB no celular.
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

# A linha de depuração ("E2E · câmera: jogador ...") aparece no topo das tomadas do Lobisomem: o delogo a apaga.
SEM_DEBUG="delogo=x=770:y=4:w=380:h=32"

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
# desktop 16:9, 1280x720
corta $HIST 62.6 3.6 "$SEM_DEBUG,scale=1280:-2:flags=lanczos" $TMP/h1.mp4
corta $BOI   3.6 3.8 "scale=1280:-2:flags=lanczos"            $TMP/h2.mp4
corta $MAPI 15.2 3.4 "scale=1280:-2:flags=lanczos"            $TMP/h3.mp4
junta $TMP/hero.mp4 $TMP/h1.mp4 $TMP/h2.mp4 $TMP/h3.mp4
codifica $TMP/hero.mp4 $V/hero 880 780
# celular 4:5, 480x600: recorte de 864x1080 em volta da luta (o x de cada tomada foi escolhido olhando o quadro)
corta $HIST 62.6 3.6 "$SEM_DEBUG,crop=864:1080:538:0,scale=480:600:flags=lanczos" $TMP/m1.mp4
corta $BOI   3.6 3.8 "crop=864:1080:620:0,scale=480:600:flags=lanczos"            $TMP/m2.mp4
corta $MAPI 15.2 3.4 "crop=864:1080:498:0,scale=480:600:flags=lanczos"            $TMP/m3.mp4
junta $TMP/hero-m.mp4 $TMP/m1.mp4 $TMP/m2.mp4 $TMP/m3.mp4
codifica $TMP/hero-m.mp4 $V/hero-m 360 320

# ---------- um laço por lenda (800x450) ----------
corta $GAME 34.0 5.5 "$SEM_DEBUG,scale=800:-2:flags=lanczos" $TMP/lobisomem.mp4;  codifica $TMP/lobisomem.mp4 $V/lobisomem 520 440
corta $BOI   3.8 6.4 "scale=800:-2:flags=lanczos"            $TMP/boitata.mp4;    codifica $TMP/boitata.mp4 $V/boitata 460 400
corta $MAPI 13.0 6.0 "scale=800:-2:flags=lanczos"            $TMP/mapinguari.mp4; codifica $TMP/mapinguari.mp4 $V/mapinguari 420 330
# a Cuca: o trailer de história tem a frase queimada em cima do rosto dela; o vertical 1 do TikTok tem a mesma cena limpa numa faixa
CUCA=$T/TIKTOK_1_cuca.mp4
corta $CUCA 0.3 5.2 "crop=1080:440:0:733,scale=800:-2:flags=lanczos" $TMP/cuca.mp4;  codifica $TMP/cuca.mp4 $V/cuca 440 380
# o combate: o aparo, a marca vermelha do crítico, o golpe (Mapinguari, fase 2)
corta $MAPI2 33.6 6.2 "scale=800:-2:flags=lanczos" $TMP/combat.mp4; codifica $TMP/combat.mp4 $V/combat 300 230

# ---------- quadros parados (PNG) para o build_images.py ----------
quadro(){ ffmpeg -v error -y -ss $2 -i "$1" -frames:v 1 ${3:+-vf} ${3:+"$3"} "$Q/$4.png"; }
quadro $TMP/hero.mp4   0.5 "" hero-still
quadro $TMP/hero-m.mp4 0.5 "" hero-still-m
# o quadro de espera de cada laço (o tempo foi escolhido olhando: a lenda inteira no quadro)
quadro $TMP/lobisomem.mp4  1.2 "" poster-lobisomem
quadro $TMP/boitata.mp4    1.2 "" poster-boitata
quadro $TMP/mapinguari.mp4 3.2 "" poster-mapinguari
quadro $TMP/cuca.mp4       2.6 "" poster-cuca
quadro $TMP/combat.mp4     2.7 "" poster-combat
quadro $HIST 65.0 "$SEM_DEBUG" shot-lobisomem
quadro $BOI  22.4 ""           shot-boitata
quadro $BOI   4.6 ""           card-fight
quadro $MAPI 16.2 ""           shot-mapinguari
quadro $HIST 38.6 ""           nastacia
rm -rf $TMP
echo "pronto: $V e $Q"
