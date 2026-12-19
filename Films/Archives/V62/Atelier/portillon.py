"""Portillon des jardins ouvert vers l’intérieur, au droit des deux piles V29.
Position ouverte proposée pour la visite, à partir des matériaux et des appuis
du modèle. Les montants et la cour basse restent à leur place.
"""
import bmesh
import numpy as np
from math import sin,cos,radians
from mathutils import Vector
from scipy.interpolate import PchipInterpolator
from cours import Lot,X,Y,Z
from voirie import fin

V29='V29 • Pelouse, glacis et cour des jardins'
V32='V32 • 12 • Portillon, pentures et loquet'

def voie(r):
    assert r['id']=='w1106362179'
    p=np.array(r['xyz'])
    y=p[:,1]
    # Conserver les cotes et les deux bouts du chemin, recentrer le passage sur
    # le milieu de la baie, redevenir tangent à la pente du chemin de chaque côté.
    profil=np.array([(57.83,0),(58.68,.034),(59.27,.205),(59.80,.359),
                      (60.27,.552),(60.60,.606),(61.04,.535),
                      (61.54,.365),(62.04,.243),(62.96,0)])
    p[:,0]+=PchipInterpolator(*profil.T)(np.clip(y,*profil[[0,-1],0]))
    return p.round(5).tolist()

def retirer_grille(ob):
    # Supprimer seulement le fer de la fermeture, y compris la main courante
    # continue. Le maillage porte aussi le sol, les piliers et la végétation.
    m=ob.data
    bm=bmesh.new()
    bm.from_mesh(m)
    fer={i for i,t in enumerate(m.materials) if t and t.name.startswith('Montée 29 • Fer')}
    def situe(v):
        x,y,z=ob.matrix_world@v.co
        return 58.43<x<60.13 and 60.21<y<60.33 and 38.25<z<39.12
    faces=[f for f in bm.faces if f.material_index in fer and all(situe(v) for v in f.verts)]
    nb=len(faces)
    assert nb>40,nb
    avant=len(bm.faces)
    bmesh.ops.delete(bm,geom=faces,context='FACES')
    assert len(bm.faces)==avant-nb
    bm.to_mesh(m)
    bm.free()
    m.update()
    return nb

def vantail(g,cote):
    # Gonds dans le flanc de la pile et deux paumelles libres de tourner.
    i=cote
    gond=Vector((59.28-i*.47,60.27,38.407))
    alpha=radians(88)
    d=X*(i*cos(alpha))-Y*sin(alpha)
    n=-Z.cross(d)*i
    L=.447
    def p(x,z,r=0):return gond+x*d+z*Z+r*n
    for z in (.097,.477):
        t=gond+Z*z
        g.tige(t-i*.176*X,t,.015,'Fonte',n=10)
        g.tige(t-Z*.035,t+Z*.074,.012,'Clou',n=10)
        g.tige(t+Z*.012,t+Z*.055,.024,'Fonte',n=12)
        g.bloc(p(.077,z+.034),d,n,.151,.028,.032,'Fer',.003)
        g.bloc(t-i*.097*X,X,Y,.037,.070,.107,'Fonte',.004)
    for z in (.068,.552):
        g.bloc(p(L/2+.010,z),d,n,L-.008,.030,.033,'Fer',.002)
    for x in (.036,L):
        g.bloc(p(x,.306),d,n,.030,.027,.595,'Fonte',.003)
    for j in range(1,5):
        x=.036+j*(L-.036)/5
        g.tige(p(x,.062),p(x,.599),.009,'Fer',n=10)
        g.tige(p(x,.587),p(x,.606),.014,'Fonte',fin=.007,n=10)
    g.tige(p(.036,.132,.018),p(L,.536,.018),.010,'Fer',n=10)
    for x,z in ((.036,.132),(L,.536),(.036,.551),(L,.068)):
        g.tige(p(x,z,.014),p(x,z,.031),.010,'Clou',fin=.007,n=10)
    # Verrou tiré contre un seul vantail. Gâche en regard sur le second.
    if i==1:
        g.bloc(p(.358,.447,.017),d,n,.195,.014,.072,'Fonte',.003)
        for x in (.300,.400):
            g.bloc(p(x,.45,.035),d,n,.020,.034,.040,'Fer',.003)
        g.tige(p(.255,.45,.036),p(.448,.45,.036),.010,'Clou',n=10)
        g.tige(p(.351,.45,.036),p(.351,.491,.036),.008,'Clou',n=10)
    else:g.bloc(p(L,.45,.029),d,n,.028,.039,.040,'Fer',.003)
    return list(gond)

def construire(a):
    maison=a.murs(V29)
    ferrure=a.obj(V32)
    def mat(ob,prefixe):
        return next(t for t in ob.data.materials if t and t.name.startswith(prefixe))
    mats={'Fer':mat(maison,'Montée 29 • Fer'),'Fonte':mat(ferrure,'V32 · Fonte'),
          'Clou':mat(ferrure,'V32 · Clou')}
    nb=retirer_grille(maison)
    a.retirer(V32)
    gonds=[]
    nf=0
    for c in (1,-1):
        g=Lot(a.coll,mats,'',6221+c)
        g.nom='V62 • Portillon du jardin • vantail '+('ouest' if c==1 else 'est')
        gonds.append(vantail(g,c))
        nf+=fin(g)
    return dict(gonds=gonds,angle_ouverture_deg=88,faces_fer_retires=nb,faces=nf,
                points=[[59.28,60.27,38.68]])
