"""Projeter les vitrages sur quatre caméras dans les secteurs contrôlés, en lecture seule."""
import sys,json
from pathlib import Path
import bpy
from mathutils import Quaternion,Vector
from mathutils.bvhtree import BVHTree
import numpy as np
import fenetres

R=Path(__file__).resolve().parents[1]
D=R/'mesures'
NOMS=fenetres.OBJETS+['Réfectoire • lits des trumeaux et corniche sud',
       'Merveille • tourelle polygonale et clocheton','Bras nord • quatre lancettes et trois oculi',
       'Transept nord • parement et porte du chemin de ronde','Transept nord • remplage, boudins et descentes']
ZONES={'01-mer':(58,255,374,330),'24-lancettes':(0,80,768,316),
       '03-haut':(127,0,655,290),'19-est':(149,2,459,161)}
VERRE={'01-mer':'Réfectoire • grisaille • nord','24-lancettes':'Réfectoire • grisaille • nord',
       '03-haut':'Verre soufflé • grisaille romane • nord','19-est':'Réfectoire • grisaille • est'}
def projeter(fichier):
    s=bpy.context.scene
    with bpy.data.libraries.load(str(fichier))as(_,d):
        d.objects=list(NOMS)
    for obj in d.objects:
        assert obj
        while obj:
            if obj.name not in s.objects:s.collection.objects.link(obj)
            obj=obj.parent
    s.frame_set(398);bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    pos=[];faces=[];codes=[];index=[];nv=0
    cibles=list(dict.fromkeys(VERRE.values()))
    for n in NOMS:
        o=s.objects[n].evaluated_get(dg)
        m=o.data
        mat=np.array(o.matrix_world)
        p=fenetres.l._lire(m.vertices,'co')@mat[:3,:3].T+mat[:3,3]
        tri=fenetres.l._triangles(m)
        mi=fenetres.l._lire(m.loop_triangles,'material_index',1,'i4').ravel()
        pi=fenetres.l._lire(m.loop_triangles,'polygon_index',1,'i4').ravel()
        lut=np.array([cibles.index(k.name) if k.name in cibles else -1 for k in m.materials],np.int16)
        pos.append(p);faces.append(tri+nv);nv+=len(p)
        codes.append(lut[mi]);index.append(pi)
    codes=np.concatenate(codes);index=np.concatenate(index)
    bvh=BVHTree.FromPolygons(np.concatenate(pos),np.concatenate(faces),all_triangles=True)
    resultat={}
    for n,(x1,y1,x2,y2)in ZONES.items():
        meta=json.loads((R/'apres'/(n+'.json')).read_text())
        w,h=meta['taille'];q=Quaternion(meta['rotation']);oeil=Vector(meta['position'])
        assert meta['decalage']==[0.,0.]
        dx=q@Vector((1.,0.,0.));dy=q@Vector((0.,1.,0.));d=q@Vector((0.,0.,-w*meta['focale']/36.))
        code=cibles.index(VERRE[n]);idx=[];polys=set()
        for j in range(y1,y2):
            v=d+dy*(.5*h-j-.5)
            for i in range(x1,x2):
                k=bvh.ray_cast(oeil,v+dx*(i+.5-.5*w))[2]
                if k is not None and codes[k]==code:
                    idx.append(j*w+i);polys.add(int(index[k]))
        assert idx
        tab=np.array(idx,'i4')
        # Conserver les intervalles de pixels sur chaque ligne. Pas de rééchantillonnage.
        coupes=np.flatnonzero((np.diff(tab)!=1)|(np.diff(tab//w)!=0))+1
        debut=np.r_[0,coupes];fin=np.r_[coupes,len(tab)]-1
        resultat[n]=dict(verre=VERRE[n],polygones=sorted(polys),pixels=len(idx),cadre=[x1,y1,x2,y2],
                         taille=[w,h],lignes=np.stack([tab[debut]//w,tab[debut]%w,tab[fin]%w+1],1).tolist())
        print(n,len(idx),len(polys),flush=True)
    (D/'projection-verre.json').write_text(json.dumps(dict(objets=NOMS,vues=resultat),ensure_ascii=False)+'\n')
if __name__=='__main__':projeter(Path(sys.argv[-1]).resolve())
