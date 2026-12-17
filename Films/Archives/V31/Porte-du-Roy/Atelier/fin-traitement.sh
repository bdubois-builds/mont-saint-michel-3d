#!/usr/bin/env bash
set -eu
b="${BLENDER_PYTHON:-python3}"
# Recalcul des deux écus circulaires et des vues où ils peuvent apparaître
"$b" -u Atelier/vues.py apres 2 6 8 5 7 4 1 10 11 12 13 15 >Calcul/reprise.log 2>&1
bash Atelier/finaliser.sh
