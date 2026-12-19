"""Contre-épreuve indépendante des rayons verticaux, aux mêmes stations.
Trois traversées horizontales de 60 cm par station. Un segment longitudinal
à hauteur de taille entre stations consécutives du même axe, jamais entre voies.
"""
import sys, time
from collections import Counter
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
from reseau import axe, objets, itineraires, enregistrer, points_contigus

HAUTEURS=(.50,1.05,1.65)

def faisceau(voies):
    pts=np.vstack([axe(r) for r in voies])
    n=len(pts)
    # Axes en altitude théorique. Les trois hauteurs sont mesurées depuis
    # la ligne éditée, sans se rehausser sur un obstacle éventuel.
    origine=pts[:,2,None,:]+np.array([[[0,0,h] for h in HAUTEURS]])
    fin=pts[:,1,None,:]+np.array([[[0,0,h] for h in HAUTEURS]])
    u=np.arange(n-1)
    u=np.delete(u,np.cumsum([r['stations']for r in voies])[:-1]-1)
    debut=np.vstack((origine.reshape(-1,3),pts[u,0]+[0,0,HAUTEURS[1]]))
    arrivee=np.vstack((fin.reshape(-1,3),pts[u+1,0]+[0,0,HAUTEURS[1]]))
    return pts[:,0],debut,arrivee,u

def collisions(s,a,b):
    dg=bpy.context.evaluated_depsgraph_get()
    centres=(a+b)*.5
    index=cKDTree(centres)
    demi=np.abs(b-a)*.5
    marge=demi.max(0)+.0001
    contacts={}
    nb=0
    for o,m,nom in objets(s):
        ev=o.evaluated_get(dg)
        if o.type=='MESH' and not len(ev.data.polygons):continue
        M=np.asarray(m)
        box=np.asarray(ev.bound_box)@M[:3,:3].T+M[:3,3]
        mini=box.min(0)
        maxi=box.max(0)
        liste=index.query_ball_point((mini+maxi)*.5,np.linalg.norm((maxi-mini)*.5+marge))
        if not liste:continue
        i=np.asarray(liste)
        c=centres[i]
        x=demi[i]+.0001
        i=i[np.all((c+x>=mini)&(c-x<=maxi),axis=1)]
        if not len(i):continue
        inv=np.array(m.inverted_safe())
        orig=a[i]@inv[:3,:3].T+inv[:3,3]
        direction=(b[i]-a[i])@inv[:3,:3].T
        taille=np.linalg.norm(direction,axis=1)
        direction/=np.maximum(taille[:,None],1.e-9)
        arbre=BVHTree.FromObject(o,dg)
        nb+=1
        for j,q,d,l in zip(i,orig,direction,taille):
            if l<1.e-7:continue
            h,_,_,dist=arbre.ray_cast(Vector(q),Vector(d),float(l))
            if h is not None:
                contacts.setdefault(int(j),[]).append((nom,dist/l))
        del arbre
    return contacts,nb

def genre(nom):
    n=nom.lower()
    if any(k in n for k in ('feuillu','arbre','lierre','fougère','buisson','haie','arbuste','rosier','feuillage','hortensia')):
        return 'vegetation'
    if any(k in n for k in ('pupitre','signalétique','porte-menu','pot-fleurs','potée','corbeille','banc ','lanterne','enseigne')):
        return 'mobilier'
    if any(k in n for k in ('muret','parapet','garde-corps','mur ','murs ','courtine','soutèn','rambarde','couvertine','joue','crénelage')):
        return 'mur_ou_garde_corps'
    return 'autre'

def relever(s,etape):
    t=time.time()
    bpy.context.view_layer.update()
    voies,licence=itineraires(s)
    xyz,a,b,u=faisceau(voies)
    contacts,n=collisions(s,a,b)
    ntrans=len(xyz)*len(HAUTEURS)
    # Une entrée par objet et par suite de stations touchées. Les catégories
    # servent à trier le contrôle visuel et n’identifient pas la fonction du bâti.
    limites=np.cumsum([0]+[r['stations']for r in voies])
    lots={}
    for j,rencontres in contacts.items():
        axe_long=j>=ntrans
        rang=int(u[j-ntrans]) if axe_long else j//len(HAUTEURS)
        voie=int(np.searchsorted(limites,rang,side='right'))-1
        station=rang-int(limites[voie])
        mode='longitudinal' if axe_long else 'transversal'
        hauteur=HAUTEURS[1 if axe_long else j%len(HAUTEURS)]
        for nom,tau in rencontres:
            pt=(a[j]+tau*(b[j]-a[j])).round(4).tolist()
            lots.setdefault((voie,nom),[]).append((station,mode,hauteur,pt))
    groupes=[]
    for (i,nom),hits in sorted(lots.items()):
        r=voies[i]
        masque=np.zeros(r['stations'],bool)
        masque[[q[0] for q in hits]]=True
        for d,f in points_contigus(masque):
            valeurs=sorted(p for p in hits if d<=p[0]<=f)
            groupes.append(dict(id=r['id'],nom=r['nom'],objet=nom,classe=genre(nom),debut=d,fin=f,
                hauteurs=sorted(set(p[2]for p in valeurs)),modes=sorted(set(p[1]for p in valeurs)),contacts=valeurs))
    bilan=dict(voies=len(voies),stations=len(xyz),transversales=ntrans,longitudinales=len(u),
        sondages=len(a),objets=n,rayons_avec_contact=len(contacts),groupes=len(groupes),
        voies_avec_contact=len(set(q['id']for q in groupes)),classes=dict(Counter(q['classe']for q in groupes)))
    enregistrer('laterales-'+etape,dict(bilan=bilan,groupes=groupes,licence=licence,
        format_contact=['station','mode','hauteur_par_rapport_au_trace_m','point_xyz'],
        methode='Rayons transversaux de droite à gauche entre −30 et +30 cm, à 0,50, 1,05 et 1,65 m au-dessus de la cote du tracé. Chaque intervalle est aussi testé longitudinalement sur son axe à 1,05 m au-dessus des deux extrémités. Les contacts incluent végétation et mobilier. Les classes sont indicatives et établies sur les noms des objets. Les rencontres ne signifient pas toutes un blocage et ne se cumulent pas avec les alertes du contrôle vertical. Il ne s’agit pas d’un balayage volumique continu.'))
    print('Latérales',etape,bilan,round(time.time()-t,1),flush=True)
    return bilan

if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=str(Path(sys.argv[1]).resolve()),use_scripts=False,load_ui=False)
    assert not any(l.is_missing for l in bpy.data.libraries)
    relever(bpy.context.scene,sys.argv[2])
    print('FIN',flush=True)
