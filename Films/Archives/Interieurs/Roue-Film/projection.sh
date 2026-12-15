#!/bin/bash
# Lecture courante en H.264, mêmes limites de plans, sans son.
set -euo pipefail
ffmpeg -nostdin -n -v error -xerror -threads 3 -i Roue-Master-10bits.mp4 -an \
    -vf "scale=1920:804:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709:out_color_matrix=bt709,format=yuv420p" \
    -c:v libx264 -crf 15 -threads 4 -maxrate 12M -bufsize 14M -preset slow \
    -force_key_frames "6,10" -x264-params "keyint=48:open-gop=0:aq-mode=3:aq-strength=0.8:deblock=-1,-1" \
    -color_range tv -colorspace bt709 -color_trc bt709 -color_primaries bt709 -movflags +faststart \
    -metadata title="Mont-Saint-Michel | La salle de la Roue" Roue-15s.mp4
