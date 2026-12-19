from legendes import duos
from pathlib import Path as P
import json,sys
f=P('Atelier/atlas.html').read_text()
plans=json.loads(P('Mesures/film.json').read_text())['chapitres'] if P('Mesures/film.json').exists() else [['01 · La baie',0],['02 · Tour Gabriel',3],['03 · Le chevet',6]]
# Aucun appel à un serveur, y compris lorsque le dossier est ouvert sur un disque externe.
def var(a):return json.dumps(a,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
donnees=json.loads(P('Mesures/profils.json').read_text())
assert len(duos)==22 and len(donnees)==54
f=f.replace('__MURS__',var(json.load(open('Mesures/murs.json')))).replace('__DUOS__',var(duos)).replace('__SITES__',var(donnees)).replace('__PLANS__',var(plans))
P('Comparer.html').write_text(f)
P('Survol.html').write_text('<!doctype html><html lang="fr"><meta charset="utf-8"><title>Survol du Mont</title><meta http-equiv="refresh" content="0;url=Comparer.html#film"><a href="Comparer.html#film">Ouvrir le survol</a></html>')

