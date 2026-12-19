"""Distinguer un élément en double d’un about commun à deux éléments distincts."""
from commun import *
from collections import defaultdict
from blender import CIBLE

def examiner():
    fiche=lire('Controle/murets.json')['apres']
    assert sha(CIBLE)==fiche['sha256']
    bpy.ops.wm.open_mainfile(filepath=str(CIBLE.resolve()),load_ui=False,use_scripts=False)
    bpy.context.scene.frame_set(1)
    dg=bpy.context.evaluated_depsgraph_get()
    attente=defaultdict(list)
    for q in fiche['repetitions']:
        assert q['a'][0]==q['b'][0]
        attente[q['a'][0]].append([q['a'][1],q['b'][1]])
    bilan=[]
    for nom,ids in attente.items():
        ob=bpy.context.scene.objects[nom].evaluated_get(dg)
        mesh=ob.data
        v=np.array([ob.matrix_world@p.co for p in mesh.vertices])
        faces=[list(f.vertices)for f in mesh.polygons]
        vois=defaultdict(set)
        for f in faces:
            for i,j in zip(f,f[1:]+f[:1]):
                vois[i].add(j)
                vois[j].add(i)
        def profil(k,origine,N):
            ids=set(faces[k])
            voisins=set.union(*(vois[j] for j in ids))-ids
            if not voisins and 'Tour du Nord' in nom:
                # Un fer plat est fait de six faces indépendantes, à sommets
                # séparés. Vérifier la boîte avant de rétablir ses voisins.
                bloc=faces[k//6*6:k//6*6+6]
                assert len(bloc)==6 and all(len(f)==4 for f in bloc)
                points=[j for f in bloc for j in f]
                _,comptes=np.unique(np.round(v[points],5),axis=0,return_counts=True)
                assert len(comptes)==8 and all(comptes==3),k
                voisins={j for j in points if min(np.linalg.norm(v[list(ids)]-v[j],axis=1))>.0001}
                assert len(voisins)==12
            if not voisins:return [0.,0.]
            dist=(v[list(voisins)]-origine)@N
            return [round(float(dist.min()),6),round(float(dist.max()),6)]
        cas=[]
        for i,j in ids:
            p=v[faces[i]]
            N=np.cross(p[1]-p[0],p[2]-p[0])
            N/=np.linalg.norm(N)
            a,b=profil(i,p[0],N),profil(j,p[0],N)
            a,b=sorted([a,b])
            oppose=a[0]<-.0005 and a[1]<.0005 and b[0]>-.0005 and b[1]>.0005
            cas.append(dict(faces=[i,j],distances_m=[a,b],deux_cotes=oppose))
        x=dict(objet=nom,faces=len(faces),jonctions=sum(c['deux_cotes'] for c in cas),paires=len(cas),cas=cas)
        print(nom,x['faces'],x['jonctions'],x['paires'],str([c for c in cas if not c['deux_cotes']][:2]),flush=True)
        bilan.append(x)
    ecrire('Controle/jonctions.json',dict(scene=fiche['sha256'],objets=bilan,methode="Pour les fers plats de la tour du Nord, regroupement des six faces par vérification des huit coins. Projection des voisins immédiats de chaque face sur la normale de la première. Si les deux groupes se prolongent de part et d’autre à 0,5 mm près, les faces coïncident au contact de deux éléments distincts."))
if __name__=='__main__':examiner()
