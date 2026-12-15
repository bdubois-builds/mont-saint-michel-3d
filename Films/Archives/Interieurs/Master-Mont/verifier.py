"""Vérification après fermeture puis réouverture du master. Aucune écriture dans la scène."""
from pathlib import Path
import sys,bpy,math,hashlib,collections,json
import numpy as np
from mathutils import Vector as V
D=Path(__file__).resolve().parent
f=D/'Mont-Saint-Michel-Master.blend'
bpy.ops.wm.open_mainfile(filepath=str(f),use_scripts=False,load_ui=True)
s=bpy.context.scene
assert s.name=='00 • Le Mont • master'
print('Master',f.name,'•',f.stat().st_size,'octets • Blender',bpy.app.version_string)
print('Objets dans la scène principale',len(s.objects),'• scènes',len(bpy.data.scenes),'• matériaux',len(bpy.data.materials))
print('Éléments de la scène principale',dict(collections.Counter(o.type for o in s.objects)))
print('Bibliothèques externes',len(bpy.data.libraries))
assert not bpy.data.libraries
miss=[i for i in bpy.data.images if i.source in ('FILE','TILED','SEQUENCE') and not i.packed_file]
assert not miss,[e.name for e in miss]
print('Images intégrées',sum(bool(i.packed_file) for i in bpy.data.images),'• fichiers image manquants',len(miss))
print('Chemins enregistrés, provenance et données empaquetées comprises',len(set(bpy.utils.blend_paths(absolute=True,packed=False))))
bpy.ops.file.report_missing_files()
assert len(bpy.data.scenes)==12
for sc in bpy.data.scenes:
    print(sc.name, '•',len(sc.objects),'objets • caméra',sc.camera.name,'•',sc.frame_start,'à',sc.frame_end)
    assert sc.camera and sc.camera.name in sc.objects
    assert sc.render.engine=='CYCLES'
for nom in ('Salle des Chevaliers','Promenoir des moines','Salle de la Roue','Crypte Saint-Martin'):
    c=bpy.data.collections[nom]
    assert all(o.name in s.objects and not o.library for o in c.all_objects)
    assert all(not o.visible_transmission and not o.visible_glossy for o in c.all_objects if o.type=='LIGHT' and o.data.type=='AREA')
    print(nom,'•',len(c.all_objects),'objets •',sum(o.type=='MESH' for o in c.all_objects),'maillages de la salle dans le master')
for nom in ('Poulain • rails au seuil','Poulain • joues au seuil','Parvis • retrait derrière le promenoir',
            'Saut-Gaultier • dégagement de la salle','SM • Repère du transept sud','Chevaliers • repère de la Merveille',
            'Roue • axe du poulain','Promenoir • repère de la Merveille','Traversée • plan-séquence'):
    assert s.objects.get(nom),nom
assert len(s.objects['Merveille • mur des Chevaliers'].data.polygons)==30
assert s['prise_rayons'] and s['nuances_ouest']
assert all(s.objects['Vantaux   ·   façade occidentale, porte latérale '+k].get('vol_panneaux') for k in ['sud','nord'])
assert bpy.data.materials.get('Hôtes • chaux mate entre les dalles') and bpy.data.materials.get('V19 • verre des ogives')
gris=bpy.data.materials['Réfectoire • grisaille • sud']
assert any(n.label=='Jour à travers la grisaille' for n in gris.node_tree.nodes)
print('Reprises de la façade, des Hôtes, de la grisaille et de la lisière vérifiées',dict(s['lisiere_saint_aubert_v20']))
print('Rails du poulain, arase du parvis et mur des Chevaliers présents.')
retours=bpy.data.collections['Saint-Martin • arrière des baies et retour ouest']
assert len(retours.objects)==8
for scene in bpy.data.scenes:
    integral=scene.name[:2] in ('00','01','02','03')
    assert all((o.name in scene.objects)==integral for o in retours.objects)
assert all(not o.visible_glossy and not o.visible_transmission and not o.visible_camera
           for o in retours.objects if o.type=='LIGHT')
# Relever les obstacles éventuels dans les axes de la crypte directement dans le décor assemblé.
dep=bpy.context.evaluated_depsgraph_get()
bpy.context.view_layer.update()
T=s.objects['SM • Repère du transept sud'].matrix_world.copy()
Ti=T.inverted()
vitres=[o for o in s.objects if o.name.startswith('SM • Grisaille • ')]
assert len(vitres)==5
for o in vitres:
    v=[Ti@o.matrix_world@V(p) for p in o.bound_box]
    milieu=sum(v,V((0,0,0)))/len(v)
    normale=V((1,0,0) if milieu.x>4 else (-1,0,0) if milieu.x<-5 else (0,-1,0))
    for pente in (-.23,0,.32):
        d=(normale+V((0,0,pente))).normalized()
        ok,p,_,_,objet,_=s.ray_cast(dep,T@(milieu+.02*normale),T.to_3x3()@d,distance=1.25)
        assert ok and objet.name.startswith('SM • Retours à la chaux'),o.name
    print(o.name,'• jour réfléchi sur la chaux aux trois inclinaisons')
for k in [0,1,2,3,4,5,6]:
    hit,p,n,i,ob,tr=s.ray_cast(dep,T@V((k-.5,-.32,3.12)),T.to_3x3()@V((0,0,1)),distance=10)
    assert hit and ob.name.startswith('SM •'),(ob.name if ob else 'ciel',k)
    print('Sous la voûte • x',k-.5,'m • intrados',round((Ti@p).z,3),'m')
# Comparaison d'une grille par cadrage avec les volumes historiques.
n=0;pc=collections.Counter();cour=0
for o in bpy.data.collections['Crypte Saint-Martin'].all_objects:
    if o.type!='CAMERA': continue
    for i in range(21):
        for j in range(13):
            u=2*(i+.5)/21-1;v=2*(j+.5)/13-1
            d=o.matrix_world.to_3x3()@V((u*18,(v*.3125+o.data.shift_y)*36,-o.data.lens))
            h,q,vec,ix,hit,mat=s.ray_cast(dep,o.matrix_world.translation,d.normalized(),distance=22.)
            n+=1
            if not h or not hit.name.startswith('SM •'):
                pc[hit.name if h else 'vide']+=1
            elif hit.name.startswith('SM • Escalier ouest'):
                cour+=1
print('Axes contrôlés dans le master',n,'• dont retour du palier ouest',cour,'• obstacles inattendus ou points sans contact',dict(pc))
assert n==12*21*13 and cour>0
assert not pc,pc
assert all(sc.render.filepath.startswith('//Rendus/') for sc in bpy.data.scenes)
print('Toutes les sorties sont relatives au dossier de la maquette.')
print('Vérification terminée.')

