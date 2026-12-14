"""Lecture indépendante de la scène, mesure des triangles réellement livrés."""
from pathlib import Path
import json,sys
import bpy,numpy as np
import assembler as ass,controle,essai,pierres
import balustrade as ba,transparence

def main(src,f,out):
    d=f.parent/'mesures'
    journal=json.loads((d/'operations.json').read_text())
    assert ass.sha(f)==journal['sha256'] and ass.sha(src)==journal['empreinte']
    bpy.ops.wm.open_mainfile(filepath=str(f),use_scripts=False,load_ui=False)
    assert ass.film()==journal['film']
    s=bpy.context.scene
    b=controle.inventaire()
    ass.rendre_compte(d/'inventaire-apres.json',b)
    a=json.loads((d/'inventaire-avant.json').read_text())
    assert not b['alertes']
    assert a['empreintes_images_incorporees']==b['empreintes_images_incorporees']
    assert a['uv_a_verifier']==b['uv_a_verifier']
    objs=journal['pinacles']['ouvrages']
    ident={v['id']:v['objet']for v in objs}
    assert len(ident)==40
    for m in s.objects[ident['I01']].data.materials:
        assert not transparence.transmission(m),m.name
    bilan=pierres.test(objs,True)
    trace=s.objects[ba.NOM]
    appui=pierres.arbre(s.objects[ba.SOURCE])[0]
    bilan['balustrade']=pierres.controle_objet(trace,appui,True)
    tree=pierres.arbre(trace)[0]
    g=ba.Tailleur()
    g.construire()
    assert all(tree.ray_cast(point+.24*n,-n,.48)[0] is None for point,n in g.ajours)
    rapport=dict(pierres=bilan,rayons_libres=len(g.ajours))
    ass.rendre_compte(d/'verification.json',rapport)
    for k,v in bilan.items():
        assert v['intersections_avec_support'],k
        for cle in ('auto_intersections','volumes_non_positifs','uv_nuls','pierres_sans_liaison'):
            assert not v[cle],(k,cle,v[cle])
    for nom in ident:
        ob=s.objects[ident[nom]]
        assert abs(ob['Sommet du relevé (m)']-bilan[nom]['hauteur_max'])<.001,(nom,bilan[nom])
    out.mkdir(parents=True,exist_ok=True)
    essai.extraire([s.objects[k]for k in sorted(essai.zones())+list(ident.values())],out/'apres.npz')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    essai.extraire(essai.charger(src),out/'avant.npz')
    print('Volumes et UV vérifiés',sum(x['pierres']for x in bilan.values()))

if __name__=='__main__':main(*(Path(x).resolve() for x in sys.argv[-3:]))
