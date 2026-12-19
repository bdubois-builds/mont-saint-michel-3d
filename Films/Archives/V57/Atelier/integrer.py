"""Lancer avec bpy 4.5.17, NumPy depuis la racine de l'atelier."""
from inventaire import *
import json
import hashlib
from ensemble import *

def sha(f):return hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
SOURCE='c051de8c67a5e8b0f465a066770990240ab9ca0fe7059e62f3bd22a24f00abf3'
DECALAGE=[.5168104119190761,-.2088180981908297,0.]
def verifier(s):
    assert not any(l.is_missing for l in bpy.data.libraries)
    assert any(l.filepath=='//../../Tournage/Traverse-Tournage.blend' for l in bpy.data.libraries)
    assert len(s.collection.children['V40 • Raccords du Mont'].objects)==126
    assert s.collection.children['Jardin sud • Les quatre bancs']
    assert s.collection.children['V41 • Recalage du front est']
    assert len(s.collection.children['V42 • Passage de la Merveille'].objects)==10
    assert len(s.collection.children['V43 • Barbacane du Châtelet'].objects)==10
    assert len(s.collection.children['V44 • Terrasse du Châtelet'].objects)==12
    assert len(s.collection.children[COL].objects)==NOMS
    assert len(s.collection.children['V46 • Jardin haut et cour du degré'].objects)==22
    assert s.objects['Versants et grève du Mont'].data.shape_keys.key_blocks['V47 • Raccord au granite'].value==1.
    assert len(s.collection.children['V47 • Terrasses des logis et versant du Poulain'].objects)==16
    assert all(s.objects[t].modifiers['V47 • Dépose des bords ouverts'].show_render for t in ('Tribunes et bâtiments monastiques','Châtelet et logis'))
    for n in ('Châtelet • porte, tourelles et machicoulis','Châtelet • assises des deux tourelles et du tympan'):
        assert s.objects[n].data.shape_keys.key_blocks['V44 • Profil des deux tambours'].value==1.
    assert len(s.objects['Châtelet • pavoisement'].data.shape_keys.key_blocks)==6
    for o in s.collection.children[COL].objects:
        assert o.type=='MESH' and not o.hide_render and o.data.uv_layers.active
        assert all(m and m.use_nodes for m in o.data.materials)
        assert not o.data.validate()
    assert len(s.collection.children['V48 • Galeries et façades hautes'].objects)==17
    assert len(s.collection.children['V49 • Cloître, réfectoire et Saint-Pierre'].objects)==13
    assert len(s.collection.children['V50 • Parvis et degrés de l’Ouest'].objects)==11
    assert s.objects['Saut-Gaultier • grands emmarchements et balustrades'].data.shape_keys.key_blocks['V51 • Raccord du Saut-Gaultier'].value==1.
    assert len(s.collection.children['V51 • Le versant sud de la nef'].objects)==22
    assert len(s.collection.children['V52 • De la corniche à l’archange'].objects)==21
    assert len(s.collection.children['V53 • Nef et croisillon nord'].objects)==21
    assert len(s.collection.children['V54 • Les éperons de la terrasse occidentale'].objects)==19
    assert s.objects['Versants et grève du Mont'].data.shape_keys.key_blocks['V54 • Assise du rocher occidental'].value==1.
    assert len(s.collection.children['V55 • Les trois lancettes et le glacis du Poulain'].objects)==26
    assert s.objects['Versants et grève du Mont'].data.shape_keys.key_blocks['V55 • Lit des moellons de pente'].value==1.
    assert len(s.collection.children['V56 • Arcatures et croupe du levant'].objects)==40
    assert s.objects[historique[1262][0]].data.shape_keys.key_blocks['V56 • Réserve des tableaux'].value==1.
    for i in (104,181,256,314,516):
        assert s.objects[historique[i][0]].modifiers['V57 • Ligne de la sablière'].show_render
    assert s.objects[historique[336][0]].modifiers['V57 • Assise de la tour Gabriel'].show_render
    from accord import NOM
    assert sum(1 for m in bpy.data.materials if m.use_nodes and m.node_tree.nodes.get(NOM) and m.node_tree.nodes[NOM].inputs[0].default_value==1.)==9
    MODIF=[historique[i][0]for i in (4,5,6,7,33,584,587,591,592,593,167,243,4371,336,1008,147,4250,223,297,3718,337,4311,4328)]
    for nom in MODIF:
        o=s.objects[nom]
        assert o.modifiers[MASQUE].show_render and o.data.attributes[MASQUE]
    m=s.objects['Flèche et clocher'].modifiers['V52 • Dégagement de la flèche']
    assert m.show_render and m.show_viewport and m.node_group
    assert np.allclose(s.objects['Archange'].delta_location, DECALAGE, atol=1e-6)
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
        f=D/'Mesures/liaisons.json'
        if f.exists():
            for n,h in json.loads(f.read_text()).items():
                o=s.objects[n]
                assert not o.data.library and hashlib.sha256(pts(o,False).round(6).tobytes()).hexdigest()==h,n
            print('Sept parements et pavages relus à leurs positions finales')
        reference=np.loadtxt(D/'Mesures/camera-master.csv',delimiter=',',skiprows=1)
        key={fc.array_index:fc for fc in c.animation_data.action.fcurves if fc.data_path=='location'}
        assert max(abs(key[k].evaluate(int(j))-pt[k])for j,*pt in reference for k in range(3))<1e-5
        print('Relecture complète',d['objets'])
        assert len(reference)==2304
        if '--atlas' in sys.argv:
            from inspection import inventaire,calcul
            s.frame_set(398)
            inventaire(s,'apres')
            calcul(s,'apres')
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

        
        d['objets_ajoutes'],d['reprises']=construire(s)
        
        from accord import appliquer
        d['accord']=appliquer()
        print('Nouvelle collection',len(d['objets_ajoutes']),flush=True)
        bpy.context.view_layer.update()

        s.frame_set(img);bpy.context.view_layer.update()
        d['objets']=verifier(s);assert s.camera==c and d['objets']==d['anciens']+NOMS
        (D/'Mesures/construction.json').write_text(json.dumps(d,ensure_ascii=False,indent=2,default=str))
        if '--essai' not in sys.argv:
            bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
            h=sha(dst);print(h);(D/'Mesures/master.sha256').write_text(h+'  Atlas/Scenes/Mont-V57.blend\n')

