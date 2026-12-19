"""Dernière passe V57 depuis le premier master vérifié. Préférer integrer.py pour reconstruire depuis la V56."""
from integrer import *
from profil_gabriel import recalage,LIES
src,dst=map(lambda x:Path(x).resolve(),sys.argv[1:3])
assert sha(src)=='6f1f7d6a85f9062c2fedc9802556965614c6df6e73116a3636f22b4712ca099e'
assert not dst.exists()
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
s=bpy.context.scene;img=s.frame_current
s.frame_set(398)
d=recalage(s,True)
temoin={}
for i in LIES:
    n=historique[i][0];o=s.objects[n]
    assert o.data.is_editable and n in d and not o.data.library
    temoin[n]=hashlib.sha256(pts(o,False).round(6).tobytes()).hexdigest()
s.frame_set(img);bpy.context.view_layer.update()
assert verifier(s)==7015
(D/'Mesures/liaisons.json').write_text(json.dumps(temoin,ensure_ascii=False,indent=1))
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
h=sha(dst);print('Master',h);(D/'Mesures/master.sha256').write_text(h+'  Atlas/Scenes/Mont-V57.blend\n')
