"""Réouverture de la copie, contrôles des images, UV, vitrages et caméras."""
import sys, json, gc
from pathlib import Path
import bpy
ICI=Path(__file__).resolve().parent
sys.path.insert(0,str(ICI))
from integrer import plan,ecrire,sha
import controle,transparence,sondes,beffroi,fenetres,trajet,cameras

def verifier(f):
    base=f.parent/'mesures'
    def garder(n,r):
        ecrire(base/(n+'.json'),r)
        print('CONTROLE',n,str(r)[:230],flush=True)
    journal=json.loads((base/'reprises.json').read_text())
    assert sha(f)==journal['sha256_sortie']
    bpy.ops.wm.open_mainfile(filepath=str(f),use_scripts=False,load_ui=False)
    assert plan()==journal['plan_original']
    s=bpy.context.scene
    for n in cameras.cadres:assert s.objects.get('Drone • '+n)
    avant=json.loads((base/'inventaire-avant.json').read_text())
    apres=controle.inventaire()
    garder('inventaire-apres',apres)
    gc.collect()
    s.frame_set(398)
    bpy.context.view_layer.update()
    t=transparence.audit()
    garder('surfaces',t)
    garder('film',trajet.verifier())
    garder('croisee',beffroi.sonder())
    garder('romanes',sondes.examiner(.04))
    blocs={n:fenetres.donnees(s,n) for n in fenetres.OBJETS}
    verres=fenetres.mesure(s,blocs,ICI)
    garder('refectoire',verres)
    assert len(verres['fenetres'])==64
    for baie in verres['fenetres']:
        assert baie['interieur'].get('verre',0)==baie['probes_hors_cadre']
        if baie['mur']=='Nord':assert baie['interieur']==baie['exterieur']
    assert not t['film_transparent'] and not t['alertes']
    assert not apres['alertes'] and not apres['bibliotheques']
    assert avant['empreintes_images_incorporees']==apres['empreintes_images_incorporees']
    assert apres['cameras']==avant['cameras']+len(cameras.cadres)
    assert apres['uv_a_verifier']==avant['uv_a_verifier']
    print('VALIDATION TERMINEE',flush=True)
if __name__=='__main__':verifier(Path(sys.argv[-1]).resolve())
