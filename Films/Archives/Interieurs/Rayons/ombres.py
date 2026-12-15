"""Distances parcourues dans le soleil depuis les baies du sud du réfectoire."""
from pathlib import Path
import sys,math,json,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np
import jour
from reglages import fixer,soleil
MINIMUM=(18.,-37.,-.5)
MAXIMUM=(88.,10.,26.)
def obstacles(s,dg,M):
    sommets, faces = [], []
    total = 0
    for item in s.objects:
        if (item.type != 'MESH' or item.hide_render or not item.visible_shadow
                or item.name.startswith(('Atmosphère','Pleine mer','Brume','Ciel'))):
            continue
        obj=item.evaluated_get(dg)
        mat=M.inverted()@obj.matrix_world
        boite=np.array([mat@Vector(v) for v in obj.bound_box])
        if (boite.min(0) > MAXIMUM).any() or (boite.max(0) < MINIMUM).any():continue
        mesh=obj.data
        if not mesh.vertices:continue
        xyz = np.empty((len(mesh.vertices), 3), 'f')
        mesh.vertices.foreach_get('co', xyz.ravel())
        xyz = xyz @ np.array(mat.to_3x3()).T + np.array(mat.translation)
        tri = np.empty((len(mesh.loop_triangles), 3), 'i')
        mesh.loop_triangles.foreach_get('vertices', tri.ravel())
        mt = np.empty(len(tri), 'i')
        mesh.loop_triangles.foreach_get('material_index', mt)
        opaque = np.array([not m or not m.name.startswith(('Verre', 'Grisaille','Réfectoire • grisaille'))
                           for m in mesh.materials] or [True])
        garder = opaque[mt]
        for axe in range(3):
            valeurs = xyz[:, axe][tri]
            garder &= (valeurs.min(1) <= MAXIMUM[axe]) & (valeurs.max(1) >= MINIMUM[axe])
        tri = tri[garder]
        if not len(tri):continue
        idx, table = np.unique(tri.ravel(), return_inverse=True)
        sommets.append(xyz[idx])
        faces.append(table.reshape(-1, 3) + total)
        total += len(idx)
    print(len(faces), 'objets,', sum(map(len, faces)), 'triangles', flush=True)
    return BVHTree.FromPolygons(np.vstack(sommets).tolist(),np.vstack(faces).tolist(), all_triangles=True)
def calcul():
    bpy.ops.wm.open_mainfile(filepath=str(Path(sys.argv[1]).resolve()),use_scripts=False,load_ui=False)
    s=bpy.context.scene;s.frame_set(398)
    fixer(s);soleil(s,'VM');jour.regler(s)
    o=s.objects['Mur sud et chaire • réfectoire']
    M=o.matrix_world
    dg=bpy.context.evaluated_depsgraph_get()
    arbre=obstacles(s,dg,M)
    for tag,direction in [('sud',(-.17,1.,-.74)),('est',(-1.,.19,-.407))]:
        v=Vector(direction).normalized()
        if tag=='sud':
            ouvertures=[(50.67-(j+.5)*28.76/27,-3.101,2.67 if j in (8,9) else 1.981,5.243,5.502,.372) for j in range(27)]
        else:ouvertures=[(51.829,y,2.179,7.74,8.218,.876) for y in (.475,6.525)]
        tableau=np.zeros((len(ouvertures),192,48),'f')
        for j,(x,y,a,b,h,l) in enumerate(ouvertures):
            for iz,z in enumerate(np.linspace(a,h,192)):
                for ix,w in enumerate(np.linspace(-l/2,l/2,48)):
                    if z>b+(h-b)*max(0.,1-(abs(w)*2/l)**1.55)**.5:continue
                    pt=Vector((x+w,y,z)) if tag=='sud' else Vector((x,y+w,z))
                    if arbre.ray_cast(pt-.0006*v,-v,37.)[0] is not None:continue
                    distance=arbre.ray_cast(pt+.0006*v,v,26.)[3]
                    tableau[j,iz,ix]=26. if distance is None else distance
        print(tag,tuple(v),[(j,int((t>2).sum()),round(float(t.max()),2))for j,t in enumerate(tableau) if t.any()])
        np.save(tag+'.npy',tableau)
        Path(tag+'.json').write_text(json.dumps(dict(matrice=[list(r) for r in M],direction=list(v),ouvertures=ouvertures)))
if __name__=='__main__': calcul()
