"""Vérifications après réouverture. Les contrôles n'enregistrent pas la scène."""
import json,sys,gc
from pathlib import Path
from collections import Counter
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import numpy as np
import assembler,controle,transparence

def confirmer(f):
    base=f.parent/'mesures'
    journal=json.loads((base/'operations.json').read_text())
    def noter(n,v):
        assembler.rendre_compte(base/(n+'.json'),v)
        print(n,str(v)[:167],flush=True)
    assert assembler.sha(f)==journal['sha256']
    bpy.ops.wm.open_mainfile(filepath=str(f),use_scripts=False,load_ui=False)
    sc=bpy.context.scene
    assert journal['film']==assembler.film()
    assert all(sc.objects.get('Extérieur • '+n) for n in journal['cameras'])
    dep=json.loads((base/'inventaire-avant.json').read_text())
    inventaire=controle.inventaire()
    noter('inventaire-apres',inventaire)
    sc.frame_set(398)
    bpy.context.view_layer.update()
    surf=transparence.audit(journal['zones'])
    noter('surfaces',surf)
    assert sc.get('msm_textures')
    import sondes
    assert sc.get('msm_travees')
    rayons=sondes.verifier(journal['mer'])
    noter('sondes',rayons)
    assert len(rayons)==70 and all(r['conforme']for r in rayons)
    assert sondes.volumes(journal['ajouts'])==json.loads((base/'volumes.json').read_text())
    assert surf['doubles_faces_et_transmission']==json.loads((base/'transmissions-avant.json').read_text())
    assert assembler.geometrie()==journal['forme']
    assert inventaire['empreintes_images_incorporees']==dep['empreintes_images_incorporees']
    assert inventaire['cameras']==dep['cameras']+7
    assert not inventaire['alertes'] and not inventaire['bibliotheques']
    assert inventaire['uv_a_verifier']==dep['uv_a_verifier']
    retraits=sum(q['retrait'] for q in journal['mer'].values())
    nombres=json.loads((base/'volumes.json').read_text())
    # Le panneau arrière des Hôtes est décalé avec ses quatre retours.
    assert inventaire['faces']==dep['faces']-retraits+4+sum(v['faces']for v in nombres.values())
    assert not surf['alertes'] and not surf['film_transparent']
    assert all(sc.objects.get(ob) for ob in journal['zones'])
    print('CONTRÔLES VALIDÉS')

if __name__=='__main__':confirmer(Path(sys.argv[-1]).resolve())
