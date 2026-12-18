"""Lancer avec bpy 4.5.17, NumPy depuis la racine de l'atelier."""
from extraire import *
import hashlib
from barbacane import *
from secteur import D
def sha(f):return hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
SOURCE='70c9e2848a7813e4e2cffbb475010eb426e43e00851db0807c1d5ded66b84ce4'
def verifier(s):
    assert not any(l.is_missing for l in bpy.data.libraries)
    assert any(l.filepath=='//../../Tournage/Traverse-Tournage.blend' for l in bpy.data.libraries)
    assert len(s.collection.children['V40 • Raccords du Mont'].objects)==126
    assert s.collection.children['Jardin sud • Les quatre bancs']
    assert s.collection.children['V41 • Recalage du front est']
    assert len(s.collection.children['V42 • Passage de la Merveille'].objects)==10
    assert len(s.collection.children[COL].objects)==10
    for o in s.collection.children[COL].objects:
        assert o.type=='MESH' and not o.hide_render and o.data.uv_layers.active
        assert all(m and m.use_nodes for m in o.data.materials)
        assert not o.data.validate()
    for nom in TESTS:assert s.objects[nom].modifiers[MASQUE].show_render
    return len(s.objects)
if __name__=='__main__':
    src=Path(sys.argv[1]).resolve();relire=len(sys.argv)==2
    if not relire:
        dst=Path(sys.argv[2]).resolve();assert not dst.exists() and sha(src)==SOURCE
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    s=bpy.context.scene;c=s.camera;img=s.frame_current
    if relire:
        assert sha(src)==(D/'Mesures/master.sha256').read_text().split()[0]
        d=json.loads((D/'Mesures/construction.json').read_text())
        assert c.name==d['camera'] and img==d['frame'] and verifier(s)==d['objets']
        reference=np.loadtxt(D/'Mesures/camera-master.csv',delimiter=',',skiprows=1)
        key={fc.array_index:fc for fc in c.animation_data.action.fcurves if fc.data_path=='location'}
        assert max(abs(key[k].evaluate(int(j))-pt[k])for j,*pt in reference for k in range(3))<1e-5
        s.frame_set(398);extraire(s,'apres');print('Relecture complète')
    else:
        d=dict(camera=c.name,frame=img,anciens=len(s.objects),source=sha(src))
        print('caméra',c.name,c.parent,c.constraints.values(),s.frame_start,s.frame_end)
        if c.animation_data and c.animation_data.action:
            a=c.animation_data.action
            courbes={fc.array_index:fc for fc in a.fcurves if fc.data_path=='location'}
            print('position',list(courbes),a.name)
            if set(courbes)=={0,1,2} and not c.parent and len(c.constraints)==0:
                position=[[j]+[courbes[k].evaluate(j)for k in range(3)] for j in range(s.frame_start,s.frame_end+1)]
                np.savetxt(D/'Mesures/camera-master.csv',position,header='image,x,y,z',comments='',delimiter=',',fmt='%.6f')
        s.frame_set(398)
        col=bpy.data.collections.new(COL);s.collection.children.link(col)
        d['objets_ajoutes']=construire(col)
        for n in TESTS:
            o=s.objects[n];print(n,o.library,o.data.library,o.data.users,len(o.data.vertices))
            if o.library:
                # Remplacer seulement l'instance liée du tablier dans la scène.
                assert not any(c.library for c in o.users_collection)
                cp=o.copy();cp.data=o.data.copy()
                for co in list(o.users_collection):
                    co.objects.unlink(o);co.objects.link(cp)
                cp.name=n
            elif o.data.library or o.data.users>1:
                o.data=o.data.copy()
        d['sommets_masques']={o:masquer(s.objects[o],critere)for o,critere in TESTS.items()}
        print(d)
        assert d['sommets_masques'][MURETS]==16*len(OUEST+EST)
        bpy.context.view_layer.update()
        if '--essai' in sys.argv:extraire(s,'apres')
        s.frame_set(img);bpy.context.view_layer.update()
        d['objets']=verifier(s);assert s.camera==c and d['objets']==d['anciens']+10
        (D/'Mesures/construction.json').write_text(json.dumps(d,ensure_ascii=False,indent=2,default=str))
        if '--essai' not in sys.argv:
            bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
            h=sha(dst);print(h);(D/'Mesures/master.sha256').write_text(h+'  Angle/Scenes/Mont-V43.blend\n')
