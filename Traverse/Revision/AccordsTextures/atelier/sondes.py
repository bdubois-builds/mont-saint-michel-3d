"""Identifier les matériaux rencontrés dans les détails de la Merveille et du chevet."""
import json,sys,bpy
from pathlib import Path
from mathutils import Quaternion,Vector
from assembler import rendre_compte,sha
import transparence
from collections import Counter

def sonder(f):
    rac=f.parent
    bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    s.frame_set(398)
    dg=bpy.context.evaluated_depsgraph_get()
    def zone(vue,boite):
        c=json.loads(next((rac/'apres').glob(f'{vue}-*.json')).read_text())
        ori=Vector(c['position'])
        w,h=c['taille']
        assert max(map(abs,c['decalage']))<1e-7 and c['projection']=='PERSP'
        r=Quaternion(c['rotation'])
        foc=c['focale']
        touches=Counter()
        for x in range(boite[0],boite[2],2):
            for y in range(boite[1],boite[3],2):
                d=r@Vector(((x+.5-w/2)*36/w/foc,(h/2-y-.5)*36/w/foc,-1))
                ok,p,n,k,o,mt=s.ray_cast(dg,ori,d,distance=132)
                if not ok:
                    touches[('Aucun contact','')]+=1
                    continue
                # ray_cast donne l’indice original quand le modificateur le conserve.
                nom='inconnu'
                if k>=0 and hasattr(o.data,'polygons') and k<len(o.data.polygons):
                    nom=o.material_slots[o.data.polygons[k].material_index].material.name
                touches[o.name,nom]+=1
        return dict(vue=vue,rectangle=boite,pas=2,total=sum(touches.values()),
            contacts=[dict(objet=o,mat=m,n=int(a),transmission=transparence.transmission(bpy.data.materials[m])
                  if bpy.data.materials.get(m) else [])for (o,m),a in touches.most_common()])
    journal={}
    for t,v,b in [('jour occidental',27,[314,175,326,187]),('jour médian',27,[276,163,286,175]),
        ('jour oriental',27,[229,155,237,165]),('petits jours en hauteur',27,[366,103,407,112]),
        ('baie axiale',29,[255,99,275,146]),('culée',29,[211,121,228,185]),('lancette',25,[240,99,246,132])]:
        a=journal[t]=zone(v,b)
        print(t,a['contacts'][:2],flush=True)
    operations=json.loads((rac/'mesures/operations.json').read_text())
    assert sha(f)==operations['sha256']
    verre=operations['facades']['verre']['cible']
    for cle in ('jour occidental','jour médian','jour oriental'):
        assert journal[cle]['contacts'][0]['mat']==verre
    assert any(c['mat']=='Réfectoire • grisaille • nord' for c in journal['lancette']['contacts'])
    assert journal['baie axiale']['contacts'][0]['mat'].startswith('Verre en losange')
    rendre_compte(rac/'mesures/sondes.json',journal)
if __name__=='__main__':sonder(Path(sys.argv[-1]).resolve())
