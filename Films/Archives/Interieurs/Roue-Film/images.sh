#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
nb=${1:-1}
pids=()
for ((j=0;j<nb;j++)); do
  (CUDA_VISIBLE_DEVICES=$j python -u rendre.py "$((1+j))" "$nb" 360 2>&1 | grep --line-buffered -av '^Fra:' > "prise$j.log") &
  pids+=($!)
done
for pid in "${pids[@]}"; do wait "$pid"; done
echo TERMINE
