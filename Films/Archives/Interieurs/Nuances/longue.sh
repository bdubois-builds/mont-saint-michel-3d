#!/bin/bash
# Créer le master 105 s en copie directe depuis les deux masters V20. FFmpeg 5+.
set -euo pipefail
vol="$(realpath "${1:-Mont-Saint-Michel-V20-Master.mp4}")"
salle="$(realpath "${2:-Mont-Saint-Michel-V20-Salle-des-Hotes.mp4}")"
sortie="${3:-Mont-Saint-Michel-V20-Contemplation-Master.mp4}"
rep=$(mktemp -d)
ffmpeg -v error -xerror -i "$vol" -frames:v 2016 -c:v copy -an -tag:v hvc1 "$rep/debut.mp4"
ffmpeg -v error -xerror -ss 84 -i "$vol" -frames:v 144 -c:v copy -an -tag:v hvc1 "$rep/fin.mp4"
ln -s "$salle" "$rep/salle.mp4"
printf '%s\n' 'file debut.mp4' 'file salle.mp4' 'file fin.mp4' >"$rep/ordre.txt"
ffmpeg -n -v error -xerror -f concat -i "$rep/ordre.txt" -an -c:v copy -tag:v hvc1 -movflags +faststart \
 -metadata 'title=Mont-Saint-Michel | Entre la pierre et la lumière | V20 · Contemplation' \
 -metadata 'comment=Maquette remaniée. Drones-Center / CMN, CC BY 4.0. IGN, Licence Ouverte. © contributeurs OpenStreetMap, ODbL. Poly Haven. Crédits dans le dossier de montage.' "$sortie"
test "$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 "$sortie")" = 2520
printf 'Master de 105 secondes prêt dans %s. Segments temporaires dans %s.\n' "$sortie" "$rep"
