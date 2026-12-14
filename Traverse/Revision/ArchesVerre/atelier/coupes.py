"""Localiser les sondes traversantes sur la grille des naissances isolées."""
from pathlib import Path
import sys,json
import bpy
import numpy as np
import ogival
from assembler import sha,rendre_compte
def coupe(f,etat):
    base=Path(__file__).resolve().parents[1]/'mesures'
    journal=json.loads((base/'operations.json').read_text())
    assert sha(f)==journal['empreinte' if etat=='avant'else 'sha256']
    with bpy.data.libraries.load(str(f))as (_,b):
        b.objects=[f'Élévation {i:02d} • grande arcade, triforium et verrière' for i in range(11)]
    s=bpy.context.scene
    for o in b.objects:s.collection.objects.link(o)
    bpy.context.view_layer.update()
    a=np.zeros((11,2,48,422),np.uint8)
    def noter(i,j,col,ligne):
        a[i,j,ligne,col]=1
    bilan=ogival.sonder(noter)
    assert bilan==journal[etat] and a.sum()==bilan['traversants']
    # Les segments sont des intervalles semi-ouverts en numéros de colonnes.
    def segments(ligne):
        return np.where(np.diff(np.r_[0,ligne,0])!=0)[0].reshape(-1,2).tolist()
    r={f'{i:02d}-'+('G' if j==0 else 'D'):[segments(row)for row in a[i,j]]for i in range(11)for j in range(2)}
    rendre_compte(base/('coupes-'+etat+'.json'),dict(pas_x_mm=1,pas_z_mm=.5,nx=422,nz=48,vides=r))
    print(etat,bilan['traversants'],'plus grande colonne ouverte, en pas de 0,5 mm',a.sum(axis=2).max())
if __name__=='__main__':coupe(Path(sys.argv[1]).resolve(),sys.argv[2])
