"""Dégager le plein cintre du collatéral sud derrière la porte du Saut-Gaultier."""
import sys
from pathlib import Path
from math import cos, sin, pi
import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"Construction"))
from espace import nef
from repere import CT,ST

BAIE="Bas-côté • fenêtres et voûtes d’arêtes.001"
RELEVES=("Abbatiale","Tribunes et bâtiments monastiques")
NOM="Passage • tableau de la fenêtre du collatéral sud"
# Repère centré sur la baie, au niveau des naissances du plein cintre.
REPERE=Matrix.Translation(Vector(nef(-26.7125,0,5.313))) @ Matrix(((CT,-ST,0,0),(ST,CT,0,0),(0,0,1,0),(0,0,0,1)))
RAYON=.969
N=20

def _coords(o,mat):
    a=np.empty((len(o.data.vertices),3),np.float32)
    o.data.vertices.foreach_get('co',a.ravel())
    m=np.asarray(mat)
    return a@m[:3,:3].T+m[:3,3]

def _triangles(o):
    m=o.data
    m.calc_loop_triangles()
    tri=np.empty((len(m.loop_triangles),3),np.int32)
    m.loop_triangles.foreach_get('vertices',tri.ravel())
    return tri

def _contacts(o,mat):
    p=_coords(o,mat)
    t=_triangles(o)
    v=(abs(p[:,0])<2.5)&(p[:,1]<-9.75)&(p[:,1]>-11.25)&(abs(p[:,2])<3.)
    t=t[v[t].any(1)]
    if not len(t):
        return 0,0
    bvh=BVHTree.FromPolygons(p,t,all_triangles=True)
    n=occulte=0
    for x in np.arange(-.84,.849,.04):
        for z in np.arange(-3.56,.86,.04):
            if x*x+max(z,0)**2>.86**2:
                continue
            n+=1
            if bvh.ray_cast(Vector((x,-10.033,z)), Vector((0,-1,0)),1.03)[0] is not None:
                occulte+=1
    return n,occulte

def _ouvrir(o):
    """Découpe des triangles du relevé au droit du tableau, sans toucher au vitrage."""
    mat=REPERE.inverted()@o.matrix_world
    inv=mat.inverted()
    p=_coords(o,mat)
    m=o.data
    _,avant=_contacts(o,mat)
    if not avant:
        return {"contacts_avant":0}
    # Les deux objets sont des fragments adjacents du même relevé triangulé.
    # Seuls les triangles locaux sont subdivisés. Une découpe identique sur les
    # deux fragments préserve le raccord de leurs arêtes communes.
    tri=_triangles(o)
    polys=np.empty(len(tri),np.int32)
    m.loop_triangles.foreach_get("polygon_index",polys)
    lo,hi=p[tri].min(1),p[tri].max(1)
    ids=np.where((lo[:,0]<RAYON)&(hi[:,0]>-RAYON)&(lo[:,1]<-10.18)&(hi[:,1]>-10.8)&
                 (lo[:,2]<RAYON)&(hi[:,2]>-2.))[0]
    bm=bmesh.new()
    try:
        bm.from_mesh(m)
        bm.faces.ensure_lookup_table()
        lot=set(bm.faces[int(i)] for i in np.unique(polys[ids]))
        touches={v for f in lot for v in f.verts}
        plans=[((1,0,0),RAYON),((-1,0,0),RAYON),((0,0,-1),2.),((0,1,0),-10.18),((0,-1,0),10.8)]
        for k in range(N):
            a=(k+.5)*pi/N
            plans.append(((cos(a),0,sin(a)), RAYON*cos(pi/(2*N))))
        for normale,d in plans:
            n=Vector(normale)
            point=inv@(d*n)
            normal=mat.to_3x3().transposed()@n
            normal.normalize()
            geom=lot|{e for f in lot for e in f.edges}|{v for f in lot for v in f.verts}
            r=bmesh.ops.bisect_plane(bm,geom=list(geom),dist=1.e-6,plane_co=point,plane_no=normal)
            touches.update(v for v in r['geom'] if isinstance(v,bmesh.types.BMVert))
            lot={f for f in r['geom'] if isinstance(f,bmesh.types.BMFace) and f.is_valid and
                 (f.calc_center_median()-point).dot(normal)<1.e-6}
        sup=len(lot)
        bmesh.ops.delete(bm,geom=list(lot),context='FACES')
        ngons=list({f for v in touches if v.is_valid for f in v.link_faces if len(f.verts)>3})
        if ngons:
            bmesh.ops.triangulate(bm,faces=ngons)
        # Les coupes successives peuvent laisser une languette sous le mm²
        # sur une seule ligne UV. Garder sa couleur et sa continuité à
        # l’échelle de la texture, sans aplatir la projection du triangle.
        reprises=0
        for f in {f for v in touches if v.is_valid for f in v.link_faces}:
            if len(f.verts)!=3 or not 1.e-7<f.calc_area()<1.e-6:continue
            for uv in bm.loops.layers.uv.values():
                a,b,c=[l[uv].uv for l in f.loops]
                if abs((b-a).cross(c-a))<2.e-11 and (c-a).length>.0001:
                    e=(c-a).normalized()
                    b+=Vector((-e.y,e.x))*.000001
                    reprises+=1
        bm.to_mesh(m)
        m.update()
    finally:
        bm.free()
    n,apres=_contacts(o,mat)
    return dict(sondes=n,contacts_avant=avant,contacts_apres=apres,fragments_retires=sup,reprises_uv=reprises)

def _tableau(baie):
    """Le nu du relevé est en saillie de 25 à 45 cm sur le parement construit."""
    import pierre
    rng=pierre.R.getstate()
    try:
        pierre.R.seed(1845)
        m=pierre.Work()
        # Même granit, chaux et taille des voussoirs que dans la nef.
        y,arriere=-10.622,-10.114
        interieur,epaisseur=.896,.225
        pierre.voussoirs(m,0,y,arriere,0,interieur,interieur,epaisseur)
        for signe in (-1,1):
            a,b=sorted([interieur*signe,(interieur+epaisseur)*signe])
            m.box(a+.009,b-.009,y+.011,arriere-.012,-3.593,0,pierre.LIME)
            for z,h in zip(pierre.courses(-3.593,0,11),pierre.courses(-3.593,0,11)[1:]):
                m.box(a,b,y+.0015*sin(z*19),arriere,z+.004,h-.004)
        m.box(-1.165,1.165,y-.026,arriere,-3.752,-3.596)
        cadre=m.obj(baie.users_collection[0],NOM,list(baie.data.materials)[:2])
        # Le bord de la circulation est à -10,509 m. Encastrer le bas
        # du tableau et son appui, puis revenir au nu du relevé en hauteur.
        for v in cadre.data.vertices:
            x0,y0,z0=v.co
            if y0< -10.45 and z0< -2.9:
                t=min(1.,max(0.,(-2.90-z0)/.49))
                v.co.y+=.174*t
        cadre.data.update()
        cadre.matrix_world=REPERE
        cadre.data.shade_smooth()
        cadre.data.set_sharp_from_angle(angle=.63)
        return len(cadre.data.polygons)
    finally:
        pierre.R.setstate(rng)

def _joint(o):
    # Le lit de chaux du portail mord sur les deux baies à sa droite.
    # Sa cote supérieure doit rester sous les vitrages qui commencent à 1,72 m.
    from baies import coords, BASE, CENTRE
    p=coords(o)
    x,y,z=p.T
    ids=np.flatnonzero(((abs(x+21.6824)<.001)|(abs(x+29.9475)<.001))&
                       ((abs(y+9.959)<.001)|(abs(y+10.094)<.001))&(abs(z-2.43)<.001))
    if len(ids)!=4:raise ValueError('Joint du portail non identifié')
    for i in ids:
        p[i,2]=1.697
        o.data.vertices[int(i)].co=o.matrix_world.inverted()@Vector(p[i]@BASE.T+CENTRE)
    # Le trumeau dépasse de 41 mm dans le vitrage de l'imposte.
    # Conserver son axe, sa profondeur et le contact avec les deux vantaux.
    haut=np.flatnonzero((abs(x+32.4375)<.116)&(abs(z-3.687)<.0001)&
                        ((abs(y+9.24703)<.0001)|(abs(y+10.61803)<.0001)))
    if len(haut)!=4:raise ValueError('Sommet du trumeau non identifié')
    for i in haut:
        p[i,2]=3.644
        o.data.vertices[int(i)].co=o.matrix_world.inverted()@Vector(p[i]@BASE.T+CENTRE)
    o.data.update()
    return {'joint':len(ids),'trumeau':len(haut)}

def appliquer():
    scene=bpy.context.scene
    if scene.objects.get(NOM) or not scene.objects.get(BAIE):
        return {}
    bilan={}
    for nom in RELEVES:
        if scene.objects.get(nom):
            bilan[nom]=_ouvrir(scene.objects[nom])
    if any(v["contacts_avant"] for v in bilan.values()):
        bilan["faces_tableau"]=_tableau(scene.objects[BAIE])
    portail=scene.objects.get('Portail sud de l’abbatiale • trumeau et archivoltes')
    if portail:bilan["joint_portail"]=_joint(portail)
    return bilan
