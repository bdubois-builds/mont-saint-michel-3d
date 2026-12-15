#!/usr/bin/env bash
# Calcul reproductible sur un seul GPU OptiX. Aucun démarrage de service en ligne.
set -eu
export CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0}
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export BLEND=${BLEND:-../Tournage/Traverse-Tournage.blend}
echo "56f5fe6c65264c4000b9693725eda16e9725f662e18ddef27b4bb1b3d4112bf5  $BLEND" | sha256sum --check
MIROIR=1 Z=0 PORTES=0 python tourner.py vol m 0:352 2560 1072 36 0
export MIROIR=0 Z=1
PORTES=0 python tourner.py vol v 324:816 2560 1072 36 0
export PORTES=1
python tourner.py vol v 816:1656 2560 1072 36 0
python tourner.py vol v 1656:1944 2560 1072 42 0
python tourner.py vol v 1944:2088 2560 1072 42 0
python monter.py 0:324 324:576 576:816 816:1152 1152:1440 1440:1656 1656:1800 1800:1944 1944:2016 2016:2160
python jonction.py . Vol-V19.mp4
python verifier.py Vol-V19.mp4 bilan
