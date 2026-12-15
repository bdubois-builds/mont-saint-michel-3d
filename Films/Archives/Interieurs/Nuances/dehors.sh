#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 Z=1 VERSANT=1 PORTES=1
for j in 0 1 2;do
  ( CUDA_VISIBLE_DEVICES=$j python -u tourner.py vol v "$((372+j)):624:3" 2560 1072 40 0 2>&1 | grep --line-buffered -av '^Fra:' >"mont$j.log"
    echo FIN >>"mont$j.log" ) &
done
wait
