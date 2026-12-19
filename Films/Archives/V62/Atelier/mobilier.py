"""Déplacements rigides du mobilier au droit des passages V61.
Les quatre potées et les deux pots du kit conservent leurs bouquets.
Le porte-menu est adossé à la façade, pas posé au niveau du sol.
"""
from mathutils import Vector as V, Matrix
import numpy as np

PUPITRE='Signalétique muette   ·   placette du Grand Degré, pupitre'
POTEES='V24 • 07   Potées au seuil et au calvaire'
ORIGINES=np.array([[94.65,-21.10,27.617],[94.13,-21.61,27.614],
                   [93.56,-20.87,27.616],[93.94,-20.39,27.617]])

# Le plateau horizontal attenant au calvaire a été sondé sur des disques de 16 cm.
# Les pots restent avec leurs bouquets, sur le granite à la cote 27,6218.
CIBLES=((95.077,-20.467,27.621),(94.680,-20.059,27.621),
        (94.254,-20.049,27.621),(95.078,-20.033,27.621))
OBJETS=(
    ('pot-fleurs • 14',(93.80017,-91.37788,8.26063), (93.65,-91.69,8.364)),
    ('pot-fleurs • 15',(93.82083,-90.05529,8.00029), (93.90,-89.94,8.058)),
    # Recul de 31 cm suivant la tangente réelle du trumeau.
    ('porte-menu • 13',(103.53291,-63.02894,11.27406),(103.55434,-63.33820,11.27406)),
    (PUPITRE,(57.4135,66.442,38.6704),(56.53,66.33,38.704)),
)

def calages(a):
    # Plots horizontaux sur le sol en pente. L'encastrement évite les semelles flottantes.
    import bpy
    from math import radians,cos,sin,tau
    from cours import Lot, Z
    mat=next((m for m in bpy.data.materials if m.name=='V60 • Cours • Granit'),None)
    if not mat:
        from cours import palette
        mat=palette()['Granit']
    g=Lot(a.coll,{'Granit':mat},'Calages',6203)
    g.nom='V62 • Appuis en granit des pots et du pupitre'
    for _,_,pt in OBJETS[:2]:
        p=V(pt)
        g.section([[p+V((r*cos(i*tau/18),r*sin(i*tau/18),z)) for i in range(18)]
                   for r,z in ((.187,-.19),(.187,-.012),(.177,.001))],'Granit')
    angle=radians(85+14.596)
    d=V((cos(angle),sin(angle),0))
    e=Z.cross(d)
    for i in (-1,1):
        g.bloc(V(OBJETS[-1][2])+d*(i*.52)-Z*.056,d,e,.115,.441,.114,'Granit',.006)
    o=g.former()
    if 'V60_origine' in o:del o['V60_origine']
    o['V62_origine']='Calages proposés sur le profil de rue V61'


def partager(xyz):
    # Les pots sont disjoints. L'appartenance de chaque face est validée avant copie.
    d=np.linalg.norm(xyz[:,None,:2]-ORIGINES[None,:,:2],axis=2)
    return d.argmin(axis=1)

def construire(a):
    points=[];detail=[]
    def enregistrer(nom,p,q):
        points.append(list(q))
        detail.append(dict(objet=nom,origine=list(p),ancrage=list(q),
                           translation_m=round((q-p).length,4)))
    for n,point,cible in OBJETS:
        ob=a.local(n)
        origine=V(point)
        q=V(cible)
        from math import radians
        rotation=Matrix.Rotation(radians(85),4,'Z') if n==PUPITRE else Matrix.Identity(4)
        assert not ob.parent
        ob.matrix_world=Matrix.Translation(q)@rotation@Matrix.Translation(-origine)@ob.matrix_world
        enregistrer(n,origine,q)
        if n==PUPITRE:detail[-1]["rotation_z_deg"]=85
    o=a.local(POTEES)
    mesh=o.data
    v=np.array([o.matrix_world@p.co for p in mesh.vertices])
    idx=partager(v)
    assert all(len(set(idx[list(p.vertices)]))==1 for p in mesh.polygons)
    inv=o.matrix_world.inverted().to_3x3()
    for i,(p,q) in enumerate(zip(ORIGINES,CIBLES)):
        t=inv@V(np.subtract(q,p))
        for j in np.where(idx==i)[0]:
            mesh.vertices[int(j)].co+=t
        enregistrer(POTEES+' / '+str(i+1),V(p),V(q))
    mesh.update()
    calages(a)
    # Les deux potelets génériques coïncident avec les nouvelles bornes V43.
    postes=[]
    for i,y in enumerate((25.60,27.20)):
        nom=f"potelet • parvis du Châtelet 01-{i}"
        ob=a.obj(nom)
        assert ob.instance_collection and (ob.matrix_world.translation.xy-V((51.70,y))).length<.001
        points.append(list(ob.matrix_world.translation));postes.append(nom)
        a.retirer(nom)
    return dict(points=points,detail=detail,doublons=postes)
