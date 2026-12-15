"""Comparer les 32 maillages de détail, sur les données réellement enregistrées.
    python verifier_boutique.py Traverse-Passages.blend Traverse-Tournage.blend

Si les deux chemins coïncident, appliquer la correction en mémoire sur le
second extrait. N'ouvre aucune scène entière, n'écrit pas dans les .blend.
"""
import sys
import json
from pathlib import Path
import hashlib
import numpy as np
import bpy
import boutique as b


def extraire(fichier, intervention=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    noms=b.CADRES+b.ACCESSOIRES
    with bpy.data.libraries.load(str(fichier)) as (src,dst):
        assert set(noms)<=set(src.meshes)
        dst.meshes=noms[:]
    if intervention:
        b.appliquer()
    for m in dst.meshes:
        geom=hashlib.sha256()
        for champs in ((m.vertices,'co',3,'f4'),(m.loops,'vertex_index'),
                       (m.polygons,'loop_total'),(m.edges,'vertices',2)):
            geom.update(b.lire(*champs).tobytes())
        uv=b.lire(b.couche(m).data,'uv',2,'f4')
        mat=b.lire(m.polygons,'material_index')
        assert np.isfinite(uv).all()
        deb=b.lire(m.polygons,'loop_start')
        fin=deb+b.lire(m.polygons,'loop_total')-1
        suivant=np.arange(1,len(uv)+1)
        suivant[fin]=deb
        u,v=uv.T.astype('f8')
        det=np.add.reduceat(u*v[suivant]-v*u[suivant],deb)
        aire=b.lire(m.polygons,'area',1,'f4')
        plats=((np.abs(det)<2e-11)&(aire>1e-7)&(mat==0)).sum()
        if m.name in b.ACCESSOIRES:
            m.calc_tangents()
            assert np.isfinite(b.lire(m.loops,'tangent',3,'f4')).all()
            m.free_tangents()
        yield m.name,(geom.digest(),uv,mat,det,int(plats))


def comparer(source,copie):
    avant=dict(extraire(source))
    apres=extraire(copie,source==copie)
    n1=n2=rectos=faces=triangles=coins=0
    max_deplacement=max_variation=0.
    for nom,(geom,uv,mat,d,plats) in apres:
        g0,uv0,mat0,d0,plats0=avant.pop(nom)
        assert geom==g0,nom
        n1+=plats0
        n2+=plats
        if nom in b.CADRES:
            assert np.array_equal(uv0,uv)
            assert (mat==0).sum()==1 and mat0[mat==0][0]==0
            assert np.all(mat0[mat!=mat0]==0)
            faces+=int((mat0!=mat).sum())
            rectos+=1
        else:
            assert np.array_equal(mat0,mat)
            anciens=np.abs(d0)<2e-11
            assert np.all(d[anciens]>=2e-11)
            variation=np.abs(d[~anciens]/d0[~anciens]-1)
            max_variation=max(max_variation,float(variation.max()))
            distances=np.linalg.norm((uv-uv0)*1024,axis=1)
            max_deplacement=max(max_deplacement,float(distances.max()))
            triangles+=int(anciens.sum())
            coins+=int((distances>0).sum())
    assert not avant and (n1,n2,rectos,faces,triangles,coins)==(3109,0,10,3300,46,83)
    assert max_deplacement<.24 and max_variation<.223
    return dict(test_en_memoire=source==copie,UV_plats_sur_faces_texturees=[n1,n2],
                geometries_inchangees=32,rectos_inchanges=rectos,
                faces_reaffectees=faces,triangles_uv_repris=triangles,
                coins_uv_deplaces=coins,maximum_en_texels_1k=max_deplacement,
                variation_relative_max_des_aires_uv_voisines=max_variation)


if __name__=='__main__':
    print(json.dumps(comparer(*(Path(p).resolve() for p in sys.argv[1:])),indent=2))
