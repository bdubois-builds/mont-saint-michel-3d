"""Comparer les mêmes points et mettre en correspondance les jeux d'alertes.
Les identifiants de chaque classement ne coïncident pas."""
from altitude import *
def lignes(n):
    return list(csv.DictReader((base/(n+'.csv')).open()))
def grille(n):
    d=defaultdict(set)
    for r in lignes('cellules-'+n):d[r['id']].add((int(float(r['x'])+182)+int(float(r['y'])+175)*364))
    return d
def bilan():
    g,h=grille('avant'),grille('apres')
    q,c,b=points()
    x,y,z=q.T
    rang=np.floor(x+182).astype(int)+np.floor(y+175).astype(int)*364
    k,a,_,_,_=surface('avant',q)
    l,d,_,_,_=surface('apres',q)
    f=np.load('cmn.npz')['z'][np.floor(-y*10+1750).astype(int),np.floor(x*10+1820).astype(int)]-z
    comparaisons=[]
    for r in lignes('ecarts-apres'):
        i=r['id']
        groupe=l&np.isin(rang,list(h[i]))&(c==int(r['classe']))
        assert sum(groupe)==int(r['points'])
        anciens=[j for j in g if g[j]&h[i]]
        if not anciens:
            print('Nouvelle alerte',i,'raccord',[(n,stats(v[groupe]))for n,v in [('V56',a),('V57',d),('CMN',f)]])
            tableau('alerte-'+i+'.csv','x,y,z_ign,bande,z_v56,z_cmn,z_v57',np.round(np.c_[q,b,a+z,f+z,d+z][groupe],3))
        comparaisons.append([i,' '.join(anciens),len(h[i]),sum(groupe),r['classe'],r['x'],r['y'],r['objet'],median(a[groupe]),median(f[groupe & (f>-500)]),median(d[groupe])])
    tableau('correspondance.csv','id_apres,id_avant,cellules,n,classe,x,y,objet,dz_avant,dz_cmn,dz_apres',comparaisons)
    traites=[j for j in g if not any(g[j]&h[i] for i in h)]
    print('Sorties',traites)
    reprises=np.zeros_like(k)
    for r in lignes('ecarts-avant'):
        if r['id']in traites:reprises|=k&(c==int(r['classe']))&np.isin(rang,list(g[r['id']]))
    def stat(m):
        return dict(avant=stats(a[m]),apres=stats(d[m]),mieux=int(sum(m&(abs(d)<abs(a)-.1))),moins_bien=int(sum(m&(abs(d)>abs(a)+.1))))
    commun={'sorties':traites,'reprises':stat(reprises)}
    for t in [6,2]:
        commun[t]=stat(k&l&(c==t))
    (base/'memes-points.json').write_text(json.dumps(commun,indent=1))
    print(commun)
    u=(x-y-87)*np.sqrt(.5);w=(x+y-9)*np.sqrt(.5)+.5016+.10864*u
    m=(x>46.38)&(x<51.537)&(y>-43.019)&(y<-36.58)&(z>40.765)&(z<42.4)&(c==6)
    e=41.945+.01084*u+np.minimum(-.82439*w,.91626*w)-z
    print('Comble',stats(e[m]),sum(m&(abs(e)<.08)),stat(m))
    tableau('comble.csv','x,y,z,bande,z_theorique,z_v56,z_v57',np.round(np.c_[q,b,e+z,a+z,d+z][m],3))
if __name__=='__main__':bilan()
