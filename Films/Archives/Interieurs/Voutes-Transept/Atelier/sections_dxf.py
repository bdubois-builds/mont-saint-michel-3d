"""Trois sections Blender en mètres. Abscisse vers le sud, ordonnée Z du modèle."""
import ezdxf,json,csv
from pathlib import Path
D=Path(__file__).resolve().parents[1]
def lire(n):return json.loads((D/n).read_text())
sections=lire('Coupes.json')
def sortie(nom,lots):
    doc=ezdxf.new('R2010');doc.units=6
    m=doc.modelspace()
    for calque,couleur,traits in lots:
        doc.layers.add(calque,color=couleur)
        for trait in traits:
            if len(trait)>1:m.add_lwpolyline(trait,dxfattribs={'layer':calque})
    doc.set_modelspace_vport(height=24,center=(0.,76.))
    assert not doc.audit().has_errors
    dest=D/'Plans'/nom
    doc.saveas(dest)
    assert not ezdxf.readfile(dest).audit().has_errors
for cle,f in sections.items():
    objets=[]
    for k,c in [('TC',3),('SM',5),('dalle',7),('reins',30)]:
        objets.append((k.upper(),c,[[(-x,y) for x,y in l] for l in f[k]]))
    if cle=='0.002':
        for k,li in lire('Documents/Avant.json').items():
            objets.append(('AVANT_'+k.upper(),8,[[(-x,y) for x,y in l] for l in li]))
    sortie('Transept-'+{'0.002':'axe','2.0':'est','-2.0':'ouest'}[cle]+'.dxf',objets)
