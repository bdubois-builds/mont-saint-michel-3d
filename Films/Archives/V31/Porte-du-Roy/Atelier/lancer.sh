#!/usr/bin/env bash
set -eu
: "${TRAVAIL:=$PWD/Calcul}"
export TRAVAIL
mkdir -p "$TRAVAIL" Calcul Rendus
b="${BLENDER_PYTHON:-python3}"
"$b" -u Atelier/production.py > Calcul/modele.log 2>&1
"$b" -u Atelier/vues.py apres 6 7 8 4 5 2 10 12 11 1 13 15 > Calcul/apres.log 2>&1
"$b" -u Atelier/extrait.py > Calcul/extrait.log 2>&1
ffmpeg -hide_banner -v error -framerate 24 -start_number 1 -i "$TRAVAIL/Mouvement/Vue-%03d.jpg" -frames:v 108 -vf 'hqdn3d=1:1:2:2,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p' -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf 15 -preset slow -movflags faststart -an -y Descente.mp4
