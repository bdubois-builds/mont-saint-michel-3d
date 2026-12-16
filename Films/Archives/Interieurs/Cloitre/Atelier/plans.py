"""Trois dessins de coupe de la géométrie HT, unités du fichier DXF en mètres."""
from pathlib import Path
import json, csv, ezdxf, math
from ezdxf import units, zoom
p=Path(__file__).resolve().parents[1]
donnees=json.loads((p/'Releve-HT.json').read_text())
traits=donnees['lignes']
out=p/'Plans'
out.mkdir(exist_ok=True)
def intersections(nom,axe,v):
    for ligne in traits[nom]:
        for a,b in zip(ligne,ligne[1:]):
            if (a[axe]<=v)!=(b[axe]<=v):
                yield a[1-axe]+(b[1-axe]-a[1-axe])*(v-a[axe])/(b[axe]-a[axe])
def clair(nom,axe,v,centre):
    l=list(intersections(nom,axe,v))
    a=max(z for z in l if z<centre);b=min(z for z in l if z>centre)
    return round(a,4),round(b,4),round(b-a,4)
mesures=[]
for z in [9.2,9.7,10.2,10.65,10.832,11.05,11.2,11.35,11.50,11.65,11.75]:
    mesures.append(('BB','Largeur entre les deux joues','Z',z,*clair('travers',1,z,3.49)))
for y in [3.23,3.49,3.75]:
    mesures.append(('BB','Du pavement à la voûte','Y',y,*clair('travers',0,y,10.2)))
for x in [12.5,13.5,14.31,14.42,14.7,15.45,16.2,16.72]:
    mesures.append(('AA','Du pavement à la voûte','X',x,*clair('long',0,x,10.2)))
with (out/'Mesures.csv').open('w',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    w.writerow(['Coupe','Mesure HT','Axe','Position (m)','Départ (m)','Arrivée (m)','Clair (m)'])
    w.writerows(mesures)
assert abs(mesures[2][-1]-1.54)<.01 and abs(mesures[12][-1]-2.784)<.01
trajet=donnees['trajet_HT']
layers={'plan':('MURS_Z10_20',7),'table':('TABLES_Z9_744',8),'banc':('BANCS_Z9_43',9),
        'long':('COUPE_AA_Y3_49',7),'travers':('COUPE_BB_X15_45',7)}
for titre,groupes in [('Plan-XY',['plan','table','banc']),('Coupe-AA-XZ',['long']),('Coupe-BB-YZ',['travers'])]:
    doc=ezdxf.new('R2010',units=units.M)
    m=doc.modelspace()
    for k in groupes:
        calque,couleur=layers[k];doc.layers.add(calque,color=couleur)
        for l in traits[k]:
            m.add_lwpolyline(l,dxfattribs={'layer':calque})
    if 'plan' in groupes:
        doc.layers.add('CAMERA',color=30)
        m.add_lwpolyline([(x,y) for x,y,z in trajet],dxfattribs={'layer':'CAMERA'})
        doc.layers.add('AXES',color=4)
        for n,u,v in [('A',(10.28,3.49),(19.9,3.49)),('B',(15.45,1.2),(15.45,5.78))]:
            m.add_line(u,v,dxfattribs={'layer':'AXES'})
            for pt in (u,v):m.add_text(n,height=.165,dxfattribs={'layer':'AXES'}).set_placement(pt)
    zoom.extents(m)
    dest=out/(titre+'.dxf');doc.saveas(dest)
    test=ezdxf.readfile(dest)
    assert test.units==units.M and not test.audit().errors
    assert len(test.modelspace())==len(m)
    print(dest.name,len(m),'entités vérifiées, unité m')

