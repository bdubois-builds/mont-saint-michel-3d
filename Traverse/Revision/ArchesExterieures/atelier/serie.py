"""Rendus de la scène finale et contre-épreuve au soleil nord-est."""
from pathlib import Path
import sys,os,json
import bpy
from mathutils import Vector
import cadres,rendre
from assembler import rendre_compte
LUMIERE=['13-Triplet','16-Pignon','19-Beffroi','21-Arcature']
def serie(f):
    root=f.parent
    p=cadres.lire()
    # Vérifier en premier les pieds des piles et les retombées hautes.
    premiers='02 01 24 13 16 19 21 14 17 20 15 18 12 22 23 07 08 09 04 05 06 03 10 11'.split()
    noms=[next(n for n in p if n.startswith(k+'-'))for k in premiers]
    assert set(noms)==set(p) and len(set(noms))==len(noms)
    cadres.calcul(f,root/'apres',noms)
    # Les entrées d'animation sont déjà figées à l'image 398. Aucun
    # autre paramètre d'affichage de l'épreuve n'est modifié.
    s=bpy.context.scene
    soleil=s.objects['Soleil du sud-ouest']
    def etat():
        bpy.context.view_layer.update()
        return dict(vers=list(soleil.matrix_world.to_quaternion()@Vector((0,0,1))),
                    energie=soleil.data.energy,angle=soleil.data.angle,couleur=list(soleil.data.color))
    premier=etat()
    rot=soleil.matrix_world.copy()
    soleil.rotation_mode='QUATERNION'
    soleil.rotation_quaternion=(-Vector((.424024,.734431,.529919))).to_track_quat('-Z','Y')
    second=etat()
    assert all(premier[k]==second[k]for k in ('energie','angle','couleur'))
    assert second['vers'][1]>.7 and premier['vers'][1]<0
    rendre_compte(root/'mesures/soleil.json',dict(scene=premier,epreuve=second))
    reg={n:(648,5) if p[n]['format']=='g' else (520,4)for n in LUMIERE}
    rendre.rendre(root/'soleil',496,4,LUMIERE,reg)
    assert etat()==second
    soleil.matrix_world=rot
    assert (Vector(etat()['vers'])-Vector(premier['vers'])).length<1.e-5
if __name__=='__main__':serie(Path(sys.argv[1]).resolve())
