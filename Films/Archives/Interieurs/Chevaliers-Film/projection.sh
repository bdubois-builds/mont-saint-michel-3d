#!/bin/bash
set -euo pipefail
ffmpeg -v error -threads 3 -i Chevaliers-Master-10bits.mp4 -an -vf "scale=1920:804:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709:out_color_matrix=bt709,format=yuv420p" -c:v libx264 -crf 16 -threads 4 -maxrate 11M -bufsize 12M -preset slow -force_key_frames "6,11" -x264-params "keyint=48:open-gop=0:aq-mode=3:aq-strength=0.8" -color_range tv -colorspace bt709 -color_trc bt709 -color_primaries bt709 -movflags +faststart Chevaliers-15s.mp4
