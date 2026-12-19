"""Contrôle de la portabilité du fichier sur un autre chemin, sous Blender."""
import bpy, os, json,hashlib
from pathlib import Path as P
import sys
racine=P('Sauvegarde/V62')
noms=['Tournage/Traverse-Tournage.blend','Accords/Scenes/Mont-V58.blend','Accords/Scenes/Mont-V58-Passage.blend','Accords/Scenes/Mont-V58-Finition.blend','Village/Scenes/Demeures.blend','Village/Scenes/Village.blend','Village/Scenes/Seuils.blend','Village/Scenes/Venelles.blend','Village/Scenes/Voirie.blend']
for n in noms:
    p=racine/n
    p.parent.mkdir(exist_ok=True,parents=True)
    if not p.exists():os.link(sys.argv[1] if n==noms[-1] else n,p)
bpy.ops.wm.open_mainfile(filepath=str((racine/noms[-1]).resolve()),load_ui=False,use_scripts=False)
r=[]
for l in bpy.data.libraries:
    assert not l.is_missing,l.name
    p=P(getattr(l,"filepath_abs",bpy.path.abspath(l.filepath,library=l.parent))).resolve()
    assert p.is_relative_to(racine.resolve()),(l.name,str(p))
    r.append(dict(bibliotheque=str(p.relative_to(racine.resolve())),taille=p.stat().st_size))
assert not [x.name for x in bpy.data.images if x.source=='FILE' and not x.packed_file and not P(bpy.path.abspath(x.filepath,library=x.library)).is_file()]
s=bpy.context.scene
assert len(s.objects)==json.loads(P('Controle/etude.json').read_text())['bilan']['objets']
d=dict(scene=hashlib.sha256((racine/noms[-1]).read_bytes()).hexdigest(),objets=len(s.objects),liaisons=r)
print(d,flush=True)
P('Controle/portabilite.json').write_text(json.dumps(d,ensure_ascii=False,indent=1))
print('FIN')
