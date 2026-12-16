"""Méthode de l’atlas des niveaux, appliquée aux trois nouvelles branches."""
from repere import *
import shapely as sh
def couche(o):
    if o.name.startswith('NS • Mur sud à deux étages de lumière'):return 'Architecture'
    cl=[c.name for c in o.users_collection]
    if all(c.startswith(('CL • Quatre galeries','RF • Vue vers le préau')) for c in cl):return 'Galerie'
    if any(c.startswith(('CR • MV • NS • Abbaye','Abords de l’abbaye','L’ascension','Pavage • galeries')) for c in cl):return 'Enveloppe'
    if any(c.startswith(('Estran','Patine','Littoral','Lumière','Mobilier','Préau • brins','Maisons','Couvertures • faîtages','Relief','Pavage • pierres','Saint-Pierre','Saint-Aubert')) for c in cl):return None
    if o.name.startswith(('Eau •','Mer •','Dôme atmos','Préau • allée','Herbe •','Haie •','Baie •','Nuages','Brouillard')):return None
    if any(c.startswith(('Abbatiale • mobilier','SE 04','AQ 07','ND 05','05 • Traîneau','03 • Treuil','SM 04','04 • Câble')) for c in cl) or any(s in o.name.lower() for s in ('verre','bancs','mobilier','tables et','tabourets','lampe','lumière','bougie','vitrail','tapisserie')):return 'Detail'
    return 'Architecture'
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
