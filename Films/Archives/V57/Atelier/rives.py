"""Une coupe témoin par groupe de crêtes rapprochées, sur une ligne réellement détectée."""
from altitude import *
from math import floor,ceil
def construire():
    a=list(csv.DictReader(open(base/'paralleles-apres.csv')))
    temoins=json.loads((base/'temoins.json').read_text())
    assert len(a)==len(temoins)==75
    grilles=[np.load(f+'.npz')['z']for f in ('avant-z','cmn','apres-z')]
    with np.load('ign.npz')as d:p=d['xyz']*.01;c,r,b=d['feat'].T
    ok=np.isin(c,[2,6])&(r==1)
    x,y,z=p[ok].T;c,b=c[ok],b[ok]
    etudes=[]
    for i,(f,t) in enumerate(zip(a,temoins)):
        j0,i0,vertical,seuil,extremites=t
        u=(i0+.5)*.1-182;v=175-(j0+.5)*.1
        j=np.arange(-30,31)
        grilles1=[g[j0-j*vertical,i0+j*(1-vertical)]for g in grilles]
        lo,hi=extremites
        assert lo<0<hi and abs((hi-lo-1)*.1-seuil)<1e-5
        # La direction verticale du raster est opposée au nord géographique.
        assert min(grilles1[2][30+lo],grilles1[2][30+hi])-min(grilles1[2][31+lo:30+hi])>=.223
        courbes=[[round(float(t),3)if t>-20. else None for t in g]for g in grilles1]
        I,J=(y,x)if vertical else(x,y)
        A,B=(v,u)if vertical else(u,v)
        m=(abs(I-A)<=3.)&(abs(J-B)<.20)
        tirs=[[round(float(d-A),3),round(float(h),3),int(k),int(l)]for d,h,k,l in zip(I[m],z[m],c[m],b[m])]
        tous=[v0 for e in courbes for v0 in e if v0!=None]+[r0[1] for r0 in tirs]
        L,H=floor(min(tous)-.25),ceil(max(tous)+.25)
        if H-L<3:H+=1;L-=1
        lecture=[]
        for courbe in courbes:
            p=courbe[lo+30:hi+31]
            lecture.append(None if None in p else round(min(p[0],p[-1])-min(p[1:-1]),2))
        etudes.append(dict(n='M%03d'%(i+1),x=round(u,2),y=round(v,2),vertical=vertical,intervalle=seuil,profil=dict(min=L,max=H,courbes=courbes,tirs=tirs,lo=lo,hi=hi),ecarts=lecture,**{k:f[k]for k in ('portee_m','difference_z_m','coupes','intervalle_projete_m','a','b')}))
    (base/'murs.json').write_text(json.dumps(etudes,separators=(',',':'),ensure_ascii=False))
    tableau('murs.csv','id,x,y,axe,intervalle_temoin_m,relief_avant,relief_cmn,relief_apres,points_ign,portee_m,intervalle_median_m,ecart_z_median_m,a,b',[[d['n'],d['x'],d['y'],'SN'if d['vertical']else 'OE',d['intervalle'],*d['ecarts'],len(d['profil']['tirs']),d['portee_m'],d['intervalle_projete_m'],d['difference_z_m'],d['a'],d['b']]for d in etudes])
    print('Coupes valides',len(etudes))
if __name__=='__main__':construire()
