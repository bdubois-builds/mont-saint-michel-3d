"""Contrôles des jonctions en plan sur la géométrie réellement relue."""
from mesurer import *
from verger import axes
import shapely as sh
import tour_boucle as tb
from mathutils.bvhtree import BVHTree

def coupes(w,f,z):
    tri=w[f]
    q=tri[(tri[:,:,2].min(1)<z)&(tri[:,:,2].max(1)>z)]
    seg=[]
    for face in q:
        pts=[]
        for a,b in zip(face,np.roll(face,1,axis=0)):
            if (a[2]<=z)!=(b[2]<=z):
                pts.append(tuple((a+(b-a)*((z-a[2])/(b[2]-a[2])))[:2]))
        if len(pts)==2:seg.append(sh.LineString(pts))
    return sh.union_all(seg)
def controle():
    c,R,n=axes()
    rout=[];murs=[];appui=[];anciens=[];nouveau=[];jupe=[]
    alt=11.137
    for i,nom,w,f,p,m in geometrie('apres'):
        if 'L06' in nom or nom.startswith(('Pavés et marches','Marches • pierres','Pavés des venelles','Murets,')):
            v=(w[:,:2]-c)@R.T
            k=(abs(v[:,0])<8)&(abs(v[:,1])<7)&(w[:,2]>22)
            sel=k[f].any(1)
            if sel.any():
                if 'L06' in nom:sel = w[f,2].min(1)<37.5
                d=sh.union_all(sh.convex_hull(sh.polygons(v[f[sel]])))
                (appui if 'L06' in nom else murs if 'Murets' in nom else rout).append(d)
        if nom in ('Courtines et mâchicoulis','V41 • Bastion • mur') or 'Pavés et marches • réseau public' in nom:
            k=(w[:,0]>115)&(w[:,1]>18)&(w[:,1]<53)
            t=coupes(w,f[k[f].any(1)],alt)
            if nom=='Courtines et mâchicoulis':anciens.append(t)
            elif nom.endswith('Bastion • mur'):nouveau.append(t)
            elif nom.startswith(('V41','Pavés')):jupe.append(t)
    a=sh.union_all(appui);v=sh.union_all(rout)
    marge=a.distance(v)
    print('distance',marge,a.distance(sh.union_all(murs)))
    assert not a.intersects(v) and not a.intersects(sh.union_all(murs))
    q=sh.union_all(anciens);b=sh.union_all(nouveau)
    contacts=[q.intersection(b).distance(sh.Point(p))for p in tb.RACCORDS]
    assert max(contacts)<1.9
    # Mesurer les résidus bruts en incluant les bords, pour ne pas effacer les valeurs extrêmes.
    result=dict(verger_marge_chemin_m=r(marge),verger_marge_muret_m=r(a.distance(sh.union_all(murs))),
                boucle_coupe_m=alt,boucle_distance_intersections_depuis_extremites_m=[r(d) for d in contacts])
    print(result)
    (D/'Mesures/jonctions.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
if __name__=='__main__':controle()
