"""Raccorder localement le tracé ancien de la tour Gabriel au parement détaillé."""
import numpy as np
import bpy
from mathutils import Vector

# Retrait en X, en mètres, au droit du coude sud-est. La limite nord conserve
# le retour du bâtiment. La variation en X préserve l'ordre des deux parements.
PROFIL = ((-57.1,0.),(-56.0,1.2),(-54.,3.64),(-53.,3.64),(-52.45,3.31),
          (-52.,2.68),(-51.54,1.62),(-51.,.60),(-50.5,0.))


def appliquer():
    scene=next((s for s in bpy.data.scenes if 'Tours, échauguettes et clochetons' in s.objects),None)
    if scene is None:
        return {}
    premiere=bpy.context.window.scene
    try:
        if scene!=premiere:
            bpy.context.window.scene=scene
            bpy.context.view_layer.update()
        return recaler(scene)
    finally:
        if scene!=premiere:
            bpy.context.window.scene=premiere


def recaler(scene):
    ret={}
    for nom in ('Tours, échauguettes et clochetons','Moellons • Tours, échauguettes et clochetons'):
        ob=scene.objects.get(nom)
        if ob is None or ob.get('msm_retrait_gabriel'):
            continue
        m=ob.data
        mat=np.array(ob.matrix_world)
        loc=np.empty((len(m.vertices),3),'f')
        m.vertices.foreach_get('co',loc.ravel())
        co=loc@mat[:3,:3].T+mat[:3,3]
        x,y,z=co.T
        fenetre=(x>-115.)&(x<-100.)&(y>-57.1)&(y<-50.5)&(z>8.01)&(z<19.55)
        if not fenetre.any():
            continue
        # Les deux rangées d'un même mur doivent rester d'aplomb, pieds inclus.
        zone=(x>-115.)&(x<-100.)&(y>-57.1)&(y<-50.5)&(z<19.55)
        retrait=np.interp(y,*zip(*PROFIL))*np.clip((x+115.)/6.,0.,1.)*zone
        indices=np.flatnonzero(retrait>1e-6)
        if not len(indices):
            continue
        origine=np.array(co[indices])
        origine[:,0]-=retrait[indices]
        loc[indices]=(origine-mat[:3,3])@np.linalg.inv(mat[:3,:3]).T
        # Préserver la densité horizontale d'un parement vertical après le retrait.
        couche=m.uv_layers.active
        if couche and nom.startswith('Tours,'):
            for f in m.polygons:
                if len(f.vertices)!=4 or not any(retrait[i]>1.e-6 for i in f.vertices):
                    continue
                ids=list(f.vertices)
                if np.ptp(co[ids,2])<.25:
                    continue
                pts=loc[ids]@mat[:3,:3].T+mat[:3,3]
                a=np.linalg.norm(co[ids,:2]-co[ids[0],:2],axis=1).max()
                b=np.linalg.norm(pts[:,:2]-pts[0,:2],axis=1).max()
                if a<.001 or b<.001:
                    continue
                u=couche.data[f.loop_start].uv.x
                for k in f.loop_indices:
                    tex=couche.data[k].uv
                    tex.x=u+(tex.x-u)*b/a
        m.vertices.foreach_set('co',loc.ravel())
        m.update()
        ob['msm_retrait_gabriel']=True
        ret[nom]={'sommets':len(indices),'max_m':round(float(retrait.max()),3)}
    if ret:
        bpy.context.view_layer.update()
        for o in ('Tours, échauguettes et clochetons','Tour Gabriel • moulin et couronnement'):
            obj=scene.objects[o]
            inv=obj.matrix_world.inverted()
            hit,p,_,_=obj.ray_cast(inv@Vector((-96.278,-53.009,16.737)),inv.to_3x3()@Vector((-.988,.156,.14)))
            assert hit
            ret['axe_'+o]=[round(float(t),3) for t in obj.matrix_world@p]
    return ret
