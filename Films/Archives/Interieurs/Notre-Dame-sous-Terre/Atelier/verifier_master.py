"""Contrôle en lecture seule du master, autonome, après réouverture."""
from pathlib import Path
import bpy,sys,collections
from mathutils import Vector as V
import numpy as np
f=Path(sys.argv[1]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=True,use_scripts=False)
s=bpy.context.scene
assert s.name=='00 • Le Mont • master',s.name
print('Fichier',f.name,'•',f.stat().st_size,'octets')
print('Blender',bpy.app.version_string,'•',len(bpy.data.scenes),'scènes')
print('Bibliothèques',len(bpy.data.libraries),[x.filepath for x in bpy.data.libraries])
assert len(bpy.data.scenes)==20
assert all(Path(bpy.path.abspath(l.filepath)).is_file() and l.filepath.startswith('//') for l in bpy.data.libraries)
assert len(bpy.data.libraries)<=1
manq=[i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file]
print('Images intégrées',sum(i.packed_file!=None for i in bpy.data.images),'• manquantes',manq)
assert not manq
manquants=[i.name for i in bpy.data.user_map() if i.is_missing]
assert not manquants,manquants[:6]
ancre='SE • Repère de la chapelle'
roue='Roue • axe du poulain'
for sc in bpy.data.scenes:
    print(sc.name,'•',len(sc.objects),'objets •',sc.camera.name,sc.frame_start,sc.frame_end)
    assert sc.camera and sc.camera.name in sc.objects
    assert 'Ouest • vers la chapelle' not in sc.objects
    if sc.name[:2] in ('00','01','02','03','11','14'):
        assert sc.objects[ancre]==s.objects[ancre] and sc.objects[roue]==s.objects[roue]
        assert 'SE • Roue • face occidentale percée' in sc.objects
        assert sc.objects['SE • Vitrages traversants • quatre jours au midi']==s.objects['SE • Vitrages traversants • quatre jours au midi']
assert len(s.objects)>=6460
assert len([o for o in bpy.data.objects if o.name.startswith(roue)])==1
AU='AU • Repère de l’Aumônerie'
for sc in bpy.data.scenes:
    if sc.name[:2] in ('00','01','02','03','15'):
        for nom in [AU,'AU • Vitrages traversants • huit fenêtres','AU • Travée 4 • quartiers d’arêtes']:
            assert sc.objects[nom]==s.objects[nom]
        assert sum(o.type=='LIGHT' and o.name.startswith('AU ') for o in sc.objects)==(56 if sc.name[:2]=='15' else 0)
        if sc.name[:2]!='15':
            for nom in ('Terrasse ouest et soubassements','Merveille • réfectoire et salle des Hôtes','Merveille • logis et contreforts à l’est'):
                assert sc.objects[nom]==s.objects[nom] and not sc.objects[nom].library and 'Aumônerie' in sc.objects[nom]
assert len([o for o in bpy.data.objects if o.name.startswith(AU)])==1
ancre="CL • Repère du Cellier"
for sc in bpy.data.scenes:
    no=sc.name[:2]
    if no not in ('00','01','02','03','16'):continue
    for name in (ancre,'CL • Vitrages • cinq lancettes','CL • Travée 7 • quartiers d’arêtes',AU,'AU • Vitrages traversants • huit fenêtres'):
        assert sc.objects[name]==s.objects[name],(sc.name,name)
    assert sum(o.type=='LIGHT' and o.name.startswith('CL ') for o in sc.objects)==(24 if no=='16' else 0)
    assert ('CL • Revers ouvert' in sc.objects)==(no=='16')
    assert ('AU • Cellier • vantaux' in sc.objects)==(no!='16')
    assert ('CL • Retour des vantaux de l’Aumônerie' in sc.objects)==(no!='16')
    if no!='16':
        for nom in ('Terrasse ouest et soubassements','Merveille • salle des Chevaliers'):
            assert sc.objects[nom]==s.objects[nom] and not sc.objects[nom].library and 'Cellier' in sc.objects[nom]
ancre='ND • Repère des deux nefs'
assert len([o for o in bpy.data.objects if o.name.startswith(ancre)])==1
assert not bpy.data.libraries
assert sum(bool(i.packed_file) for i in bpy.data.images)==339
se=set(bpy.data.collections['Notre-Dame-sous-Terre'].all_objects)
assert all(o.type!='LIGHT' for o in se)
for sc in bpy.data.scenes:
    if sc.name[:2] in ('00','01','02','03','17'):
        assert se.issubset(set(sc.objects))
    assert len([o for o in sc.objects if o.type=='LIGHT' and o.name.startswith('ND ')])==(34 if sc.name[:2]=='17' else 0)
print('Notre-Dame-sous-Terre • objets partagés',len(se))
dg=bpy.context.evaluated_depsgraph_get();dg.update()
M=s.objects[ancre].matrix_world;inv=M.inverted()
a=np.array([-.93,-5.5,-.159]);b=np.array([19.06,5.97,7.5])
intrus=[]
for ob in s.objects:
    if ob in se or ob.type!='MESH' or ob.hide_render:continue
    o=ob.evaluated_get(dg)
    T=np.array(inv@o.matrix_world);bb=np.array(o.bound_box)@T[:3,:3].T+T[:3,3]
    if (bb.max(0)<a).any() or (bb.min(0)>b).any():continue
    me=o.data
    vs=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',vs)
    v=vs.reshape((-1,3))@T[:3,:3].T+T[:3,3]
    t=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',t)
    p=v[t.reshape((-1,3))]
    index=(p.max(1)>a).all(1)&(p.min(1)<b).all(1)
    if index.any():
        print(ob.name,int(index.sum()),'triangles à contrôler')
        intrus.append(ob.name)
print('Maillages tiers recoupant le volume utile',len(intrus))
sys.path.insert(0,str(Path(__file__).resolve().parent))
assert not intrus,intrus
from controles import controles
v=bpy.data.scenes['17 • Notre-Dame-sous-Terre • Vues']
bpy.context.window.scene=v
dg=bpy.context.evaluated_depsgraph_get();dg.update()
controles(v,dg)
from controles import verifier_travelling
f=bpy.data.scenes["17 • Notre-Dame-sous-Terre • 15 s"]
bpy.context.window.scene=f
verifier_travelling(f)
print("Réouverture, géométrie et raccord contrôlés.")
