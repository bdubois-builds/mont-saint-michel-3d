"""Coupes de la visite. Intersection des triangles avant le modificateur de biseau."""
from repere import *
import shapely as sh
def coupe(P,T,j,val,xy,r):
    q=P[:,j]-val
    if not q.min()<0<=q.max():return []
    h=q[T];u=T[(h.min(1)<0)&(h.max(1)>=0)]
    if not len(u):return []
    a=u.ravel();b=np.roll(u,-1,axis=1).ravel()
    sel=(q[a]<0)!=(q[b]<0)
    a=a[sel];b=b[sel]
    f=(q[a]/(q[a]-q[b]))[:,None]
    S=(P[a]+f*(P[b]-P[a]))[:,xy].reshape((-1,2,2)).round(4)
    use=(S[:,0]!=S[:,1]).any(1)
    if not use.any():return []
    g=sh.line_merge(sh.multilinestrings(sh.linestrings(S[use])))
    if not sh.box(*r).covers(g):g=sh.clip_by_rect(g,*r)
    g=sh.simplify(g,.004,preserve_topology=False)
    return [np.round(sh.get_coordinates(u),4).tolist() for u in sh.get_parts(g) if u.geom_type=='LineString' and u.length>.006]

from scene import libre,vues,place,ref
def traiter():
    bpy.ops.wm.open_mainfile(filepath=str(root/libre),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    T=fixe(sc.camera.parent).inverted()
    axes={'Plan':(2,1.211,(0,1),(-6.,-5.8,19.6,5.3)),
          'Sol':(2,.453,(0,1),(-6.,-5.8,19.6,5.3)),
          'Colonne':(0,.162,(1,2),(-4.,-.35,4.72,4.6)),
          'Abside':(1,-2.084,(0,2),(6.,-.35,19.52,7.02)),
          'Passage':(1,1.315,(0,2),(-5.1,-.35,7.4,5.3)),
          'Baie':(0,13.28,(1,2),(-4.68,-.35,4.83,7.02))}
    layers={n:[] for n in axes}
    for o in sc.objects:
        if o.type!='MESH':continue
        x,t=geometrie(o,T,True)
        k=next(iter(o.users_collection)).name[5:7]
        for n,ax in axes.items():
            r=coupe(x,t,*ax)
            if r:layers[n].append([k,o.name,r])
    dossier={'local_monde':[list(l) for l in T.inverted()],'local_HT':[list(l) for l in place()],'vues':vues,'axes':axes,'sections':layers}
    (root/'Sections.json').write_text(json.dumps(dossier,ensure_ascii=False,separators=(',',':')))
    print([(k,sum(len(q[2]) for q in layers[k])) for k in axes])
if __name__=='__main__':traiter()
