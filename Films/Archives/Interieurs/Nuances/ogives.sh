#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 Z=1
for j in 0 1 2 3;do
  (CUDA_VISIBLE_DEVICES=$j python -u tourner.py salle h "$j:360:4" 2560 1072 36 0 2>&1 | grep --line-buffered -av '^Fra:' >"hotes$j.log"
    echo FIN >>"hotes$j.log" ) &
done
wait
