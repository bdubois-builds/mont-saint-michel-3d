#!/usr/bin/env bash
# Lecture web et téléphone, sans piste sonore ni recadrage.
set -eu
ffmpeg -hide_banner -loglevel error -xerror -n -i "$1" -map 0:v:0 -an -vf 'scale=1920:804:flags=lanczos+accurate_rnd,setsar=1,format=yuv420p' -c:v libx264 -preset fast -crf 16 -profile:v high -level:v 4.1 -g 48 -threads 4 -colorspace bt709 -color_trc bt709 -color_primaries bt709 -movflags +faststart "$2"
