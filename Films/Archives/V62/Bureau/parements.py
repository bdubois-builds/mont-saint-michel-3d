"""Recherche de copies à même orientation sur les géométries évaluées."""
import sys,json,hashlib,re
from collections import defaultdict,Counter
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector

def examiner(scene):
    objets={}
    comptes=Counter()
    rencontres=Counter()
    surfaces=defaultdict(list)
    dg=bpy.context.evaluated_depsgraph_get()
    for o in scene.objects:
        if o.type!='MESH' or o.hide_render or not o.visible_get(): continue
        if not re.search('parapet|muret|garde-corps|courtine|chaperon|couvertine|soutèn|^Murs •|mur de clôture|mur de terrasse|mur bas|arase|^V62 •',o.name,re.I):continue
        if re.search('charpente|couverture en ardoise|ardoisière|rampants|toitur|escalier en bois',o.name,re.I):continue
        e=o.evaluated_get(dg);m=e.data
        if not len(m.polygons):continue
        objets[o.name]=len(m.polygons)
        M=np.asarray(e.matrix_world)
        xyz=np.empty(len(m.vertices)*3,np.float32)
        m.vertices.foreach_get("co",xyz)
        pos=xyz.reshape(-1,3)@M[:3,:3].T+M[:3,3]
        mm=np.rint(pos*1e4).astype('i4')
        cle=[p.tobytes() for p in mm]
        mat=e.matrix_world.to_3x3().inverted_safe().transposed()
        for f in m.polygons:
            ids=list(f.vertices)
            p=pos[ids]
            n=(mat@f.normal).normalized()
            surface=.5*abs(np.cross(p-p[0],np.roll(p,-1,axis=0)-p[0]).sum(0)@np.array(n))
            if surface<.003:continue
            comptes['eligibles']+=1
            key=tuple(sorted(cle[i] for i in ids))
            for other,norm in surfaces[key]:
                if n.dot(norm)>.999:
                    comptes['meme_sens']+=1;rencontres[(other,o.name)]+=1
                elif n.dot(norm)<-.999:comptes['adossees']+=1
                else:comptes['autres']+=1
            surfaces[key].append((o.name,n))
    return dict(objets=len(objets),faces=sum(objets.values()),bilan=comptes,
                paires=[[a,b,n]for (a,b),n in rencontres.items()],inventaire=objets)

def vue(version,f):
    bpy.ops.wm.open_mainfile(filepath=str(f.resolve()),load_ui=False,use_scripts=False)
    d=examiner(bpy.context.scene)
    d['scene']=hashlib.sha256(f.read_bytes()).hexdigest()
    d['methode']='Objets de murs et ajouts V62 visibles, hors instances. Faces d’au moins 30 cm², mêmes sommets arrondis à 0,1 mm, produit des normales > 0,999 pour une copie. Ne mesure ni les recouvrements partiels ni les ouvrages parallèles.'
    print(version,d['objets'],d['faces'],d['bilan'],flush=True)
    Path('Controle/parements-'+version+'.json').write_text(json.dumps(d,ensure_ascii=False,indent=1))
if __name__=='__main__':
    for version,nom in [('avant','Venelles'),('apres','Voirie')]:
        if '--apres' in sys.argv and version=='avant':continue
        vue(version,Path('Village/Scenes/'+nom+'.blend'))
    print('FIN')

