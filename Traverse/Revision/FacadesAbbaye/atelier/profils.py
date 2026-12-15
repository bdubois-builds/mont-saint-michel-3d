"""Comparer, dans le repère du modèle, les deux parements au relevé Drones-Center."""
import csv,json,sys,statistics
from pathlib import Path
import bpy,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import mer,releve
from assembler import rendre_compte,sha

def extraire(f,noms):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(f))as(a,b):
        b.objects=list(noms)
    v=[]
    faces=[]
    for o in b.objects:
        assert o and not o.modifiers
        j=len(v)
        v.extend(o.matrix_world @ p.co for p in o.data.vertices)
        faces.extend(tuple(j+i for i in t.vertices)for t in o.data.polygons)
    return BVHTree.FromPolygons(v,faces)

def mesurer(arbre,x,z,b):
    # Même axe, même grille et médiane des mêmes 3 x 9 emplacements que releve.py.
    ret=[]
    for i in range(-4,5):
        u=x+i/releve.PX
        for j in range(-1,2):
            p=arbre.ray_cast(Vector((u,52.,z+j/releve.PX)),Vector((0,-1,0)),24)[0]
            if p is not None:
                ret.append((p.y-mer.PENTE*u-b)/mer.K)
    return round(statistics.median(ret),4) if ret else None

def rapport(base,modele,glb=None):
    d=modele.parent/'mesures'
    journal=json.loads((d/'operations.json').read_text())
    assert sha(base)==journal['empreinte'] and sha(modele)==journal['sha256']
    noms=[mer.EST,mer.OUEST]
    avant=extraire(base,noms)
    apres=extraire(modele,noms+[o['nom']for s in journal['mer'].values()for o in s['ouvrages']])
    lignes=[]
    for famille,j,z,x,*valeurs in list(csv.reader((d/'coupes.csv').open()))[1:]:
        y=mer.ORIGINE[int(famille=='Hôtes')]
        for dx,reference in zip((0,-.4,.4),valeurs):
            if not reference:continue
            u=releve.X_MAX-round((releve.X_MAX-(float(x)+dx))*releve.PX)/releve.PX
            mesures=[mesurer(arbre,u,float(z),y)for arbre in (avant,apres)]
            lignes.append([famille,int(j)+1,round(u,4),float(z),float(reference),*mesures])
    synthese(d,lignes,'profils','ecarts')
    if glb:
        # Second passage, six distances latérales différentes et hauteurs
        # décalées de 5 cm. Ces coupes ont ensuite guidé la reprise des contreforts.
        source=releve.Releve(glb,d/'recalage_Drones.json')
        relief=np.full((releve.H,releve.W),-np.inf)
        for lots in source.facades().values():
            for lot in lots:
                for i in range(0,len(lot),600):
                    releve.projeter(lot[i:i+600],relief,None,None)
        decale=[]
        for salle,(b,axes)in releve.AXES.items():
            for k,(bas,haut)in enumerate(axes,1):
                for iz in range(82):
                    z=round(68.05+iz*.125,3)
                    x=bas if z<74.5 else haut
                    for a in [-.85,-.65,-.225,.225,.65,.85]:
                        i=round((releve.Z_MAX-z)*releve.PX)
                        j=round((releve.X_MAX-x-a)*releve.PX)
                        p=relief[i-1:i+2,j-4:j+5]
                        if not np.isfinite(p).any():continue
                        cible=round(float((np.median(p[np.isfinite(p)])-b)/mer.K),3)
                        u=releve.X_MAX-j/releve.PX
                        tests=[mesurer(arbre,u,z,b)for arbre in (avant,apres)]
                        decale.append([salle,k,round(u,4),z,cible,*tests])
        synthese(d,decale,'profils-decales','ecarts-decales')

def synthese(d,lignes,tableau,resume):
    with (d/(tableau+'.csv')).open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['salle','travee_depuis_est','x','z','releve_m','avant_m','apres_m'])
        w.writerows(lignes)
    def stats(salle=None,j=None,intervalle=(68.,78.25)):
        tab=[p[4:]for p in lignes if (not salle or p[0]==salle)and(not j or j==p[1])and intervalle[0]<=p[3]<=intervalle[1]]
        v=np.array([p for p in tab if None not in p])
        delta=np.abs(v[:,1:]-v[:,0,None])
        return dict(n=len(v),hors_support=len(tab)-len(v),moyenne_absolue_m=delta.mean(axis=0).round(4),
                    mediane_absolue_m=np.median(delta,axis=0).round(4),
                    p90_m=np.quantile(delta,.90,axis=0).round(4),plus_de_50_cm=(delta>.50).sum(axis=0))
    bilan={'ordre':['avant','apres'],'ensemble':stats(),'zone_modifiee':stats(intervalle=(70.5,77.75))}
    for nom in ('Chevaliers','Hôtes'):
        bilan[nom]=dict(ensemble=stats(nom),travees=[stats(nom,i)for i in range(1,8)])
    rendre_compte(d/(resume+'.json'),bilan)
    print(bilan['ensemble'])
if __name__=='__main__':
    rapport(*(Path(s).resolve()for s in sys.argv[1:]))
