#!/usr/bin/env bash
set -eu
: "${TRAVAIL:=$PWD/Calcul}"
export TRAVAIL
mkdir -p Calcul Scenes
b="${BLENDER_PYTHON:-python3}"
for f in rue mont;do
    "$b" -u Atelier/assembler.py "$f" > "Calcul/assemblage-$f.log" 2>&1
    "$b" -u Atelier/controle.py "$f" > "Calcul/controle-$f.log" 2>&1
done
