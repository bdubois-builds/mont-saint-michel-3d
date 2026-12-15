"""Sondes locales de la montée. Utiliser Python 3.11 avec bpy 4.5 LTS.

    python controle_sols.py Traverse-Pinacles.blend [Traverse-Passages.blend]

Sans deuxième fichier on reconstruit sur les seuls maillages de sol extraits.
Les mesures de collision concernent le revêtement dans deux emprises locales.
"""
import json
from pathlib import Path
import sys
import bpy
import bmesh
import numpy as np
from mathutils.bvhtree import BVHTree
import sols as s

AJOUTS=('Montée • grille du haut de la Grande Rue','Montée • retour du giron au jardin')
SOURCES=[s.MARCHES,'Pavés et marches • réseau public',s.RUE+'002',s.RUE+'005']+[s.PAVES+str(j)for j in range(3,12)]
ZONES={'jardin':(71.43,65.15,32.916),'fonte':(101.446,27.687,22.78)}

def charger(f,modifie=False):
    for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
    with bpy.data.libraries.load(str(f),link=False)as(d,e):
        e.objects=SOURCES+list(AJOUTS) if modifie else list(SOURCES)
    for o in e.objects:bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()

def sondes(noms):
    index={}
    for nom in noms:
        o=bpy.data.objects[nom]
        m=o.data
        v=s.carreau(m)
        assert np.allclose(np.array(o.matrix_world),np.eye(4))
        sel=np.zeros(len(v),bool)
        for point in ZONES.values():
            sel|=np.max(np.abs(v-point),axis=1)<1.4
        if not sel.any():continue
        vi=s.lire('vertex_index',m.loops)
        ls=s.lire('loop_start',m.polygons)
        lt=s.lire('loop_total',m.polygons)
        def extrait(groupe):
            contours=[vi[ls[i]:ls[i]+lt[i]]for i in groupe]
            ids=np.unique(np.concatenate(contours))
            faces=[np.searchsorted(ids,contour).tolist()for contour in contours]
            return BVHTree.FromPolygons(v[ids].tolist(),faces),faces
        index[nom]=extrait(np.flatnonzero(np.maximum.reduceat(sel[vi],ls)))[0]
        if nom==s.MARCHES:
            dessus=96768
            t,faces=extrait(range(dessus-5*lt[dessus],dessus+1))
            assert not any(i<j and not set(faces[i]).intersection(faces[j])for i,j in t.overlap(t))
    def sol(x,y,z):
        h=[]
        for tree in index.values():
            p=tree.ray_cast((x,y,z+.5),(0,0,-1),1.)[0]
            if p is not None:h.append(p.z)
        return max(h,default=None)
    return sol

def volume(nom):
    bm=bmesh.new()
    bm.from_mesh(bpy.data.objects[nom].data)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert all(p.calc_area()>1e-8 for p in bm.faces)
    v=bm.calc_volume(signed=True)
    assert v>0
    bm.free()
    return v

def mesurer(src,dst=None):
    # Le code de navigation du modèle lit la grille de marche dans scripts/bourg.npz.
    sys.path.insert(0,str(src.parent/'scripts'))
    import bourg_nav as nav
    charger(src)
    avant=sondes(SOURCES)
    if dst is None:s.appliquer()
    else:charger(dst,True)
    apres=sondes(SOURCES+list(AJOUTS))
    etat=dict(volumes_m3={k:volume(k)for k in AJOUTS})
    for nom,(x,y,z) in ZONES.items():
        ecarts=[]
        for u in np.arange(round((x-nav.x0)/nav.pas)-8,round((x-nav.x0)/nav.pas)+9):
            for v in np.arange(round((y-nav.y0)/nav.pas)-8,round((y-nav.y0)/nav.pas)+9):
                i,j=nav.x0+u*nav.pas,nav.y0+v*nav.pas
                h=avant(i,j,z)
                if h is None or not nav.sol(i,j,h):continue
                a=apres(i,j,z)
                assert a is not None
                ecarts.append(abs(a-h))
        assert max(ecarts)<(.001 if nom=='jardin'else .020)
        etat[nom]=dict(points_praticables=len(ecarts),ecart_max_m=max(ecarts))
    echantillons=[]
    for x in (71.26,71.53,71.75):
        point=(x,65.26,32.917)
        echantillons.append(dict(x=x,y=65.26,avant=avant(*point),apres=apres(*point)))
    etat['coupe']=echantillons
    assert echantillons[0]['apres']>echantillons[1]['apres']>echantillons[2]['apres']
    # Plaque de fond de la grille et chaussée tassée sous le châssis.
    xyz=s.carreau(bpy.data.objects[AJOUTS[0]].data)[8:12]
    x,y,z=ZONES['fonte']
    coeff=np.linalg.lstsq(np.c_[xyz[:,:2]-[x,y],np.ones(4)],xyz[:,2],rcond=None)[0]
    base=sondes(SOURCES)
    q=np.linspace(-.222,.222,128)
    pts=(q[:,None,None]*[.951,.309]+q[None,:,None]*[-.309,.951]).reshape(-1,2)
    dessus=np.c_[pts,np.ones(len(pts))]@coeff
    dessous=np.array([base(x+a,y+b,z)for a,b in pts])
    assert (dessus>dessous).all()
    etat['lit_grille']=dict(rayons=len(pts),marge_min_m=float(min(dessus-dessous)))
    return etat

if __name__=='__main__':
    print(json.dumps(mesurer(*(Path(p).resolve() for p in sys.argv[1:])),ensure_ascii=False,indent=2))
