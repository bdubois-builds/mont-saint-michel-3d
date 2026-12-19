"""Comparer les faces répétées sur les maillages des murs et chaperons identifiés."""
from commun import *
from collections import Counter

MOTS=('murs •','murets','muret ','parapet','soutèn','chaperon','garde-corps',
      'mur ','courtine','couvertine','moellons de la rampe','joue et quatre','rambarde')

def mesurer(fichier):
    bpy.ops.wm.open_mainfile(filepath=str(fichier.resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    s.frame_set(1)
    assert not any(b.is_missing for b in bpy.data.libraries)
    dg=bpy.context.evaluated_depsgraph_get()
    traites={}
    empreintes={}
    repetitions=[]
    for o in sorted(s.objects,key=lambda q:q.name):
        if o.type!='MESH' or o.hide_render or not any(k in o.name.lower() for k in MOTS):continue
        ev=o.evaluated_get(dg)
        m=ev.data
        if not m.polygons:continue
        mat=np.array(ev.matrix_world)
        v=np.empty(3*len(m.vertices),'f')
        m.vertices.foreach_get('co',v)
        xyz=v.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
        xyz=np.rint(xyz*1000).astype(np.int32)
        vertices=[tuple(int(t) for t in p) for p in xyz]
        nb=0
        for f in m.polygons:
            sommets=[vertices[j] for j in f.vertices]
            if len(set(sommets))<3:continue
            i=min(range(len(sommets)),key=sommets.__getitem__)
            cle=tuple(sommets[i:]+sommets[:i])
            nb+=1
            if cle in empreintes:
                repetitions.append(dict(a=empreintes[cle],b=[o.name,f.index],sommets_mm=cle))
            else:empreintes[cle]=(o.name,f.index)
        traites[o.name]=nb
    print(fichier,len(traites),sum(traites.values()),len(repetitions),flush=True)
    return dict(fichier=str(fichier),sha256=sha(fichier),objets=traites,faces=sum(traites.values()),repetitions=repetitions)

if __name__=='__main__':
    a,b=[mesurer(P('Village/Scenes')/(f+'.blend')) for f in ('Voirie','Retouches')]
    def compter(obj):return Counter(json.dumps(x['sommets_mm']) for x in obj['repetitions'])
    delta=compter(b)-compter(a)
    rapport=dict(methode="Maillages évalués présents dans la scène et actifs au rendu au niveau de l’objet. Filtre sur le nom, sans développer les instances. Même contour 3D orienté, sommets arrondis au millimètre, départ cyclique libre. Exclusion des faces réduites à deux points ou moins. Les plans partiellement superposés, faces opposées et murs parallèles distincts nécessitent un contrôle visuel.",mots=MOTS,avant=a,apres=b,nouvelles_repetitions=sum(delta.values()))
    ecrire('Controle/murets.json',rapport)
    print('Nouvelles répétitions',rapport['nouvelles_repetitions'],flush=True)
    assert 'Murets, terrasses et garde-corps' in b['objets']
    assert not delta
    print('FIN',flush=True)
