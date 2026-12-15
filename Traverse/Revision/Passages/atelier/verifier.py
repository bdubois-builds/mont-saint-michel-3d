"""Rouvrir la livraison sans exécuter les scripts du fichier."""
from pathlib import Path
import json,sys
import bpy,numpy as np
import assembler as ass,controle,passage

def verifier(src,f):
    d=f.parent/'mesures'
    op=json.loads((d/'operations.json').read_text())
    assert ass.sha(f)==op['sha256'] and ass.sha(src)==op['empreinte']
    bpy.ops.wm.open_mainfile(filepath=str(f),use_scripts=False,load_ui=False)
    s=bpy.context.scene
    assert s['msm_passages'] and ass.film()==op['film']
    b=controle.inventaire()
    ass.rendre_compte(d/'inventaire-apres.json',b)
    a=json.loads((d/'inventaire-avant.json').read_text())
    assert not b['alertes'],b['alertes'][:3]
    assert a['empreintes_images_incorporees']==b['empreintes_images_incorporees']
    assert a['uv_a_verifier']==b['uv_a_verifier']
    assert all('Relecture • '+n in s.objects for n in op['cameras'])
    oc=op['granite']['exclusion']
    soleil=s.objects[op['granite']['soleil_interieur']]
    r=soleil.light_linking.receiver_collection
    assert oc not in r.all_objects and oc in bpy.data.collections['Abbaye'].objects
    assert s.objects[oc].visible_camera
    for mat in op['granite']['parements'].values():
        assert all(mat['nouveau'] in [m.name for m in s.objects[k].material_slots] for k in mat['objets'])
    noms=op['ajouts_montee']
    etat={}
    for k in noms+[op['culees']['objet']]+[p['objet'] for p in op['plots']]:
        obj=s.objects[k]
        assert not obj.hide_render and obj.visible_camera
        m=obj.data
        assert not m.validate(verbose=True),k
        assert len(m.polygons)
        plats=controle.uv_plats(m,np.ones(len(m.polygons),dtype=bool))
        aire=controle.tableau(m.polygons,'area',1,'f4')
        etat[k]=dict(faces=len(aire),aire_min_m2=aire.min(),uv_plats=int(plats.sum()) if plats is not None else None,
                     materiaux=[i.name for i in obj.material_slots])
        assert aire.min()>0,k
    import controle_retours
    ass.rendre_compte(d/"retours.json",controle_retours.verifier(f.parent/"scripts"))
    rapport=passage.verifier(s,noms)
    assert rapport['conforme'] and not rapport['hors_zone_ou_vides']
    # Les cinq hauteurs de sonde sont un tuple Python, un tableau en JSON.
    attendu=json.loads((d/'circulation-apres.json').read_text())
    obtenu=json.loads(json.dumps(rapport,default=ass.convertir))
    assert obtenu==attendu,[k for k in obtenu if obtenu[k]!=attendu.get(k)]
    ass.rendre_compte(d/'verification.json',dict(sha256=op['sha256'],film_inchange=True,
       images_identiques=len(b['empreintes_images_incorporees']),circulation_confirmee=True,maillages=etat))
    print('Scène vérifiée',len(etat),'maillages')
if __name__=='__main__':verifier(*(Path(i).resolve() for i in sys.argv[-2:]))
