#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 Z=1
premier=$1
fin=$2
nb=$3
pids=()
for j in $(seq 0 $((nb-1))); do
  (CUDA_VISIBLE_DEVICES=$j python -u tourner.py parcours v "$((premier+j)):$fin:$nb" 2560 1072 "${ECH:-40}" 0 2>&1 | grep --line-buffered -av '^Fra:' >"vol$j.log"
  echo FIN >>"vol$j.log" ) &
  pids+=($!)
done
for pid in "${pids[@]}";do wait "$pid";done
