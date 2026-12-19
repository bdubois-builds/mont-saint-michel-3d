"""Rouvrir le master livré, contrôler la réversibilité et isoler les maillages de contrôle."""
from integrer import *
bpy.ops.wm.open_mainfile(filepath=str(Path(sys.argv[1]).resolve()),load_ui=False,use_scripts=False)
assert all(not l.is_missing for l in bpy.data.libraries)
assert any(l.filepath=="//../../Tournage/Traverse-Tournage.blend" for l in bpy.data.libraries)
s=bpy.context.scene;info=json.loads((mes/'integration.json').read_text())
assert s.camera.name==info['camera'] and s.frame_current==info['frame'] and len(s.objects)==info['objets']
assert len(s.collection.children[duo].objects)==info['volumes']
s.frame_set(398)
assert not valider(s)[1]
K={int(i)for g in table('lots.csv')for i in g['sources'].split()}
for phase in ['apres','avant','controle']:
    actif=phase!='avant'
    visible(s,actif)
    T=faces(s.objects[mur])
    comparer(T,raw[~np.isin(raw[:,0],list(K))] if actif else raw)
    print(phase,len(T))
    if phase=='controle':continue
    dg=bpy.context.evaluated_depsgraph_get()
    for nom,label in [(mur,'mur'),(pare,'pare')]:
        np.savez_compressed(root/(label+'-'+phase+'.npz'),**meshdata(s.objects[nom].evaluated_get(dg)))
    if actif:
        geo={str(i)+k:v for i,o in enumerate(s.collection.children[duo].objects)for k,v in meshdata(o).items()}
        np.savez_compressed(mes/'volumes.npz',**geo)
        (mes/"ordre.json").write_text(json.dumps([o["Reprise"]for o in s.collection.children[duo].objects]))
        for nom,label in [(calage.SOL,'sol'),('Pavés et marches • réseau public','paves')]:
            np.savez_compressed(root/(label+'.npz'),**meshdata(s.objects[nom].evaluated_get(dg)))
print('OK V40')
