"""Construire le lecteur hors ligne et le calque de contrôle DXF."""
from pathlib import Path
import base64, json, csv, io, math
import ezdxf
import numpy as np
from PIL import Image
D=Path(__file__).resolve().parents[1]
def charger(p):return json.loads((D/p).read_text())
m=charger("Mesures.json")
a=charger('Documents/Etude.json')['plans']
sources={};ancres={}
for code,row in a.items():
    buf=io.BytesIO()
    Image.open(D/('Documents/'+code+'.png')).save(buf,'JPEG',quality=91,optimize=True)
    sources[code]='data:image/jpeg;base64,'+base64.b64encode(buf.getvalue()).decode()
    # Pour G392, les points sont déjà tournés dans le repère des autres planches.
    x,y=row['appui']
    origine=charger('Documents/Etude.json')['ancrage']
    ancres[code]=[x,y,origine[0]]
s=(D/'Atelier'/'lecteur.html').read_text()
for k,obj in [('__ETUDE__',m),('__IMAGES__',sources),('__ANCHORS__',ancres)]:
    assert s.count(k)==1
    s=s.replace(k,json.dumps(obj,ensure_ascii=False,separators=(',',':')))
(D/'Comparer.html').write_text(s)

# Projection horizontale, coordonnées (S,E) en mètres. Aucun déplacement du modèle.
plans=D/'Plans';plans.mkdir(exist_ok=True)
doc=ezdxf.new('R2010',units=ezdxf.units.M)
ms=doc.modelspace()
def layer(k,col):doc.layers.add(k,color=col);return {'layer':k}
def put(text,x,y,k,height=.29):
    ms.add_text(text,height=height,dxfattribs=k).set_placement((x,y))
bl=layer('BLENDER',1)
txt=layer('LEGENDE',7)
for i,nom in enumerate(('Trente-Cierges','Saint-Martin')):
    x=m['variant']['axes'][i]
    ms.add_line((x,1.6),(x,9),dxfattribs=bl)
    put(nom,x-2,9.4,txt,.37)
with (D/'Cordes.csv').open() as f:
    cordes=[r for r in csv.DictReader(f) if float(r['ecart_Z'])==0 and float(r['E'])>=5.2]
for z in ('TC','SM'):
    for cote in ('sud','nord'):
        ms.add_lwpolyline([(-float(r[cote]),float(r['E'])) for r in cordes if r['zone']==z],dxfattribs=bl)
with (D/'Amers.csv').open() as f:
    for r in csv.DictReader(f):
        if r['feuille']!='D148':continue
        pt=float(r['S_m']),-float(r['moins_E_m'])
        ms.add_circle(pt,.78,dxfattribs=bl)
        put(r['pile'],pt[0]-.1,pt[1]-.14,txt)
for i,(k,q) in enumerate(m['plans'].items()):
    atr=layer(k,[3,5,6][i])
    Q=np.array(q['Q']);t=np.array(q['T'])
    def proj(p):return (p@Q+t)*[1,-1]
    for x,y,r in q['piles']:ms.add_circle(proj([x,y]),r/q['local_ppm'],dxfattribs=atr)
    for c,ray in zip(q['centres'],q['rayons']):
        c=np.array(c)
        ms.add_lwpolyline([proj(c+ray*np.array([math.cos(u),-math.sin(u)])) for u in np.linspace(0,math.pi,97)],dxfattribs=atr)
        ms.add_line(proj(c+[0,ray*1.15]),proj(c-[0,ray*1.25]),dxfattribs=atr)
        ms.add_circle(proj(c),.085,dxfattribs=atr)
    put(k+'   %.3f m'%q['local'],-6,7.2-.58*i,atr,.33)
put('LE MONT-SAINT-MICHEL    /    ABSIDES DU TRANSEPT',-6,10.8,txt,.45)
put('Calage sur huit piles    /    X vers le sud, Y vers l’est    /    m',-6,10,txt)
put('Entraxe de la variante   %.3f m'%m['variant']['mediane'],-6,8.2,bl,.36)
put('Les disques des piles Blender indiquent les centres. Rayon symbolique.',-6,3.8,txt)
put('Traces de comparaison. Ne pas implanter sans releve cote.',-6,3.15,txt)
doc.set_modelspace_vport(26,center=(0,11.5))
doc.saveas(plans/'Absides.dxf')
check=ezdxf.readfile(plans/'Absides.dxf')
assert check.units==6 and not check.audit().has_errors
