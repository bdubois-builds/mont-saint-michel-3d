"""Dépose ciblée du logis V37. Le corps de garde et les arcades de la cour restent en place."""
import bpy,bmesh,json
from mathutils import Matrix
from ouvrage import Ouvrage,R
import matieres,facades,couvertures
CLE='Fanils • extérieur V38'
anciens=('107   Maison','Baies   ·   Maison.053','Vitrage et détails · Baies   ·   Maison.053',
         'Couverture · 107   Maison','Couverture · Baies   ·   Maison.053','Fanils • souches de cheminée du logis',
         'Logis des Fanils • encadrements, bandeaux et chaînes','Souches de cheminée • bourg')
def deposer(o):
    assert not o.library,o.name
    if o.data.library or o.data.users>1:o.data=o.data.copy()
    bm=bmesh.new()
    bm.from_mesh(o.data)
    n=len(bm.faces)
    rep=Matrix(((R,-R,0,0),(R,R,0,124),(0,0,1,0),(0,0,0,1)))@o.matrix_world
    # Ne jamais transformer le reste des souches du bourg.
    if o.name==anciens[-1]:
        def ancien(x,y,z):return (-17<x<-12 or 1.8<x<3.22) and 5<y<9
        a=[f for f in bm.faces if ancien(*(rep@f.calc_center_median()))]
    else:
        bm.transform(rep)
        def ancien(x,y,z):return y<6.704-.0001 or x>5.967+.0001 and y<10.02-.0001 or x<-11.3-.0001 and z>14.57+.0001 or 1.75<x<3.1 and y<8.5 and z>21.3 or 18.72<x and 10.019<y<22.9 and 14.57<z<21.312 and o.name in (anciens[0],anciens[1],anciens[2],anciens[6])
        if o.name in (anciens[0],anciens[3],anciens[6]):
            for j,w in [(1,6.704),(1,10.02),(0,5.967),(0,-11.3),(2,14.57),(1,22.9),(0,18.72),(2,21.312)]:
                p=[0.,0.,0.];p[j]=w
                v=[0.,0.,0.];v[j]=1.
                bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.00001,plane_co=p,plane_no=v)
        a=[f for f in bm.faces if ancien(*f.calc_center_median())]
        bm.transform(rep.inverted())
    assert 0<len(a)<len(bm.faces),(o.name,len(a),len(bm.faces))
    bmesh.ops.delete(bm,geom=a,context='FACES')
    bm.normal_update();bm.to_mesh(o.data);bm.free()
    o.data.update()
    return dict(source=n,retirees=len(a),conservees=len(o.data.polygons))
def appliquer(s):
    if CLE in s:return json.loads(s[CLE])
    bpy.context.view_layer.update()
    decoupes={n:deposer(s.objects[n]) for n in anciens}
    coll=bpy.data.collections.new('Les Fanils • côté grève V38')
    s.collection.children.link(coll)
    C=Ouvrage(coll,matieres.composer())
    facades.arc(C);facades.talus(C);facades.fenetrer(C);couvertures.ouest(C);couvertures.toit(C)
    # La pierre du mur latéral emploie le même grain que le socle. On préserve ses deux embrasures.
    garde=s.objects['Porte des Fanils • corps de garde']
    assert 'moellons' in garde.material_slots[0].material.name
    garde.material_slots[0].link='OBJECT'
    garde.material_slots[0].material=C.mats['mur']
    lots=C.rendre()
    stats=dict(lots=lots,**C.recensement,decoupes=decoupes)
    s[CLE]=json.dumps(stats,ensure_ascii=False,sort_keys=True)
    return stats
