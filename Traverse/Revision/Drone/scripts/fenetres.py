"""Contrôle en mémoire sur 9 objets du modèle Traverse. Aucun rendu ni sauvegarde."""
from pathlib import Path
import sys
import json
import gc
import bpy
from collections import Counter
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import lancette as l

NORD='Mur nord • réfectoire'
SUD='Mur sud et chaire • réfectoire'
OUEST='Porte du cloître'
LOGIS='Merveille • logis et contreforts à l’est'
FACE='Merveille • réfectoire et salle des Hôtes'
PIGNON='Pignon du réfectoire • oculus, tourelle et cheminées'
DESC='Descente • murs, lumière et ferronneries'
OBJETS=[l.RELEVE,l.MUR,NORD,SUD,OUEST,LOGIS,FACE,PIGNON,DESC]
MURS={l.MUR:('Est',0,1,.01),NORD:('Nord',1,1,.04),SUD:('Sud',1,-1,.04),OUEST:('Ouest',0,-1,.04)}

def charger(path):
    sc=bpy.context.scene
    sc.render.threads_mode='FIXED'
    sc.render.threads=1
    with bpy.data.libraries.load(str(path)) as (source,dest):
        dest.objects=OBJETS[:]
    for o in dest.objects:
        assert o
        while o:
            if o.name not in sc.objects:sc.collection.objects.link(o)
            o=o.parent
    sc.frame_set(398)
    bpy.context.view_layer.update()
    return sc

def donnees(sc,nom):
    o=sc.objects[nom].evaluated_get(bpy.context.evaluated_depsgraph_get())
    p,_=l._points(o,sc.objects[l.MUR])
    t=l._triangles(o.data)
    mat=l._lire(o.data.loop_triangles,'material_index',1,'i4').ravel()
    noms=[m.name for m in o.data.materials]
    vitrages=[i for i,m in enumerate(noms) if 'grisaille' in m.lower()]
    baies=[(f.index,p[list(f.vertices)]) for f in o.data.polygons if f.material_index in vitrages]
    return p,t,mat,noms,vitrages,baies

def grille(points,axe,pas):
    # Échantillons à l'intérieur du polygone original, cintre compris.
    x,z=points[:,1-axe],points[:,2]
    u,v=np.meshgrid(np.arange(x.min()+pas/2,x.max(),pas),np.arange(z.min()+pas/2,z.max(),pas))
    masque=np.zeros_like(u,bool)
    for i in range(len(x)):
        if abs(z[i]-z[i-1])>1e-8:
            masque ^= ((z[i]>v)!=(z[i-1]>v)) & (u<x[i]+(x[i-1]-x[i])*(v-z[i])/(z[i-1]-z[i]))
    q=np.zeros((int(masque.sum()),3))
    q[:,axe]=points[:,axe].mean()
    q[:,1-axe],q[:,2]=u[masque],v[masque]
    return q

def construire(blocs):
    # Table des premiers impacts, indices des triangles dans le maillage évalué.
    noms=[]; pos=[]; tri=[]; local=[]; offset=0
    for nom,(p,t,mat,libelles,verre,baies) in blocs.items():
        pos.append(p)
        tri.append(t+offset)
        local.append(np.arange(len(t),dtype=np.int32))
        noms.append(np.full(len(t),OBJETS.index(nom),np.int8))
        offset+=len(p)
    tree=BVHTree.FromPolygons(np.concatenate(pos),np.concatenate(tri),all_triangles=True)
    return tree,np.concatenate(noms),np.concatenate(local)

def controle(mur,blocs,arbre):
    nom,axe,sens,pas=MURS[mur]
    p,t,mat,noms,vitrages,baies=blocs[mur]
    hote=BVHTree.FromPolygons(p,t,all_triangles=True)
    vitre=np.isin(mat,vitrages)
    interieur=Vector(np.eye(3)[axe]*sens)
    exterieur=-interieur
    tree,objects,indices=arbre
    fenetres=[]
    distance=1.48
    for index,points in baies:
        q=grille(points,axe,pas)
        cote_a=Counter()
        cote_b=Counter()
        mat_a,mat_b=Counter(),Counter()
        profondeurs=[]
        avancees=[]
        for v in q:
            a=Vector(v)-interieur*distance
            i=hote.ray_cast(a,interieur,distance+.0005)[2]
            if i is None or not vitre[i]:
                continue
            b=Vector(v)+interieur*distance
            for c,o,r in ((cote_a,a,interieur),(cote_b,b,exterieur)):
                pt,_,k,d=tree.ray_cast(o,r,distance+.0005)
                if k is None:
                    c['sans impact']+=1
                    continue
                bloc=OBJETS[objects[k]]
                materiau=blocs[bloc][3][blocs[bloc][2][indices[k]]]
                (mat_a if c is cote_a else mat_b)[materiau]+=1
                if bloc==mur and vitre[indices[k]]:bloc='verre'
                c[bloc]+=1
                if c is cote_a and bloc!='verre':avancees.append(distance-d)
                if c is cote_b and bloc==l.RELEVE:profondeurs.append(distance-d)
        fenetres.append(dict(mur=nom,face=index,centre_boite_locale=np.round((points.min(axis=0)+points.max(axis=0))*.5,4).tolist(),pas_m=pas,
                              probes_polygone=len(q),probes_hors_cadre=sum(cote_a.values()),
                              interieur=dict(cote_a),exterieur=dict(cote_b),
                              materiaux_interieur=dict(mat_a),materiaux_exterieur=dict(mat_b),
                              intrusion_max_m=round(max(avancees,default=0.),6),
                              distance_releve_exterieur_min_m=round(min(profondeurs),6) if profondeurs else None))
    return fenetres

def pixels(sc,blocs,arbre,dossier):
    tree,objects,indices=arbre
    mur=sc.objects[l.MUR]
    ret={}
    for numero,x,y,w,h in [(44,190,250,276,416),(45,232,166,416,312)]:
        p=json.loads((dossier/'prises.json').read_text())[f'P{numero:03d}']
        f=np.array(p['target'])-p['eye']
        f/=np.linalg.norm(f)
        r=np.cross(f,[0,0,1]);r/=np.linalg.norm(r)
        u=np.cross(r,f)
        a=np.radians(p['roll'])
        r,u=r*np.cos(a)+u*np.sin(a),u*np.cos(a)-r*np.sin(a)
        d=f+2*np.tan(np.radians(p['fov']/2))/w*((x+.5-w/2)*r+(h/2-y-.5)*u)
        inv=mur.matrix_world.inverted()
        origine=inv@Vector(p['eye'])
        rayon=inv.to_3x3()@Vector(d)
        impact,_,i,dist=tree.ray_cast(origine,rayon)
        bloc=OBJETS[objects[i]]
        t=int(indices[i])
        _,_,mat,noms,_,_=blocs[bloc]
        ret[f'{numero:03d}']=dict(pixel=[x,y],resolution=[w,h],objet=bloc,triangle=t,matiere=noms[mat[t]],
                                  xyz_monde=list(mur.matrix_world@impact),distance_m=dist,
                                  avance_sur_plan_verre_m=51.829-impact.x)
    return ret

def mesure(sc,blocs,dossier):
    arbre=construire(blocs)
    fenetres=[]
    for mur in MURS:
        f=controle(mur,blocs,arbre)
        fenetres.extend(f)
        print(mur,len(f),sum(x['probes_hors_cadre'] for x in f),
              'int',sum((Counter(x['interieur']) for x in f),Counter()),
              'ext',sum((Counter(x['exterieur']) for x in f),Counter()))
    pix=pixels(sc,blocs,arbre,dossier)
    print(pix)
    return dict(pixels=pix,fenetres=fenetres)
