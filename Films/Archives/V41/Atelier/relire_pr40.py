"""Rejouer directement le générateur intact de la PR 40 sur sa propre V39."""
import sys,hashlib,runpy,json
from pathlib import Path
from extraire import charger,extraire
from secteur import D
source,script=map(Path,sys.argv[1:3])
def sha(f):return hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
assert sha(source)=='8790991f39f391c8f132d29b0c880e7d8e1a3e20fc8444438c8b7f90b2507144'
assert sha(script)=='dc10d579dfbee4b22e90da9d5bc3f6a168bdd116809b3d16d8be4d3742ceae7a'
scene=charger(source)
m=runpy.run_path(str(script))
obs,bilan=m['construire'](scene)
scene.frame_set(398)
import bpy
bpy.context.view_layer.update()
assert not any(l.is_missing for l in bpy.data.libraries)
stats=dict(commit='02c97185b3c3084170800ef0ae1a63acef591a88',sha256_modele=sha(source),sha256_script=sha(script),
           faces=sum(len(o.data.polygons)for o in obs),objets={o.name:len(o.data.polygons)for o in obs},masques=bilan)
print(stats['faces'],len(obs))
(D/'Mesures/rejeu-PR40.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False))
extraire(scene,'claude')
