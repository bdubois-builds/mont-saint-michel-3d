"""Exporter les traces de coupe, l'axe de visite et les lignes de foulée en mètres."""
from pathlib import Path
import numpy as np, json, csv
D=Path(__file__).resolve().parents[1]
def lire(f):return json.loads((D/f).read_text())
def ecrire(f,t):(D/f).write_text(json.dumps(t,ensure_ascii=False,separators=(',',':')))
def trajet(j):
    return np.loadtxt(D/f'Trajet-{j}-master.csv',delimiter=',',skiprows=1,usecols=range(10))
def origine(j):
    return np.loadtxt(D/f'Origine-{j}.csv',delimiter=',',skiprows=1)
def abscisse(t):
    return np.r_[0,np.cumsum(np.linalg.norm(np.diff(t[:,1:3],axis=0),axis=1))]
def releve(t):
    x=abscisse(t)
    return [np.c_[x,t[:,3]+h] for h in (-t[:,4],t[:,5],0)]
def arrondi(a):return np.array(a).round(4).tolist()
def cordes(x,L,j,version):
    # La corde passe par le vide de chaque abside. Ne prendre que les parements.
    a=[]
    for g,n,l in L[str(j)]:
        if g!='chapelle' or not any(s in n for s in ['Abside et','Assises courbes','corps des murs','nez des assises','Claveaux •','Petit appareil •']):continue
        for line in l:
            for (u,v),(r,s) in zip(line,line[1:]):
                if min(u,r)<=x<max(u,r):a.append(v+(x-u)*(s-v)/(r-u))
    c=([11.55,13.53] if j==28 else [-12.62,-14.71])[version]
    l=max(v for v in a if v<c);r=min(v for v in a if v>c)
    return (l+r)/2
def sauts(j):
    a=trajet(j);z=a[:,3]-a[:,4]
    # Séparer les volées et regrouper les sondes successives sur un même chanfrein.
    stat=[]
    for nom,b,c,d,n in ([('Trente-Cierges',285,426,1,9)] if j==28 else [
        ('Depuis le déambulatoire',621,702,-1,5),('Vers le palier ouest',1010,1146,1,9),('Vers la Roue',1310,1480,-1,15)]):
        k=np.where((d*np.diff(z)>.053)&(a[1:,0]>b)&(a[1:,0]<c))[0]
        groupes=np.split(k,np.flatnonzero(np.diff(k)>1)+1)
        assert len(groupes)==n,(nom,k)
        for i,g in enumerate(groupes,1):
            r=round(z[g[-1]+1]-z[g[0]],4)
            stat.append([nom,i,int(a[g[0]+1,0]),*a[g[0]+1,1:3],r])
    return stat
def export():
    import ezdxf
    from ezdxf import units
    out=D/'Plans';out.mkdir(exist_ok=True)
    def nouveau():
        global doc
        doc=ezdxf.new('R2010');doc.units=units.M
        for nom,c in [('Origine',8),('Chapelle',7),('Acces',5),('Ajouts',30),('Camera',1),('Sol',3),('Intrados',7),('Dalle',5),('Reperes',2)]:
            l=doc.layers.add(nom,color=c)
            if nom=='Origine':l.off()
    def line(n,pts):
        if len(pts)>1:doc.modelspace().add_lwpolyline(pts,dxfattribs={'layer':n})
    def sauvegarde(n):
        doc.header['$MEASUREMENT']=1;doc.saveas(out/(n+'.dxf'))
        f=ezdxf.readfile(out/(n+'.dxf'))
        assert not f.audit().errors and f.units==6 and len(f.modelspace())>0
    L=lire('Plans.json');R=lire('Origine.json')
    for j in (28,24):
        a=trajet(j)
        nouveau()
        for g,n,l in R[str(j)]:
            for q in l:line('Origine',q)
        for g,n,l in L[str(j)]:
            for q in l:line(dict(chapelle='Chapelle',greffe='Ajouts',acces='Acces')[g],q)
        line('Camera',a[:,1:3])
        for nom,i,f,x,y,r in sauts(j):
            doc.modelspace().add_circle((x,y),.041,dxfattribs={'layer':'Reperes'})
        sauvegarde(f'Plan-{j}')
        nouveau()
        for k,q in zip(['Sol','Intrados','Camera'],releve(a)):line(k,q)
        sauvegarde(f'Parcours-{j}')
    nouveau()
    for g,pol in lire('Section.json').items():
        for q in pol:line('Dalle' if g=='dalle' else 'Chapelle',[(-n,z) for n,z in q])
    sauvegarde('Coupe-Transept')
    nouveau()
    a=np.loadtxt(D/'Escalier-master.csv',skiprows=1,delimiter=',')
    for i,g in [(1,'Sol'),(2,'Intrados')]:line(g,a[:,[0,i]])
    sauvegarde('Coupe-Degre')
    with (D/'Marches.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['volée','numero','image','Est','Nord','saut_mesure'])
        w.writerows(sauts(28)+sauts(24))
    with (D/'Axes.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['Est','nord_TC_avant','nord_SM_avant','entraxe_avant','nord_TC_apres','nord_SM_apres','entraxe_apres'])
        for x in np.arange(111,124)/20:
            row=[x]
            for v,plan in enumerate([R,L]):
                a,b=[cordes(x,plan,j,v) for j in [28,24]]
                row.extend([a,b,a-b])
            w.writerow(np.round(row,5))
            if x==5.85:print('Entraxes',row)
if __name__=='__main__':export()
