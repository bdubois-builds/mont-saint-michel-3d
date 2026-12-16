"""Atlas de contrôle du master 27, repère HT. Les coupes sont des intersections, sans extrapolation des vides."""
from repere import *
import shapely as sh
sys.stdout.reconfigure(line_buffering=True)
p=Path(__file__).resolve().parents[1]
d=p/'Geometrie'
d.mkdir(exist_ok=True)
xy=(-61,-73,62,22)
# Scans en plan non assemblés à des cotes différentes.
axes={n:(2,z,(0,1),xy) for n,z in [('Bas',-4.15),('Milieu',3.60),('Haut',11.90),('Cellier',-6.3),('Chevaliers',2.2),('Cloitre',10.2)]}
for nom,x in [('Ouest',3.48),('Est',30.71),('Hotes',31.49),('Transept',11.20)]:
    axes[nom]=(0,x,(1,2),(-73,-9,22,41))
axes['Merveille']=(1,3.49,(0,2),(-39,-9,60,31))
axes['Abbatiale']=(1,-28.82,(0,2),(-61,-9,62,44))
# Conserver les couches de l'enveloppe de décor séparément des intérieurs.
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
def traiter():
    master,visite,T=ouvrir(sys.argv[1])
    layers={n:[] for n in axes}
    hist=collections.Counter()
    for o in sorted(master.objects,key=lambda o:o.name):
        if o.type!='MESH' or o.hide_render or not len(o.data.vertices):continue
        k=couche(o)
        if not k:continue
        bb=boite(o,T);a,b=bb.min(0),bb.max(0)
        if (a>[62,22,44]).any() or (b<[-61,-73,-9]).any():continue
        plans=[n for n,(j,z,_,_) in axes.items() if a[j]<z<=b[j]]
        if not plans:continue
        pts,t=geometrie(o,T,True)
        for n in plans:
            rr=coupe(pts,t,*axes[n])
            if rr:
                layers[n].append([k,o.name,rr]);hist[n]+=len(rr)
    print(hist)
    for n,l in layers.items():
        (d/(n+'.json')).write_text(json.dumps(dict(nom=n,axe=axes[n],lignes=l),ensure_ascii=False,separators=(',',':')))
    print('Fin des intersections')
if __name__=='__main__':traiter()
