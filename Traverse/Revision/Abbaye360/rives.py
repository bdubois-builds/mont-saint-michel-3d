"""Nettoyage réversible de la photogrammétrie derrière les garde-corps et les arcs neufs."""
import bpy
import numpy as np
from baies import coords
from arcades import _table
from arcs_boutants import BORD

def composantes(m,points,visible):
    # Les coutures UV d'un même bloc peuvent dupliquer les sommets du relevé.
    m.calc_loop_triangles()
    triangles=_table(m.loop_triangles,'vertices',3)
    tr=triangles[visible[_table(m.loop_triangles,'polygon_index')]]
    _,index=np.unique(np.rint(points*1000).astype(np.int32),axis=0,return_inverse=True)
    index=index.ravel()
    g=index[tr]
    root=np.arange(index.max()+1)
    while len(g):
        a=root[g]
        sel=np.ptp(a,axis=1)>0
        if not sel.any():break
        g=g[sel]
        a=a[sel]
        np.minimum.at(root,a.ravel(),np.repeat(a.min(1),3))
        root=root[root]
    sommets=root[index]
    groupes=sommets[_table(m.loops,'vertex_index')[_table(m.polygons,'loop_start')]]
    return groupes,sommets

def appliquer():
    bilan={}
    for nom in ('Merveille','Abbatiale'):
        o=bpy.context.scene.objects[nom]
        m=o.data
        if m.attributes.get('Rive 360'):continue
        attribut=m.attributes['Chœur']
        masque=_table(attribut.data,'value',1,np.bool_)
        p=coords(o)
        groupes,sommets=composantes(m,p,~masque)
        x,y,z=p.T
        # Isolats déconnectés au-dessus de la terrasse des chapelles.
        ids=[]
        for k in np.unique(sommets[(x>-.18)&(x<27.)&(abs(y)<14.7)&(z>11.3)&(z<18.1)]):
            f=(groupes==k)&~masque
            if not 0<f.sum()<160:continue
            a,b,c=p[sommets==k].T
            if a.min()>-.65 and a.max()<27.1 and abs(b).max()<14.8 and c.min()>11.27 and c.max()<18.1:
                ids.append(k)
        parasite=np.isin(groupes,ids)&~masque
        # La tranche haute de l'ancienne balustrade recoupe le nouveau garde-corps.
        # Respecter les contreforts et la maçonnerie en dessous de la rive.
        starts=_table(m.polygons,'loop_start')
        v=_table(m.loops,'vertex_index')
        centres=np.add.reduceat(p[v],starts,axis=0)/_table(m.polygons,'loop_total')[:,None]
        x,y,z=centres.T
        zone=(~masque)&(x>-.10)&(x<27.2)&(z>10.34)&(z<13.15)&(np.abs(y)<14.5)
        pts=centres[zone,:2]
        contour=np.asarray(BORD)
        ecart=np.full(len(pts),np.inf)
        dedans=np.zeros(len(pts),bool)
        for a,b in zip(contour,np.roll(contour,-1,axis=0)):
            u=b-a
            e=pts-a
            r=e-np.clip((e@u)/(u@u),0.,1.)[:,None]*u
            ecart=np.minimum(ecart,np.linalg.norm(r,axis=1))
            if abs(u[1])>1.e-8:
                dedans^=((pts[:,1]>=a[1])!=(pts[:,1]>=b[1]))&(e[:,0]<e[:,1]*u[0]/u[1])
        rive=np.zeros(len(m.polygons),bool)
        rive[zone]=dedans|(ecart<np.where(pts[:,1]>0,1.05,.52))
        retirer=parasite|rive
        marque=m.attributes.new('Rive 360','BOOLEAN','FACE')
        marque.data.foreach_set('value',retirer)
        m.attributes['Chœur'].data.foreach_set('value',masque|retirer)
        m.update()
        bilan[nom]=dict(iles=len(ids),faces_isolees=int(parasite.sum()),faces_rive=int((rive&~parasite).sum()))
    return bilan
