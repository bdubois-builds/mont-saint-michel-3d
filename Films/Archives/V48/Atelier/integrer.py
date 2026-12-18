"""Lancer avec bpy 4.5.17, NumPy depuis la racine de l'atelier."""
from inventaire import *
import json
import hashlib
from ensemble import *

def sha(f):return hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
SOURCE='6cf9b66bffe5b0c1ddffba6b7b80885d69b23817d1fcd8fe8714dd88667137d9'
def verifier(s):
    assert not any(l.is_missing for l in bpy.data.libraries)
    assert any(l.filepath=='//../../Tournage/Traverse-Tournage.blend' for l in bpy.data.libraries)
    assert len(s.collection.children['V40 • Raccords du Mont'].objects)==126
    assert s.collection.children['Jardin sud • Les quatre bancs']
    assert s.collection.children['V41 • Recalage du front est']
    assert len(s.collection.children['V42 • Passage de la Merveille'].objects)==10
    assert len(s.collection.children['V43 • Barbacane du Châtelet'].objects)==10
    assert len(s.collection.children['V44 • Terrasse du Châtelet'].objects)==12
    assert len(s.collection.children[COL].objects)==len(NOMS)
    assert len(s.collection.children['V46 • Jardin haut et cour du degré'].objects)==22
    assert s.objects['Versants et grève du Mont'].data.shape_keys.key_blocks['V47 • Raccord au granite'].value==1.
    assert len(s.collection.children['V47 • Terrasses des logis et versant du Poulain'].objects)==16
    assert all(s.objects[t].modifiers['V47 • Dépose des bords ouverts'].show_render for t in SUPPORTS[:2])
    for n in ('Châtelet • porte, tourelles et machicoulis','Châtelet • assises des deux tourelles et du tympan'):
        assert s.objects[n].data.shape_keys.key_blocks['V44 • Profil des deux tambours'].value==1.
    assert len(s.objects['Châtelet • pavoisement'].data.shape_keys.key_blocks)==6
    for o in s.collection.children[COL].objects:
        assert o.type=='MESH' and not o.hide_render and o.data.uv_layers.active
        assert all(m and m.use_nodes for m in o.data.materials)
        assert not o.data.validate()
    for nom in SUPPORTS:assert s.objects[nom].modifiers[M].show_render
    assert s.objects[SOCLE].data.shape_keys.key_blocks[RETRAIT].value==1.
    assert s.objects[SOCLE_EST].data.shape_keys.key_blocks[COIN].value==1.
    return len(s.objects)
if __name__=='__main__':
    src=Path(sys.argv[1]).resolve();relire=len(sys.argv)==2 or sys.argv[2]=='--atlas'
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
        print('Relecture complète',d['objets'])
        if '--atlas' in sys.argv:
            from atlas import calcul
            from controle import scene
            from mesure_laser import comparer
            s.frame_set(398);scene(s,'V48');comparer(s,'V48');calcul(s,'apres')
        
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
        from mesure_laser import comparer
        comparer(s,'V47')
        
        d['objets_ajoutes'],d['reprises']=construire(s)
        
        print(d)
        bpy.context.view_layer.update()

        s.frame_set(img);bpy.context.view_layer.update()
        d['objets']=verifier(s);assert s.camera==c and d['objets']==d['anciens']+len(NOMS)
        (D/'Mesures/construction.json').write_text(json.dumps(d,ensure_ascii=False,indent=2,default=str))
        if '--essai' not in sys.argv:
            bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
            h=sha(dst);print(h);(D/'Mesures/master.sha256').write_text(h+'  Facades/Scenes/Mont-V48.blend\n')
