#!/usr/bin/env bash
# Contrôle ponctuel de la perspective sous la herse, après extension du secteur.
set -eu
b="${BLENDER_PYTHON:-python3}"
export DESTINATION=Calcul/Cour
"$b" -u Atelier/sequence.py 960 934 888 779 704 >Calcul/raccord.log 2>&1
