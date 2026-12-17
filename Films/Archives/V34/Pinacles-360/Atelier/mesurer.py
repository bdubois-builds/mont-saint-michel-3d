from projection import *
import csv
coeff=np.array([.2126,.7152,.0722])
T=list(csv.DictReader((root/'Mesures/axes-projetes.csv').open()))
info=json.loads((root/'Mesures/pinacles.json').read_text())
assert len(info)==40 and all(('Pinacles • Crochets exposés'in p['faces'] and 'Arcs-boutants • pierre grise et lichens des glacis'in p['faces'])for p in info.values())
def spot(n,code,passe,m):
    r=next(z for z in T if int(z['vue'])==n and z['id']==code and abs(float(z['z'])-info[code]['zmax']+1.60)<.001)
    h,w=m.shape[:2]
    x,y=int(float(r['u'])*w),int(float(r['v'])*h)
    a=w//650
    zone=m[y-a:y+a+1,x-a:x+a+1]
    return [n,code,float(r['z']),passe,x,y,2*a+1,*np.rint(np.median(zone,axis=(0,1))).astype(int),round(float(np.median(zone@coeff)),2)]
def csvfile(name,fields,l):
    with (root/'Mesures'/name).open('w')as f:
        w=csv.writer(f);w.writerow(fields);w.writerows(l)
if __name__=='__main__':
    lignes=[];sondes=[]
    for i,p in enumerate(poses,1):
        if not dispo(p):
            if '--essai' in sys.argv:continue
            raise ValueError('Fichiers manquants '+p['id'])
        for k,mode in enumerate(['Eclairage','Diffus']):
            m=lire(p,k)
            if i==9:
                for c in ['R08','R07','R06','R05']:sondes.append(spot(i,c,mode,m))
            if i==3:sondes.append(spot(i,'E03',mode,m))
            if k==1:continue
            a=m[::3,::3].astype('f');y=a@coeff
            # Moyenne absolue entre les deux colonnes extrêmes, puis valeur de référence sur 64 limites adjacentes.
            b=m.astype('int16')
            saut=np.abs(b[:,0]-b[:,-1]).mean()
            voisins=np.r_[np.abs(np.diff(b[:,:33],axis=1)).mean(axis=(0,2)),np.abs(np.diff(b[:,-33:],axis=1)).mean(axis=(0,2))]
            rose=int(((m[:,:,0]>220)&(m[:,:,1]<45)&(m[:,:,2]>220)).sum())
            assert rose==0 and y.std()>15
            lignes.append([i,p['id'],*np.percentile(y,[5,50,95]).round(2),round(100*np.mean(y<10),3),round(100*np.mean(y>249),3),rose,round(saut,3),round(float(np.median(voisins)),3)])
    csvfile('exposition.csv',['vue','nom','p05','p50','p95','ombres_0a9_pct','hautes_250a255_pct','magenta','raccord_moyen','voisinage_median'],lignes)
    csvfile('pierres.csv',['vue','objet','z_axe','passe','x_pixel','y_pixel','taille_px','R_med','V_med','B_med','Y_med'],sondes)
    for l in lignes:print(l)
    for l in sondes:print(l)
