#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
test "$(find vol -maxdepth 1 -name '????.jpg'|wc -l)" -eq 144
ffmpeg -nostdin -hide_banner -loglevel error -n -framerate 24 -start_number 0 -i vol/%04d.jpg \
  -frames:v 144 -an -vf 'zscale=matrixin=470bg:rangein=full:range=limited:matrix=709:dither=ordered,format=yuv420p,setsar=1' \
  -c:v libx264 -preset slow -threads 4 -crf 15 -profile:v high -g 48 -keyint_min 12 -force_key_frames 3 \
  -color_range tv -colorspace bt709 -color_trc bt709 -color_primaries bt709 -movflags +faststart \
  -metadata title='Mont-Saint-Michel · Les éperons de la terrasse ouest' -metadata comment='V54 · Aperçu de contrôle Blender Cycles, 24 images par seconde' \
  Drone-V54.mp4
ffprobe -v error -show_streams -show_format -of json Drone-V54.mp4 >Mesures/Film.json
