"""Variante des caméras du projet Traverse. Python 3 avec bpy 4.5 et NumPy.

python adoucissement.py Cameras-des-deux-films.blend dossier_de_sortie
L'original reste intact. La bibliothèque et les poses relues sont indépendantes.
"""
from pathlib import Path
import hashlib
import json
import sys
import tempfile

import bpy
import numpy as np

from extraire_plans import extraire
from transitions import corriger, controle
from verifier_mouvement import angle, mesurer

ORIGINAL='f99d379c9ec5a4d3c4df3b7dc5296c4b4a36ae7d41e3cd8df5218bfc7e8562d3'
TITRE='Vol sacré'
NOTE="""
Variante de tournage • Raccords continus
Trois transitions de Vol sacré ont été retravaillées. L’orbite se termine au même
endroit et sur le même axe. L’entrée dans l’auberge conserve le tracé de la rue.
Dans la nef, le changement de hauteur est réparti autour de la transition.
Les marqueurs et les durées sont conservés. Les trois coupes franches et le film
Sous le chœur sont intacts. La scène conserve les identifiants des sources
initiales. Pour obtenir ces mouvements, utiliser les actions de cette bibliothèque
ou les poses relues, car drone.py seul restitue les mouvements d’origine.
"""

def courbes(id_data):
    anim=id_data.animation_data
    piste=anim.action.layers[0].strips[0].channelbag(anim.action_slot)
    return {(fc.data_path,fc.array_index):fc for fc in piste.fcurves}

def valeur(fc, frame):
    i=frame-int(fc.keyframe_points[0].co.x)
    if i < 0 or i >= len(fc.keyframe_points) or fc.keyframe_points[i].co.x!=frame:
        raise ValueError((fc.data_path,frame))
    return fc.keyframe_points[i]

def appliquer(modifie, images):
    scene=bpy.data.scenes[TITRE]
    expo=courbes(scene)['view_settings.exposure',0]
    for obj in scene.objects:
        poses=modifie[obj.name[:4]]
        objet=courbes(obj)
        camera=courbes(obj.data)
        if not any(p['image'] in images for p in poses):
            continue
        for p in poses:
            frame=p['image']
            if frame not in images:
                continue
            for i,x in enumerate(p['eye']):
                valeur(objet['location',i],frame).co.y=float(x)
            pts=[valeur(objet['rotation_quaternion',i],frame) for i in range(4)]
            q=np.array(p['rotation'])
            if q @ [pt.co.y for pt in pts] < 0:
                q=-q
            for pt,x in zip(pts,q):
                pt.co.y=float(x)
            valeur(camera['lens',0],frame).co.y=float(p['lens'])
            valeur(objet['["Exposition du plan (IL)"]',0],frame).co.y=float(p['expo'])
            valeur(expo,frame).co.y=float(p['expo'])
        for fc in [*objet.values(),*camera.values()]:
            fc.update()
    expo.update()
    scene['Variante de tournage']='Raccords 337, 697 et 1273'
    scene['Bibliothèque initiale (SHA-256)']=ORIGINAL
    bpy.data.texts['Lire les caméras.txt'].from_string(bpy.data.texts['Lire les caméras.txt'].as_string()+NOTE)
    bpy.context.window.scene=scene
    for s in bpy.data.scenes:
        s.frame_set(s.frame_start)

def tableau(rows):
    return np.array([p['eye']+p['rotation']+[p['lens'],p['expo']] for p in rows])

def controle_trajet(a,b):
    # Mesurer la distance minimale à la polyligne native et l'avancement.
    delta=np.diff(a,axis=0)
    longueurs=np.linalg.norm(delta,axis=1)
    t=np.sum((b[:,None,:]-a[:-1])*delta,axis=2)/np.maximum(longueurs**2,1e-15)
    t=np.clip(t,0,1)
    projection=a[:-1]+t[:,:,None]*delta
    erreur=np.linalg.norm(b[:,None,:]-projection,axis=2)
    index=erreur.argmin(axis=1)
    s=np.r_[0,np.cumsum(longueurs)][index]+t[np.arange(len(b)),index]*longueurs[index]
    assert np.diff(s).min()>-1e-4
    return dict(distance_max_rail_initial_m=round(float(erreur.min(axis=1).max()),6),
                recul_sur_rail=False)

def verifier(original,modifie,lu,images,rapport):
    assert original.keys()==lu.keys()
    n=0
    delta=[]
    for nom,poses in original.items():
        assert len(poses)==len(lu[nom])
        for a,b,c in zip(poses,modifie[nom],lu[nom]):
            if nom.startswith('SC') or a['image'] not in images:
                assert a==c, (nom,a,c)
                n+=1
            else:
                for key in a.keys()-{'eye','rotation','lens','expo'}:
                    assert a[key]==c[key],(key,a,c)
            delta.append([np.linalg.norm(np.subtract(b['eye'],c['eye'])),angle(b['rotation'],c['rotation']),
                          abs(b['lens']-c['lens']),abs(b['expo']-c['expo'])])
    erreurs=np.max(delta,axis=0)
    assert np.all(erreurs < [1e-4,1e-3,1e-5,1e-5]),erreurs
    assert n==3456-len(images)
    mesurer(lu)
    for k in [1,3,6]:
        def bloc(d):
            return tableau(d[f'VM{k:02d}'][-32:]+d[f'VM{k+1:02d}'][:32])
        x,y=bloc(original),bloc(lu)
        r=rapport[str(lu[f'VM{k+1:02d}'][0]['image'])]
        r['apres']=controle(y,32)
        r.update(controle_trajet(x[:,:3],y[:,:3]))
    scene=bpy.data.scenes[TITRE]
    bpy.context.window.scene=scene
    dg=bpy.context.evaluated_depsgraph_get()
    sous_images=[]
    for frame in sorted(images):
        scene.frame_set(frame)
        obj=scene.camera
        centre=np.array(obj.evaluated_get(dg).matrix_world.to_quaternion())
        for t in [-.5, .5]:
            position=frame+t*scene.render.motion_blur_shutter
            scene.frame_set(int(position),subframe=position%1)
            q=obj.evaluated_get(dg).matrix_world.to_quaternion()
            sous_images.append(float(angle(centre,list(q))))
    assert np.isfinite(sous_images).all() and max(sous_images)<1.
    return dict(images_relues=len(delta),images_hors_plage_identiques=n,
        sous_images_controlees=len(sous_images),angle_obturateur_max_deg=round(max(sous_images),6),
        erreurs_max_relecture=dict(zip(['position_m','rotation_deg','focale_mm','exposition_IL'],erreurs.tolist())),
        transitions=rapport)

def main(source,dossier):
    if source.stat().st_size>5_000_000 or hashlib.sha256(source.read_bytes()).hexdigest()!=ORIGINAL:
        raise ValueError('Utiliser la bibliothèque initiale de production.')
    sortie=dossier/'Cameras-Raccords.blend'
    if sortie.exists():
        raise FileExistsError(sortie)
    dossier.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory() as temp:
        extraire(source,Path(temp))
        original=json.loads((Path(temp)/'poses-films.json').read_text())
    modifie,rapport=corriger(original)
    images={i for r in rapport.values() for i in range(r['plage'][0],r['plage'][1]+1)}
    appliquer(modifie,images)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(sortie.resolve()),compress=True,copy=True)
    extraire(sortie,dossier)
    lu=json.loads((dossier/'poses-films.json').read_text())
    resultats=verifier(original,modifie,lu,images,rapport)
    resultats['source_sha256']=ORIGINAL
    resultats['sortie_sha256']=hashlib.sha256(sortie.read_bytes()).hexdigest()
    resultats['blender']=bpy.app.version_string
    (dossier/'verification-raccords.json').write_text(json.dumps(resultats,indent=2,ensure_ascii=False)+'\n')
    print('Relecture terminée',sortie)

if __name__=='__main__':
    main(*map(Path,sys.argv[-2:]))
