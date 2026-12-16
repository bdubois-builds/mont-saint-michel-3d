"""Données communes aux planches, à l'atlas et au dessin d'échange."""
from pathlib import Path
import csv, json, math
D=Path(__file__).resolve().parents[1]
def charger(n):return json.loads((D/(n+'.json')).read_text())
def liste(n):
    with (D/(n+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def nb(v,p=2):return f'{float(v):.{p}f}'.replace('.',',').replace('-','−')
data=charger('Intersections');cp=data['coupes'];mes=liste('Stations');cam=liste('Camera')
cal=charger('Calage');controle=charger('Verification');trajet=charger('Trajet')
axes='ABCDEFGH'
def lignes(k):return [m for m in mes if m['Coupe']==k]
def niveau(id):
    n=data['noms'][id]
    return 'TC' if n.startswith('TC •') else 'MV' if n.startswith('MV •') else 'PM'
def traits(k):
    for id,bloc in cp[k]['blocs']:
        for trait in bloc:yield niveau(id),trait
def plan(k,y):
    m=cp[k]
    return m['x']-(y-m['y'])*math.tan(m['angle']),y
def chainage(k):
    ligne=data['ligne'];d=data['distances'];m=cp[k];t=math.tan(m['angle'])
    for i,(p,q) in enumerate(zip(ligne,ligne[1:])):
        a=(m['x']-p[0]+(m['y']-p[1])*t)/(q[0]-p[0]+(q[1]-p[1])*t)
        if -.00001<a<1.00001:return d[i]+a*(d[i+1]-d[i])
    raise ValueError(k)
def dxf():
    import ezdxf
    out=D/'Plans';out.mkdir(exist_ok=True)
    for k,m in cp.items():
        doc=ezdxf.new('R2010',units=6);ms=doc.modelspace()
        for nom,index in dict(PM=7,MV=164,TC=24,AXES=8,COTES=155,CAMERA=32,DEVELOPPE=94,HYPOTHESES=1).items():
            doc.layers.add(nom,color=index)
        def poly(pts,l):ms.add_lwpolyline(pts,dxfattribs={'layer':l})
        def text(n,x,y,h=.14,l='COTES'):ms.add_text(n,height=h,dxfattribs={'layer':l}).set_placement((x,y))
        for l,p in traits(k):poly(p,l)
        x0,y0,x1,y1=m['rect']
        if k=='Plan':
            poly(data['ligne'],'DEVELOPPE')
            poly([(float(c['X']),float(c['Y'])) for c in cam],'CAMERA')
            for j in axes:
                poly([plan(j,y0),plan(j,y1)],'AXES')
                text(j,plan(j,y1)[0],y1+.1,.23)
            for i,(f,b) in enumerate(cal.items()):
                x,y=b['corrige']
                ms.add_circle((x,y),.229,dxfattribs={'layer':'HYPOTHESES'})
                text(f,-4.5+i*1.4,3.94-.49*i,.115,'HYPOTHESES')
                poly([(-4.5+i*1.4,3.88-.49*i),(x,y)],'HYPOTHESES')
        elif k=='Profil':
            for j in axes:
                pos=chainage(j);poly([(pos,y0),(pos,y1)],'AXES');text(j,pos,y1+.08,.22)
        else:
            for v in lignes(k):
                a,b=map(float,[v['Limite_sud'],v['Limite_nord']]);z=float(v['Sol']);h=float(v['Hauteur_sur_sol'])
                c=(a+b)/2 if k in 'AD' else 0
                for x in (a,b):poly([(x,.94),(x,1.06)],'COTES')
                poly([(a,1),(b,1)],'COTES');poly([(c,z),(c,z+h)],'COTES')
                text(nb(v['Largeur_1m'],3),(a+b)/2-.24,.73,.115)
                text(nb(h,3),c+.1,1.37,.115)
            text('S',x0,-.43);text('N',x1-.15,-.43)
        if k!='Plan':poly([(x0,0),(x1,0)],'AXES')
        text(k+'   '+m.get('titre','')+'    /    m',x0,y1+.57,.23)
        p=out/(k+'.dxf');doc.saveas(p)
        relu=ezdxf.readfile(p)
        assert relu.units==6 and not relu.audit().errors
        assert len(relu.modelspace())==len(ms)
        print(p.name,len(ms))
if __name__=='__main__':dxf()
