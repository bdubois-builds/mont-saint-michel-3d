#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
test "$(find vues -maxdepth 1 -name '????.jpg'|wc -l)" -eq 288
ffmpeg -nostdin -hide_banner -loglevel error -n -framerate 24 -start_number 0 -i vues/%04d.jpg \
  -frames:v 288 -an -vf 'scale=iw:ih:in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p,setsar=1' \
  -c:v libx264 -preset slow -threads 4 -crf 15 -profile:v high -g 48 -keyint_min 12 -force_key_frames 7 \
  -color_range tv -colorspace bt709 -color_trc bt709 -color_primaries bt709 -movflags +faststart \
  -metadata title='Mont-Saint-Michel · Survol du versant sud' -metadata comment='V51 · Aperçu de contrôle Blender Cycles, 24 images par seconde' \
  Drone-V51.mp4
ffprobe -v error -show_streams -show_format -of json Drone-V51.mp4 >Film.json
