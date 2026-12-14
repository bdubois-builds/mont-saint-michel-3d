"""Contrôler le resserrement des piles en lisant les deux géométries enregistrées."""
import csv
import json
from pathlib import Path
import statistics
import sys

import mer
from mathutils import Vector
from profils import extraire, rendre_compte, sha


def largeur(arbre, numero, z):
    # Section à 50 cm en avant du mur. La médiane du relevé est faite
    # sur 5 cm en hauteur. Le modèle est échantillonné à la cote centrale.
    axe = -mer.AXES[0][numero] * mer.K
    normale = Vector((-mer.PENTE, 1, 0)).normalized()
    def saillant(x):
        point = Vector(mer.monde(0, x, z, 3.5))
        return arbre.ray_cast(point, -normale, 3.)[0] is not None
    assert saillant(axe)
    bords = []
    for signe in (-1, 1):
        # Premier bord en s'éloignant de l'axe, puis dichotomie sur 2 cm.
        for i in range(1, 43):
            b = axe + .02 * signe * i
            if not saillant(b):
                a = b - signe * .02
                for _ in range(8):
                    m = (a + b) / 2
                    if saillant(m):
                        a = m
                    else:
                        b = m
                bords.append((a+b)/2)
                break
    assert len(bords) == 2, (numero,z,bords)
    return round(bords[1]-bords[0], 4)


def verifier_uv(modele):
    """Contrôle après sauvegarde sur les faces du fût et des ressauts."""
    import bpy
    import bmesh
    from math import hypot
    with bpy.data.libraries.load(str(modele)) as (_,donnees):
        donnees.objects=[mer.OUEST]
    o=donnees.objects[0]
    bm=bmesh.new()
    bm.from_mesh(o.data)
    uv=bm.loops.layers.uv.active
    mesures=[]
    def abscisse(v):
        return -(v.co.x+mer.PENTE*(v.co.y-mer.ORIGINE[0]))/mer.K
    for f in bm.faces:
        if f.index>=393 or max(v.co.z for v in f.verts)<70.70:
            continue
        if not any(all(abs(abscisse(v)+x*mer.K)<.80 for v in f.verts) for x in mer.AXES[0][1:7]):
            continue
        sx,sy=o.material_slots[f.material_index].material['msm_motif_metres']
        rapports=[]
        for l in f.loops:
            for k in (l.link_loop_next,l.link_loop_next.link_loop_next):
                a,b=l[uv].uv-k[uv].uv
                rapports.append(hypot(a*sx,b*sy)/(l.vert.co-k.vert.co).length)
        mesures.append(dict(face=f.index,rapports_arete_diagonale=rapports))
    bm.free()
    assert len(mesures)==120
    ratios=[q for l in mesures for q in l['rapports_arete_diagonale']]
    assert len(ratios)==960 and max(abs(r-1) for r in ratios)<.001
    return dict(rapport_min=min(ratios),rapport_max=max(ratios),faces=mesures)


def examiner(base, modele):
    rac = modele.parent/'mesures'
    op = json.loads((rac/'operations.json').read_text())
    assert sha(base) == op['empreinte'] and sha(modele) == op['sha256']
    avant = extraire(base,[mer.OUEST])
    apres = extraire(modele,[mer.OUEST]+[o['nom'] for o in op['mer'][mer.OUEST]['ouvrages']])
    lignes = []
    with (rac/'contreforts.csv').open() as f:
        for ligne in csv.DictReader(f):
            z, p = float(ligne['z']), int(ligne['support'])
            # Au-dessus du glacis, les six reliefs sont isolés.
            if ligne['statut']=='mesuré' and 74.5 <= z <= 78.0:
                lignes.append((p,z,float(ligne['largeur']),largeur(avant,p,z),largeur(apres,p,z)))
    with (rac/'largeurs.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(('pile','z','largeur_releve_m','largeur_avant_m','largeur_apres_m'))
        w.writerows(lignes)
    def resume(l):
        ecarts = [[abs(a[j]-a[2]) for a in l] for j in (3,4)]
        return dict(n=len(l),mediane_largeur_m=[round(statistics.median(a[j] for a in l),4) for j in (2,3,4)],
                    mediane_erreur_absolue_m=[round(statistics.median(e),4) for e in ecarts],
                    maximum_erreur_absolue_m=[round(max(e),4) for e in ecarts])
    bilan = dict(ensemble=resume(lignes),par_pile=[resume([a for a in lignes if a[0]==i]) for i in range(1,7)],
                 ordre_largeur=['relevé','avant','après'],ordre_erreur=['avant','après'])
    assert all(p['mediane_erreur_absolue_m'][1] < p['mediane_erreur_absolue_m'][0] for p in bilan['par_pile'])
    rendre_compte(rac/'uv-contreforts.json',verifier_uv(modele))
    rendre_compte(rac/'largeurs.json',bilan)
    print(bilan['ensemble'])


if __name__ == '__main__':
    examiner(*(Path(s).resolve() for s in sys.argv[1:]))
