"""Baie • boutique et mobilier. Intervention locale sur les affectations et les UV.

Les encadrements de la boutique ont reçu le matériau d'indice zéro sur les
chanfreins créés par bevel. Les 22 petits accessoires importés ont des UV
quantifiés. Aucun déplacement des sommets ni modification des textures.
"""
import bpy
import bmesh
import numpy as np
from collections import Counter

CADRES=['Enseigne • 0']+['Affiche • '+str(i) for i in range(4)]+[
    'Étiquette • '+str(i) for i in (0,1,2,4,5)]
ACCESSOIRES=['Mesh_0.%03d'%i for i in (3,4,6,7,8,11,15,16,31,32,41,49,50,51,52,60,63,64,71,80,81,92)]

def lire(seq,cle,n=1,t='i4'):
    valeurs=np.empty((len(seq),n),dtype=t)
    seq.foreach_get(cle,valeurs.ravel())
    return valeurs if n>1 else valeurs[:,0]

def couche(me):
    return next(l for l in me.uv_layers if l.active_render)

def cadres(me):
    """Chaque barre du cadre conserve les six faces de départ de sa matière."""
    assert me.materials[0].name=='Baie • cartes'
    bm=bmesh.new()
    bm.from_mesh(me)
    try:
        reste=set(bm.faces)
        affectations={}
        garde=[]
        while reste:
            attente=[reste.pop()]
            lot=[]
            while attente:
                f=attente.pop()
                lot.append(f)
                for e in f.edges:
                    for voisine in e.link_faces:
                        if voisine in reste:
                            reste.remove(voisine)
                            attente.append(voisine)
            mat={f.material_index for f in lot if f.material_index}
            assert len(lot)==50 and len(mat)==1
            i=mat.pop()
            assert me.materials[i].name in {'Baie • or','Baie • papier','Baie • chêne','Baie • noyer'}
            face=None
            if me.materials[i].name=='Baie • papier':
                face=max(lot,key=lambda f:f.calc_area() if f.normal.y<-.999 else 0.)
                assert face.material_index==0 and face.calc_area()>.008
                garde.append(face.index)
            for f in lot:
                if f!=face and f.material_index==0:
                    affectations[f.index]=i
    finally:
        bm.free()
    assert len(garde)==1
    uv=couche(me)
    p=me.polygons[garde[0]]
    points=np.asarray([uv.data[j].uv[:] for j in p.loop_indices])
    assert np.ptp(points,axis=0).min()>.06
    for j,i in affectations.items():
        me.polygons[j].material_index=i
    me.update()
    assert [f.index for f in me.polygons if not f.material_index]==garde
    return dict(recto=garde[0],faces=len(affectations),
                matieres=dict(Counter(me.materials[i].name for i in affectations.values())))

def determinant(tri):
    a,b,c=tri.transpose((1,0,2))
    return (b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0])

def mobilier(me):
    """Reprendre les triangles aplatis sur l'atlas 1K ou 512.

    Chaque coin UV reste solidaire de ses voisins. Les déplacements restent
    sous un quart de texel 1K. Choisir la normale au côté opposé qui rétablit
    une largeur positive en évitant les changements de sens sur les voisins.
    """
    assert len(me.materials)==1 and me.materials[0].name.startswith('tripo_material_')
    assert np.all(lire(me.polygons,'loop_total')==3)
    calque=couche(me)
    origine=lire(calque.data,'uv',2,'f4').reshape(-1,3,2)
    t=origine.astype('f8')*1024
    ids=lire(me.loops,'vertex_index').reshape(-1,3)
    a0=determinant(t)
    seuil=2.e-11*1024**2
    # Les atlas sont de sens positif à plus de 99 % sur chaque objet.
    assert (a0>0).mean()>.99
    plats=np.where(np.abs(a0)<seuil)[0]
    valides=np.abs(a0)>=seuil
    deplaces={}
    for i in plats:
        if determinant(t[i:i+1])[0]>.001:
            continue
        candidats=[]
        for j,v in enumerate(ids[i]):
            if int(v) in deplaces:continue
            c,b=t[i,(j+2)%3],t[i,(j+1)%3]
            d=b-c
            norme=np.linalg.norm(d)
            if norme<.00001:continue
            gradient=np.array([d[1],-d[0]])/norme
            faces,coins=np.where(ids==v)
            assert np.all(t[faces,coins]==t[i,j])
            bons=valides[faces]
            for k in range(9):
                delta=.237*(.5**k)*gradient
                q=t[i,j]+delta
                if np.min(q)<0 or np.max(q)>1024:continue
                essai=t[faces].copy()
                essai[np.arange(len(faces)),coins]=q
                det=determinant(essai)
                # Une variation de 22 % maximum sur les aires des voisins
                # et aucun triangle retourné ni nouvelle couture.
                if np.any(np.abs(det[bons]/a0[faces[bons]]-1)>.22):continue
                if np.any(det[~bons]<-1.e-8):continue
                score=np.min([norme,4.])*(.5**k)/len(faces)
                candidats.append((score,int(v),faces,coins,q))
                break
        assert candidats,(me.name,int(i))
        _,v,faces,coins,q=max(candidats,key=lambda x:x[0])
        t[faces,coins]=q
        deplaces[v]=list(q/1024)
    final=(t/1024).astype('f4')
    a1=determinant(final.astype('f8')*1024)
    assert np.all(a1[plats]>seuil)
    assert np.all(np.abs(a1[valides]/a0[valides]-1)<.223)
    maximum=np.linalg.norm((final-origine)*1024,axis=2).max()
    assert maximum<.24
    calque.data.foreach_set('uv',final.ravel())
    me.update()
    return dict(dep_max_px_1k=float(maximum),triangles=plats.tolist(),
                au_dessus_du_seuil_geometrique=int(np.sum(lire(me.polygons,'area',1,'f4')[plats]>1.e-7)),
                sommets_uv=len(deplaces),coins_uv=int(np.any(final!=origine,axis=2).sum()))

def appliquer():
    return dict(boutique={n:cadres(bpy.data.meshes[n]) for n in CADRES},
                mobilier={n:mobilier(bpy.data.meshes[n]) for n in ACCESSOIRES})
