#!/bin/bash
# Depuis la racine de l'atelier, avec b = Python bpy, src = V56 et dst = V57.
set -eu
: "${src:?}" "${dst:?}" "${b:?}"
mkdir -p Images
vue() {
  echo "Début $* $(date -u +%T)"
  F=$dst
  test "$3" != Avant || F=$src
  "$b" -u Atelier/tirage.py "$F" "$@" > "log-$3-$4" 2>&1 || { tail -12 "log-$3-$4" | cut -c1-200 ; return 1; }
  grep -E '^Triangles|^Parents|^CADRE|^Contexte|^PLAN' "log-$3-$4" | tail -7
  echo "Fin $(date -u +%T)"
}
if [ "${1:-}" = duos ];then
  for etat in Avant Apres; do
    if [ "$etat" = Avant ]; then larg=936; ech=4; else larg=1152; ech=7; fi
    for vues in "Terrasse Loggia" "Rue3 Rue5 Rue7" "Moulin Acces Fanils" "Rayon Bases Lancettes" "Calotte Angle" "Jumeaux Bosquet Palier Comble" "Couesnon Gabriel Enclos" "Chevet Nord" "GrandeRue RueHaute";do
      if [ "$etat" = Avant ] && [ "$vues" = "Jumeaux Bosquet Palier Comble" ];then vues="Jumeaux Bosquet";fi
      vue "$larg" "$ech" "$etat" $vues
    done
  done
else vue "$@";fi
