"""Contrôle de la marche V63 sur la scène liée, sans rendu ni modification.

Depuis la racine V63 sous bpy 4.5, exécuter python Atelier/controle.py.
Les images sont numérotées de 1 à N dans chaque plan. Le franchissement
d'une face entre les images i et i+1 est signalé sur l'image d'arrivée.
"""
import hashlib
import json
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from reseau import enregistrer, objets, points_contigus


APPUI, RECUL, GARDE = 3., .50, .12
BAS, HAUT = 1.30, 1.90
FOV = 86.
# Indices des segments par pose
SOL, MARCHE, TRAVERS, AXE, VERTICAL, CADRE = range(6)
CASES = ('HG','HC','HD','MG','centre','MD','BG','BC','BD')


def faisceau(plans):
    """Rayons au centre de neuf cellules du cadre. Recul mesuré sur l'axe optique."""
    if not plans or len({p['id'] for p in plans}) != len(plans):
        raise ValueError("Liste des plans vide ou identifiants en double")
    for p in plans:
        if not p['poses'] or p['images'] != len(p['poses']):
            raise ValueError(p['id'])
    poses = np.vstack([np.asarray(p['poses'], float) for p in plans])
    if poses.shape[1] != 5 or not np.isfinite(poses).all():
        raise ValueError("Poses invalides")
    yeux = poses[:,:3]
    az, inc = np.deg2rad(poses[:,3:]).T
    horizontal = np.column_stack((np.cos(az), np.sin(az), np.zeros(len(az))))
    droite = np.column_stack((np.sin(az), -np.cos(az), np.zeros(len(az))))
    z = np.array([0.,0.,1.])
    avant = np.cos(inc[:,None])*horizontal + np.sin(inc[:,None])*z
    haut = np.cross(droite, avant)
    a = np.repeat(yeux[:,None,:], CADRE+len(CASES), axis=1)
    b = a.copy()
    b[:,SOL] -= APPUI*z
    a[1:,MARCHE] = yeux[:-1]
    limites = np.cumsum([0]+[p['images'] for p in plans])
    # Pas de segment à la coupe, même si les deux plans sont très proches.
    a[limites[:-1],MARCHE] = yeux[limites[:-1]]
    for j,u in ((TRAVERS,droite), (AXE,horizontal), (VERTICAL,z)):
        a[:,j] -= GARDE*u
        b[:,j] += GARDE*u
    pas = np.tan(np.deg2rad(FOV/2))*2/3
    for j,(x,y) in enumerate(( (x,y) for y in (1,0,-1) for x in (-1,0,1) )):
        b[:,CADRE+j] += RECUL*(avant + pas*(x*droite + y*9/16*haut))
    return a,b,limites


def sonder(scene,a,b):
    """Premier contact par rayon et normale verticale de l'appui, en repère monde."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    taux = np.full(a.shape[:2], np.inf)
    ident = np.full(taux.shape, -1, int)
    normales = np.zeros(len(a))
    noms = []
    # Rejet rapide par blocs de 16 poses puis par segment. Aucun lien géométrique
    # entre les poses du bloc. Un seul arbre d'objet est chargé à la fois.
    lo,hi = np.minimum(a,b),np.maximum(a,b)
    blocs = np.arange(0,len(a),16)
    mini = np.minimum.reduceat(lo.min(axis=1),blocs,axis=0)
    maxi = np.maximum.reduceat(hi.max(axis=1),blocs,axis=0)
    for o,m,nom in objets(scene):
        ev = o.evaluated_get(dg)
        if o.type=='MESH' and not len(ev.data.polygons):
            continue
        M = np.asarray(m)
        box = np.asarray(ev.bound_box)@M[:3,:3].T + M[:3,3]
        bas,haut = box.min(0)-.0001,box.max(0)+.0001
        proches = np.all((maxi>=bas)&(mini<=haut),axis=1)
        if not proches.any():
            continue
        k = np.flatnonzero(np.repeat(proches,16)[:len(a)])
        i,j = np.nonzero(np.all((hi[k]>=bas)&(lo[k]<=haut),axis=2))
        if not len(i):
            continue
        i = k[i]
        inv = m.inverted_safe()
        nrm = inv.to_3x3().transposed()
        T = np.asarray(inv)
        orig = a[i,j]@T[:3,:3].T + T[:3,3]
        ray = (b[i,j]-a[i,j])@T[:3,:3].T
        taille = np.linalg.norm(ray,axis=1)
        ray /= np.maximum(taille[:,None],1.e-9)
        arbre = BVHTree.FromObject(o,dg)
        no = len(noms)
        noms.append(nom)
        for r,c,q,d,l in zip(i,j,orig,ray,taille):
            if l < 1.e-7:
                continue
            h,n,_,distance = arbre.ray_cast(Vector(q),Vector(d),float(l))
            if h is not None and distance/l < taux[r,c]:
                taux[r,c] = distance/l
                ident[r,c] = no
                if c==SOL:
                    normales[r] = abs((nrm@n).normalized().z)
        del arbre
        if len(noms)%500==0:
            print('Objets sondés',len(noms),flush=True)
    return taux,ident,normales,noms


def resumer(p,a,b,taux,ident,normales,noms,groupes):
    hauteur = taux[:,SOL]*APPUI
    appui = np.isfinite(hauteur)
    vue = taux[:,CADRE:]
    touches = np.isfinite(vue).sum(axis=1)
    centre = np.isfinite(vue[:,4])
    tete = np.abs(taux[:,TRAVERS:CADRE]-.5)
    masques = dict(traversee=np.isfinite(taux[:,MARCHE]),
                   tete=np.isfinite(tete).any(axis=1),
                   cadre_bouche=touches>=5,
                   centre_proche=centre & (touches<5),
                   bord_proche=~centre & (touches>0) & (touches<5),
                   sans_appui=~appui,
                   oeil_bas=hauteur<BAS-1.e-5,
                   oeil_haut=appui & (hauteur>HAUT+1.e-5),
                   pente_forte=appui & (normales<.60))
    # Une seule image témoin par plage et par motif. Pour les vues, priorité
    # au cadre le plus couvert puis à la plus faible profondeur.
    for motif,masque in masques.items():
        for debut,fin in points_contigus(masque):
            plage = slice(debut,fin+1)
            g = dict(id=p['id'],type=motif,debut=debut+1,fin=fin+1)
            i,j = debut,SOL
            if motif=='traversee':
                j = MARCHE
            elif motif=='tete':
                r,c = np.unravel_index(tete[plage].argmin(),tete[plage].shape)
                i,j = debut+int(r),TRAVERS+int(c)
            elif motif in ('cadre_bouche','centre_proche','bord_proche'):
                score = 2*touches[plage]-vue[plage].min(axis=1)
                i = debut+int(score.argmax())
                c = 4 if centre[i] else int(vue[i].argmin())
                j = CADRE+c
                g.update(rayons=int(touches[i]),case=CASES[c],profondeur_m=round(float(RECUL*vue[i,c]),4))
            elif motif=='oeil_bas':
                i += int(hauteur[plage].argmin())
            elif motif=='oeil_haut':
                i += int(hauteur[plage].argmax())
            elif motif=='pente_forte':
                i += int(normales[plage].argmin())
                g['normale_z'] = round(float(normales[i]),4)
            g.update(image=i+1,oeil=a[i,SOL].round(4).tolist())
            if ident[i,j]>=0:
                point = a[i,j]+taux[i,j]*(b[i,j]-a[i,j])
                g.update(objet=noms[ident[i,j]],point=point.round(4).tolist(),
                         distance_m=round(float(np.linalg.norm(point-a[i,SOL])),4))
            groupes.append(g)
    h = {}
    if appui.any():
        h = dict(min_m=round(float(hauteur.min()),4),image_min=int(hauteur.argmin())+1,
                 mediane_m=round(float(np.median(hauteur[appui])),4),
                 max_m=round(float(hauteur[appui].max()),4),
                 image_max=int(np.where(appui,hauteur,-np.inf).argmax())+1)
    return dict(id=p['id'],images=len(a),hauteur=h,
                signalees=int(np.logical_or.reduce(list(masques.values())).sum()),
                alertes={k:int(m.sum()) for k,m in masques.items()})


def relever(scene,cameras):
    plans = cameras['plans']
    a,b,limites = faisceau(plans)
    taux,ident,normales,noms = sonder(scene,a,b)
    groupes,resultats = [],[]
    for p,debut,fin in zip(plans,limites,limites[1:]):
        s = slice(debut,fin)
        resultats.append(resumer(p,a[s],b[s],taux[s],ident[s],normales[s],noms,groupes))
    bilan = dict(plans=len(plans),images=len(a),objets=len(noms),intervalles=len(a)-len(plans),
                 groupes=len(groupes),signalees=sum(r['signalees'] for r in resultats),
                 alertes={k:sum(r['alertes'][k] for r in resultats) for k in resultats[0]['alertes']})
    return dict(bilan=bilan,fps=cameras['fps'],plans=resultats,groupes=groupes,
                methode=[
                    "Images locales dès 1, bornes incluses. L’image témoin décrit un seul contact de la plage. Les motifs peuvent se recouper.",
                    "Traversée entre deux yeux successifs du même plan, signalée à l’arrivée. Garde de la tête sur trois diamètres de 24 cm.",
                    "Cadre horizontal de 86° au format 16/9. Neuf rayons au centre des neuf cases, jusqu’à 50 cm de profondeur axiale. Cadre bouché dès cinq contacts. En deçà, distinction entre le centre et les bords.",
                    "Hauteur sur la première face rencontrée à la verticale dans les 3 m sous l’œil. Alertes hors de 1,30 à 1,90 m ou si la composante verticale absolue de la normale est inférieure à 0,60.",
                    "Maillages visibles évalués à l’image 1, végétation et vitrages inclus. Les sondes ne mesurent ni l’opacité ni le volume complet du marcheur."])


if __name__=='__main__':
    debut = time.time()
    source = Path('Controle/cameras.json').read_bytes()
    bpy.ops.wm.open_mainfile(filepath=str(Path('Village/Scenes/Voirie.blend').resolve()),
                             use_scripts=False,load_ui=False)
    if any(lib.is_missing for lib in bpy.data.libraries):
        raise RuntimeError("Bibliothèque liée manquante")
    scene = bpy.context.scene
    scene.frame_set(1)
    rapport = relever(scene,json.loads(source))
    rapport['cameras_sha256'] = hashlib.sha256(source).hexdigest()
    enregistrer('controle',rapport)
    print('FIN',rapport['bilan'],round(time.time()-debut,1),flush=True)
