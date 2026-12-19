"""Raccords aux appuis conservés et limites de la vérification."""
from pierre_mont import *

def controle(C,keep,details=True):
    jointures=[];couvre=[];group={};rencontres=[]
    for k,(G,P,sup,segs) in enumerate(C):
        for i in G:group[i]=k
        for i,b in sup:
            pos=nodes(i)[b]
            # Rechercher sur les vrais triangles l'altitude du chaperon à l'axe de raccord.
            valeurs=[]
            for q,V,f,m in segs:
                if q.distance(Point(pos[:2]))>.002:continue
                T=V[[t for t,u in zip(f,m) if u==1 and len(t)==3]]
                a=T[:,0];u=T[:,1]-a;v=T[:,2]-a
                D=u[:,0]*v[:,1]-v[:,0]*u[:,1]
                s=pos[:2]-a[:,:2];I=D>1.e-9
                t=(s[:,0]*v[:,1]-s[:,1]*v[:,0])/np.where(I,D,1)
                r=(s[:,1]*u[:,0]-s[:,0]*u[:,1])/np.where(I,D,1)
                valeurs.extend((a[:,2]+t*u[:,2]+r*v[:,2])[I&(t>=-1e-6)&(r>=-1e-6)&(t+r<=1.000001)])
            for j,e in ind[key(pos)]:
                if j in keep or abs(ends[j][e,2]-pos[2])>=.05:continue
                v=abs(max(valeurs)-ends[j][e,2]) if valeurs else None
                jointures.append(dict(lot=k,source=i,voisin=j,x=round(pos[0],4),y=round(pos[1],4),z=round(pos[2],4),contact_xy=int(not P.is_empty and P.intersects(polys[j])),dz_m=round(v,4) if v!=None else '',appui=('ressaut' if (i,b) in ressauts(sup) else 'niveau continu') if valeurs else 'maçonnerie détaillée'))
        if P.is_empty:continue
        for j in voisins(P,0):
            if j in G or (j in keep and j not in group):continue
            volume=P.intersection(polys[j] if j not in group else C[group[j]][1])
            if volume.area<.005:continue
            mid=volume.centroid
            hauteur1=hauteur(G,sup,np.array(mid.coords))[0];hauteur2=projection(j,mid)
            if j in group:
                H,Q,t,_=C[group[j]]
                hauteur2=hauteur(H,t,np.array(mid.coords))[0]
            if abs(hauteur1-hauteur2)<.102 and volume.area>.05:
                rencontres.append((k,group.get(j,-1),j,round(volume.area,3),round(hauteur1-hauteur2,3)))
    print('liaisons',len(jointures),'appui externe',sum(x['dz_m']=='' for x in jointures),'sans contact',sum(not x['contact_xy'] for x in jointures))
    print('dz mm',np.round(np.percentile([x['dz_m']*1e3 for x in jointures if x['dz_m']!=''],[25,50,80,95,99,100])))
    if details:
        print('contacts potentiels >500cm2',len(rencontres),rencontres[:19])
        print('extrémités',[(r['lot'],r['source'],r['voisin'],r['dz_m'])for r in jointures if not r['contact_xy'] or r['dz_m']=='' or r['dz_m']>.085][:32])
    sauver('appuis.csv',jointures)
    return jointures

if __name__=='__main__':
    keep,J,M,C=relever()
    controle(C,keep)
