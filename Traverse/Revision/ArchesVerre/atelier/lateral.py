"""Largeurs relatives et altitude des clefs des quatre lancettes du bras nord."""
import numpy as np
import bpy
from mathutils import Vector
from ferrures import NORD

NOM='Transept nord • remplage, boudins et descentes'
SCELLE='msm_jours_nord'
VITRES=[59160,59729,60298,60867]
# Demi-largeurs, abscisses des axes et hauteur au-dessus de l'appui en m.
REPERES=[(.575,-2.5305,5.77),(.730,-.8935,6.025),(.730,.8935,6.025),(.575,2.5305,5.77)]


def transformation(p,j,exterieur=False):
    r,x,h=REPERES[j]
    a=(j-1.5)*1.687
    u=p.x-a
    # Les retours vers les axes de symétrie et les trois joints communs
    # conservent des points homologues sur les deux pierres.
    if not exterieur and (abs(abs(p.x)-3.755)<.0001 or abs(p.x)<.0001):
        return p
    if not exterieur and abs(abs(p.x)-1.687)<.0001:
        p.x=1.7895 if p.x>0 else -1.7895
        return p
    # Même largeur de tableau sur les piédroits. Les parements extérieurs
    # et les baguettes sont transportés avec le bord de l'ouverture.
    if abs(u)>.706:
        p.x=x+(r+abs(u)-.706)*(1 if u>0 else -1)
    else:
        p.x=x+u*r/.706
    if exterieur or abs(p.z-13.390)>.0003:
        p.z=7.258+(p.z-7.258)*h/6.025
    return p


def ajuster(nord,ext):
    m=nord.data
    assert len(m.polygons)==63073 and len(ext.data.vertices)==11772
    tr=nord.matrix_world.inverted()@ext.matrix_world
    inv=tr.inverted()
    journal=[]
    for j,face in enumerate(VITRES):
        plaque=m.polygons[face]
        assert len(plaque.vertices)==55
        start=face-502
        # Les deux écoinçons, leurs tores intérieurs puis la vitre.
        ids={i for p in m.polygons[start:face+1]for i in p.vertices}
        assert len(m.polygons[start].vertices)==31
        assert not any(i in ids for p in m.polygons[max(0,start-40):start]for i in p.vertices)
        for i in ids:
            a=m.vertices[i]
            a.co=transformation(a.co.copy(),j)
        for i in range(720*j,720*(j+1)):
            a=ext.data.vertices[i]
            p=tr@a.co
            assert abs(p.x-(j-1.5)*1.687)<.83 and 7.22<p.z<13.42 and 19.85<p.y<19.96
            a.co=inv@transformation(p,j,True)
        pts=np.array([m.vertices[i].co for i in plaque.vertices])
        largeur,_,hauteur=np.ptp(pts,axis=0)
        r,x,h=REPERES[j]
        assert abs(largeur-2*r)<.0001 and abs(hauteur-h)<.0001
        journal.append(dict(axe=x,largeur=round(largeur,4),hauteur=round(hauteur,4),sommets=len(ids)))
    return journal


def appliquer():
    bras=bpy.data.objects[NORD]
    ext=bpy.data.objects[NOM]
    if bras.get(SCELLE):return {'déjà fait':True}
    def normales(m):
        s=np.empty(3*len(m.polygons),dtype='f')
        m.polygons.foreach_get('normal',s)
        return s.reshape(-1,3)
    avant=[normales(o.data)for o in (bras,ext)]
    journal=ajuster(bras,ext)
    for o,n in zip((bras,ext),avant):
        m=o.data
        m.update()
        assert not m.validate()
        assert np.all((n*normales(m)).sum(axis=1)>-1.e-5)
    bras[SCELLE]=True
    return dict(baies=journal,largeur_avant=1.412,hauteur_avant=6.025)
