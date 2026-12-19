"""Construire et vérifier les raccords V65 et la promenade du village avec bpy 4.5.

Lancer python Atelier/scene.py depuis le dossier qui contient Controle et
Village. Le fichier Passages.blend est créé à côté de Retouches.blend. Pour
vérifier un fichier existant sans le régénérer, ajouter --verifier.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from commun import actif, ecrire, lire, sauver, sha

BASE = Path('Village/Scenes/Retouches.blend')
CIBLE = BASE.with_name('Passages.blend')
CAMERAS = Path('Controle/cameras-v65.json')
CHEMINS = Path('Controle/chemins-v65.json')
TITRE = 'V65 • Marches et murets'
AXES = 'V63 • Itinéraires au sol'
SOMMAIRE = 'V63 • Carnet de marche'


def programme():
    film,reseau = lire(CAMERAS),lire(CHEMINS)
    assert film['fps']==15 and film['champ_horizontal']==86
    assert len(film['plans'])==len(reseau['plans'])==50
    plans = []
    debut = 1
    for i,(p,r) in enumerate(zip(film['plans'],reseau['plans']),1):
        assert p['id']==r['id']==f'P{i:03d}'
        assert p['images']==len(p['poses']) and p['images']>=3
        assert len(p['axe_poses'])==len(r['axes'])
        nom = p['id']+' • '+r['titre']
        assert len(nom.encode())<=63
        fin = debut+p['images']-1
        plans.append(dict(id=p['id'],nom=nom,debut=debut,fin=fin,images=p['images'],
                          depart=r['depart'],arrivee=r['arrivee'],secteur=r['secteur'],
                          rues=r['noms'],axes=r['axes'],images_axes=[debut+k for k in p['axe_poses']]))
        debut = fin+1
    return film,reseau,plans


def canaux(poses):
    # Blender regarde vers -Z local, +Y en haut. XYZ donne l'azimut depuis
    # +X vers +Y et l'inclinaison positive vers le haut, sans roulis.
    x,y,z,az,inc = np.asarray(poses,dtype=float).T
    return {('location',0):x,('location',1):y,('location',2):z,
            ('rotation_euler',0):np.deg2rad(90+inc),
            ('rotation_euler',2):np.deg2rad(az-90)}


def animer(ob,plan,poses):
    valeurs = canaux(poses)
    temps = np.arange(plan['debut'],plan['fin']+1)
    ob.rotation_mode = 'XYZ'
    # La première clé crée automatiquement le bon emplacement d'action
    # dans Blender 4.5. Remplir ensuite chaque courbe en une seule passe.
    for chemin,index in valeurs:
        ob.keyframe_insert(data_path=chemin,index=index,frame=plan['debut'])
    action = ob.animation_data.action
    action.name = plan['nom']
    for courbe in action.fcurves:
        v = valeurs[courbe.data_path,courbe.array_index]
        cles = courbe.keyframe_points
        cles.add(len(v)-1)
        cles.foreach_set('co',np.column_stack((temps,v)).astype('f4').ravel())
        for k in cles:
            k.interpolation = 'LINEAR'
        courbe.update()


def construire():
    from mont import retoucher
    assert sha(BASE)=='3310469f30f9a6ca6a484885693e0a429c48583c689ae87f094d60e8934b7087'
    bpy.ops.wm.open_mainfile(filepath=str(BASE.resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    actif(s)
    s.name=TITRE
    s.frame_set(1)
    retoucher(s)
    film,reseau,plans=programme()
    plan=plans[33]
    assert plan['id']=='P034'
    cam=s.timeline_markers[plan['nom']].camera
    cam.animation_data_clear()
    animer(cam,plan,film['plans'][33]['poses'])
    axe=s.collection.children[AXES].objects['Sol • P034']
    points=axe.data.splines[0].points
    xyz=reseau['plans'][33]['xyz']
    assert len(points)==len(xyz)
    points.foreach_set('co',np.column_stack((xyz,np.ones(len(points)))).astype('f4').ravel())
    s['Caméras SHA256']=sha(CAMERAS)
    s['Itinéraires SHA256']=sha(CHEMINS)
    bpy.data.texts[SOMMAIRE].write('\nV65 · Passage P034 recalé autour de la croix. Les cinq modules figurent dans les collections V65.\n')
    s.frame_set(1)
    sauver(CIBLE)


def verifier_courbes(cam,plan,poses):
    valeurs = canaux(poses)
    temps = np.arange(plan['debut'],plan['fin']+1)
    # Après réouverture, comparer toutes les clés à la précision float32
    # de Blender, indépendamment des sondes de transformation dans la scène.
    for courbe in cam.animation_data.action.fcurves:
        v = valeurs.pop((courbe.data_path,courbe.array_index))
        cles = courbe.keyframe_points
        assert len(cles)==len(v) and all(k.interpolation=='LINEAR' for k in cles)
        co = np.empty(len(v)*2,'f4')
        cles.foreach_get('co',co)
        assert np.array_equal(co.reshape(-1,2),np.column_stack((temps,v)).astype('f4')),plan['id']
    assert not valeurs


def verifier(film,reseau,plans):
    bpy.ops.wm.open_mainfile(filepath=str(CIBLE.resolve()),load_ui=False,use_scripts=False)
    s = bpy.context.scene
    assert s.name==TITRE and not s.library
    assert s['Caméras SHA256']==sha(CAMERAS) and s['Itinéraires SHA256']==sha(CHEMINS)
    assert json.loads(s['Plans V63'])==plans and SOMMAIRE in bpy.data.texts
    assert not any(lib.is_missing for lib in bpy.data.libraries)
    assert not any(o.is_missing or (o.data and o.data.is_missing) for o in s.objects)
    assert not [im.name for im in bpy.data.images if im.source=='FILE' and not im.packed_file
                and not Path(bpy.path.abspath(im.filepath,library=im.library)).is_file()]
    liens = sorted(lib.filepath for lib in bpy.data.libraries if not lib.parent)
    assert '//Voirie.blend' in liens and all(p.startswith('//') for p in liens),liens
    rapport=lire('Controle/reprises.json')
    assert len(s.objects)==rapport['bilan']['objets']
    for ancien,nouveau in rapport['bilan']['remplacements']:
        assert not any(o.library and o.name==ancien for o in s.objects)
        if nouveau:
            assert s.objects[nouveau].library is None
    # Vérifier les matériaux réellement enregistrés, y compris les surcharges
    # au niveau de l’objet qui ne figurent pas dans les slots du maillage.
    dalles=s.objects['V64 • Assises du palier Saint-Pierre']
    granit=dalles.material_slots[0].material
    assert granit and granit.use_nodes
    assert granit.name=='V59 • Venelles • Sols • granit de chaussée'
    assert dalles.data.color_attributes['Quartz'].domain=='POINT'
    for ob in s.objects:
        if ob.type=='MESH' and ob.name.startswith('V65 • '):
            assert ob.material_slots and all(slot.material and not slot.material.is_missing for slot in ob.material_slots),ob.name
    assert set(rapport)=={'ruelle','calvaire','degre','ronde','poulains','bilan'}
    assert s.render.fps==15 and s.render.fps_base==1 and s.frame_start==1 and s.frame_end==plans[-1]['fin']
    assert s.render.resolution_x*9==s.render.resolution_y*16
    assert len(s.timeline_markers)==len(plans)==len(s.collection.children[AXES].objects)
    assert s.collection.children[AXES].hide_render
    max_pos = max_angle = 0.
    controles = []
    for plan,p,q in zip(plans,film['plans'],reseau['plans']):
        m = s.timeline_markers[plan['nom']]
        cam = m.camera
        assert m.frame==plan['debut'] and cam.name==plan['nom'] and not cam.library
        assert json.loads(cam['Itinéraire'])==plan
        assert cam.data.sensor_fit=='HORIZONTAL' and abs(math.degrees(cam.data.angle_x)-86)<1e-4
        verifier_courbes(cam,plan,p['poses'])
        sol = s.collection.children[AXES].objects['Sol • '+p['id']]
        pts = sol.data.splines[0].points
        xyz = np.empty(len(pts)*4,'f4')
        pts.foreach_get('co',xyz)
        assert np.array_equal(xyz.reshape(-1,4)[:,:3],np.asarray(q['xyz'],'f4'))
        essais = [plan['debut'],(plan['debut']+plan['fin'])//2,plan['fin']]
        for frame in essais:
            s.frame_set(frame)
            assert s.camera==cam,(frame,s.camera.name,cam.name)
            pose = p['poses'][frame-plan['debut']]
            a,b = np.deg2rad(pose[3:])
            regard = np.array([np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)])
            droite = np.array([np.sin(a),-np.cos(a),0.])
            attendu = np.column_stack((droite,np.cross(droite,regard),-regard))
            mat = np.asarray(cam.matrix_world)
            max_pos = max(max_pos,float(np.linalg.norm(mat[:3,3]-pose[:3])))
            # Comparer le repère complet, y compris le roulis.
            ecart = np.linalg.norm(mat[:3,:3]-attendu)/(2*math.sqrt(2))
            max_angle = max(max_angle,math.degrees(2*math.asin(min(1.,ecart))))
        controles.append(dict(plan,images_controlees=essais))
    assert max_pos<.0001 and max_angle<.001,(max_pos,max_angle)
    s.frame_set(1)
    bilan = dict(blender=bpy.app.version_string,scene=sha(CIBLE),octets=CIBLE.stat().st_size,
                 granit_palier=granit.name,source=sha(BASE),liens_directs=liens,bibliotheques=len(bpy.data.libraries),
                 cameras=s['Caméras SHA256'],chemins=s['Itinéraires SHA256'],
                 objets_lies=sum(bool(o.library) for o in s.objects),plans=len(plans),
                 images=s.frame_end,fps=s.render.fps,champ_horizontal=round(math.degrees(s.camera.data.angle_x),5),
                 marqueurs=len(s.timeline_markers),cles_lineaires=5*s.frame_end,
                 poses_controlees=3*len(plans),ecart_max_m=max_pos,ecart_max_deg=max_angle)
    ecrire('Controle/scene.json',dict(bilan=bilan,plans=controles,licence=reseau['licence']))
    print('FIN',bilan,flush=True)


if __name__=='__main__':
    if '--verifier' not in sys.argv:
        if CIBLE.exists():
            raise FileExistsError(CIBLE)
        construire()
    verifier(*programme())
