"""Mesurer la garde au décor le long des cinq mouvements. Contrôle des surfaces fixes."""
from pathlib import Path
import json, sys, bpy, math
from mathutils import Matrix, Vector
import numpy as np
from reglages import fixer
import ombres
def evalue():
    bpy.ops.wm.open_mainfile(filepath=str(Path(sys.argv[1]).resolve()),use_scripts=False,load_ui=False)
    s=bpy.context.scene
    s.frame_set(398)
    fixer(s)
    dg=bpy.context.evaluated_depsgraph_get()
    poses=json.loads(Path('parcours.json').read_text())
    resultat={}
    for lot in (poses[:360],poses[360:]):
        pts=np.array([p['eye'] for p in lot])
        ombres.MINIMUM=pts.min(0)-2.
        ombres.MAXIMUM=pts.max(0)+2.
        arbre=ombres.obstacles(s,dg,Matrix.Identity(4))
        for p in lot:
            g=arbre.find_nearest(Vector(p['eye']))[-1]
            # Sphère contenant tout le rectangle du plan de coupe à 4 cm.
            seuil=p['near']*math.sqrt(1+(18./p['lens'])**2*(1+(1072/2560)**2))
            assert g>seuil,(p['frame'],g,seuil)
            key=p['plan']
            r=resultat.setdefault(key,dict(nombre=0,garde_min_m=99.,rayon_proche_m=seuil))
            if g<r['garde_min_m']:r['garde_min_m']=g;r['image_min']=p['frame']
            r['nombre']+=1
        del arbre
    print(resultat,flush=True)
    Path('Controles').mkdir(exist_ok=True)
    Path('Controles/garde.json').write_text(json.dumps(resultat,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':evalue()
