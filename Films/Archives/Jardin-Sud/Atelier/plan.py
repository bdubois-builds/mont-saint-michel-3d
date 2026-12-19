"""Contours directement extraits des maillages pour le plan et le DXF local de contrôle."""
from vues import *
from terrasse_sud import COL,local

def relever():
    bpy.ops.wm.open_mainfile(filepath=str(D/'Modele'/'Jardin-Sud.blend'),load_ui=False,use_scripts=False)
    col=bpy.context.scene.collection.children[COL]
    o=col.objects['Sud • Pré, quatre dégagements et deux allées']
    pts=o.data.vertices
    assert len(pts)==481*138
    def xyz(i,j):return o.matrix_world@pts[i*138+j].co
    def trace(j):return [tuple(xyz(i,j)) for i in range(481)]
    def anneaux(nom):
        o=col.objects['Sud • '+nom];m=o.data
        return [[tuple(o.matrix_world@m.vertices[i].co) for i in f.vertices] for f in m.polygons
            if len(f.vertices)==8 and f.normal.z>.95]
    r={'GAZON':[trace(19)+trace(119)[::-1]],'SABLE':[trace(0)+trace(17)[::-1]],
       'PASSAGE':[trace(121)+trace(137)[::-1]],'COURONNEMENT':anneaux('Dalles du couronnement'),
       'BANCS':[max(anneaux('Banc %d • dalle et deux sommiers'%i),key=lambda t:t[0][2]) for i in range(1,5)]}
    assert len(r['BANCS'])==4
    ch=col.objects['Sud • Chaperons à coupe commune']
    vs=[tuple(ch.matrix_world@v.co) for v in ch.data.vertices]
    r['DESSUS']=[[vs[i+j]for j in (4,5,13,12)] for i in range(0,len(vs),16)]
    sol=col.objects['Sud • Clos • lit de terre et joints végétalisés']
    r['CLOS']=[[tuple(sol.matrix_world@sol.data.vertices[i].co) for i in (4,5,6,7)]]
    fleurs=col.objects['Sud • Clos • cinq bordures en pierre']
    r['PARTERRES']=[[tuple(fleurs.matrix_world@fleurs.data.vertices[i].co) for i in f.vertices]for f in fleurs.data.polygons if f.area>1 and f.normal.z>.85]
    assert len(r['PARTERRES'])==5
    return r

if __name__=='__main__':
    r=relever()
    t={n:[[[round(v,4) for v in local(*p)]for p in contour]for contour in c]for n,c in r.items()}
    (D/'Mesures'/'contours_uvz.json').write_text(json.dumps(t,separators=(',',':'))+'\n')
    print({k:len(v)for k,v in r.items()})
