"""Depuis l'avant-dernière V57 seulement. Le chemin unique depuis la V56 se trouve dans ensemble.py."""
from integrer import *
from solins import proteger
src,dst=map(lambda x:Path(x).resolve(),sys.argv[1:3])
assert sha(src)=='5bd12d7eb01427a5d2a17379d425bdfee02106680bf89cf7c54e013eab095d01'
assert not dst.exists()
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
s=bpy.context.scene;img=s.frame_current
s.frame_set(398)
n=proteger(s,historique)
print(n,flush=True)
assert sum(x['toit'] for x in n.values()) and sum(x['nord'] for x in n.values())
p=D/'Mesures/construction.json'
d=json.loads(p.read_text())
d['reprises'].update({k:f['masque']for k,f in n.items()});d['solins']=n
s.frame_set(img);bpy.context.view_layer.update()
assert verifier(s)==7015
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
h=sha(dst)
p.write_text(json.dumps(d,ensure_ascii=False,indent=2))
print('Master',h);(D/'Mesures/master.sha256').write_text(h+'  Atlas/Scenes/Mont-V57.blend\n')
