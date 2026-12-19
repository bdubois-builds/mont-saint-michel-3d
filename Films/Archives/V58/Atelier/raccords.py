"""Contrôler sur les deux scènes enregistrées la géométrie brute des joints, des abouts et de la rive."""
import json, hashlib, bpy, numpy as np
from pathlib import Path as P
ICI=P(__file__).resolve().parent
def lire(f):return json.loads(f.read_text(encoding='utf-8'))
def pts(n):
    o=bpy.context.scene.objects[n]
    v=np.empty(len(o.data.vertices)*3,dtype='f')
    o.data.vertices.foreach_get('co',v)
    A=np.array(o.matrix_world)
    return v.reshape(-1,3)@A[:3,:3].T + A[:3,3]
def verif(v):
    name='Mont-'+v+'.blend'
    p=P('Atlas' if v=='V57' else 'Accords','Scenes',name)
    sha=lire(ICI/'index.json')[name][0] if v=='V57' else lire(P('Controle/chantier.json'))['sha256']
    with p.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha
    bpy.ops.wm.open_mainfile(filepath=str(p.resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    s.frame_set(398)
    d={'sha256':sha,'objets':len(s.objects),'images':len(bpy.data.images),'materiaux':len(bpy.data.materials)}
    # Le bord de chaque chaperon se compose de deux sections de huit sommets homologues.
    r=pts('Sud • Chaperons à coupe commune').reshape(-1,2,8,3)
    gap=np.linalg.norm(r[:-1,1]-r[1:,0],axis=-1).max(axis=1)
    d['J07']={'axes_xyz_m':np.round(r.mean(2),5).tolist(),'joints_communs':np.flatnonzero(gap<.0002).tolist(),
              'ecart_max_mm':round(float(gap[gap<.0002].max()*1000),5),
              'changements_de_troncon':np.flatnonzero(gap>=.0002).tolist()}
    # Intervalles projetés sur la droite joignant les deux bouts des murs.
    a,b=lire(ICI/'axes.json')
    orig=np.array(a[-1][:2])
    V=np.array(b[0][:2])-orig
    L=np.linalg.norm(V);V/=L
    X=pts('V29 • Parement • mur de la Grande Rue')
    Y=pts('V29 • Parement • coude et jardin')
    t=(X[:,:2]-orig)@V;u=(Y[:,:2]-orig)@V
    d['J02']={'axe_m':round(L,5),'intervalle_projete_m':round(float(u.min()-t.max()),5),
              'extremites_xyz_m':np.round([X[t.argmax()],Y[u.argmin()]],5).tolist()}
    if v=='V58':
        assert u.min()-t.max()>1.12
        # Le sommet 6 de chaque section correspond à la ligne de plus grande profondeur.
        q=pts('V58 • Ronde • fil d’eau en granite creusé').reshape(-1,2,11,3)
        dep=q[:, :, [2,10],2].mean(axis=2)-q[:,:,6,2]
        width=np.linalg.norm(q[:,:,2,:2]-q[:,:,10,:2],axis=2)
        d['E04']={'profils':int(dep.size),'profondeur_min_max_mm':np.round(np.array([dep.min(),dep.max()])*1000,3).tolist(),
                  'largeur_min_max_mm':np.round(np.array([width.min(),width.max()])*1000,3).tolist()}
        assert dep.size==36 and np.abs(dep-.021).max()<.00008
    print(v,d['J02'],d.get('E04'),flush=True)
    return d
if __name__=='__main__':
    d={v:verif(v)for v in ['V57','V58']}
    assert d['V57']['J07']['joints_communs']==d['V58']['J07']['joints_communs']
    print(len(d['V58']['J07']['joints_communs']),'jonctions préservées',flush=True)
    with P('Controle/Raccords.json').open('x',encoding='utf-8')as f:json.dump(d,f,indent=1,ensure_ascii=False)

