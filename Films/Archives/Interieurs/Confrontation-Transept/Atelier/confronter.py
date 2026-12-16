"""Confrontation des coupes. Python 3, Pillow, NumPy et SciPy."""
import csv,hashlib,json,os,math
from recaler import *
D=Path(__file__).resolve().parents[1]
A=Path(os.getenv("TRANSEPT", D.parent/'Transept'))
doc=D/'Documents'
doc.mkdir(exist_ok=True)
def lire(f):
    with f.open(encoding='utf-8-sig') as s:return list(csv.DictReader(s))
def ecrire(f,r):
    with (D/f).open('w',encoding='utf-8',newline='') as s:
        w=csv.DictWriter(s,list(r[0]),lineterminator='\n');w.writeheader();w.writerows(r)
def f(a):return round(float(a),6)
def erreur_intervalle(d,k):
    return [f((d-4)/max(k)),f((d+4)/min(k))]
sources=[r for r in lire(A/'Sources.csv') if r['Cote'] in ('T478','G341','C18','C16','D148','G392','D137','C17','B1')]
assert len(sources)==9
ecrire('Sources.csv',sources)
for r in sources:
    if r['Cote'] in ('T478','G341','C18'):
        assert hashlib.sha256((A/'Documents'/(r['Cote']+'.jpg')).read_bytes()).hexdigest()==r['SHA-256']
t,g,c=[source(A/'Documents',k) for k in ['T478','G341','C18']]
aj=[]
for name,b in zones.items():
    p,score=reg(t,g,b)
    ag=math.atan2(p[3],p[2])
    aj.append(dict(fenetre=name,u0=b[0],v0=b[1],u1=b[2],v1=b[3],U=f(p[0]),V=f(p[1]),a=f(p[2]),b=f(p[3]),r=f(score),rotation_deg=f(math.degrees(ag)),px_m=f(echelle(p)),px_par_m_vertical_image=f(echelle(p)/math.cos(ag))))
ecrire('Recalages.csv',aj)
fit=aj[0];q=np.array([fit[x] for x in ('U','V','a','b')])
assert fit['r']>.71 and -2.<fit['rotation_deg']<-1.
e=323/30.
scales=[r['px_par_m_vertical_image'] for r in aj]
def px(k):return {'T478':e,'G341':scales[0],'C18':470/50}[k]
def lecture(m,l,r,j,sign=1,band=7):
    h=m[j-band:j+band+1,l:r].mean(1)
    i=int(np.argmax(sign*np.diff(h)))
    return i+j-band+.5,f(h[i+1]-h[i])
rows=[];sols=[];coefs={}
bl=lire(D/'Blender.csv')
for k,mat,vs in [
    ('T478',t,[(1330,1398,1223,1303,1357,1370,1234),(1630,1716,1223,1311,1664,1681,1235)]),
    ('G341',g,[(1854,1917,1125,1216,1879,1891,1139),(2210,2263,1119,1218,2231,2241,1131)]),
    ('C18',c,[(1208,1234,810,849,1218,1223,817),(1339,1375,808,848,1353,1360,815)])]:
    coefs[k]=dict(px=px(k))
    for j,(l,r,top,bottom,u,w,mid) in enumerate(vs):
        zone=['TC','SM'][j]
        out=[]
        for nom,L,R,y,sign,radius in [('dallage',l,r,top,1,7),('sol',l,r,bottom,1,7),('premier_contour',u,w,mid,-1,4)]:
            val,con=lecture(mat,L,R,y,sign,radius)
            out.append(val)
            rows.append(dict(feuille=k,zone=zone,trait=nom,u0=L,u1_exclu=R,v0=y-radius,v1_inclus=y+radius,v=val,delta_gris=con))
        haut,bas,cle=out;dh=bas-haut;dc=cle-haut
        print(k,zone,out)
        coefs[k][zone]=dict(u=(l+r-1)/2,u_cle=(u+w-1)/2,haut=haut,bas=bas,cle=cle,etage=dh,intervalle=dc)
        if k=='C18':continue
        kx=[e] if k=='T478' else scales
        for nom,dist,tt in [('sol_a_sol',dh,'hauteur_etage'),('dallage_au_premier_trait',dc,'dalle_vers_intrados')]:
            for cas in ('travees','axe'):
                hauteur=np.mean([float(r[tt]) for r in bl if r['zone']==zone and (float(r['E'])==.002)==(cas=='axe')])
                a0,a1=erreur_intervalle(dist,kx)
                sols.append(dict(feuille=k,zone=zone,cote=nom,profil=cas,distance_px=dist,lecture_m=f(dist/px(k)),blender_m=f(hauteur),lecture_moins_blender_m=f(dist/px(k)-hauteur),sensibilite_basse_m=a0,sensibilite_haute_m=a1))
ecrire('Traits.csv',rows);ecrire('Confrontation.csv',sols)
assert [coefs[k][z]['etage'] for k in ('T478','G341') for z in ('TC','SM')]==[79,87,90,101]
# Projection des repères sans translation supplémentaire sur les niveaux des cryptes.
rapp=[]
for z in ('TC','SM'):
    n=coefs['T478'][z]
    for t0 in ('haut','bas','cle'):
        U,V=transf(q,n['u_cle'] if t0=='cle' else n['u'],n[t0])
        m=coefs['G341'][z]
        x=m['u_cle'] if t0=='cle' else m['u']
        V+=q[3]/q[2]*(x-U)
        rapp.append(dict(zone=z,trait=t0,u=x,v_prevu=f(V),v_lu=m[t0],ecart_px=f(m[t0]-V)))
ecrire('Projection.csv',rapp)
ax=lire(D/'Absides.csv')
def entraxe(x):return f(sum(float(r['milieu'])*(1 if r['zone']=='TC' else -1) for r in ax if float(r['E'])==x))
bm=entraxe(5.85)
series=[entraxe(x) for x in np.arange(111,124)/20]
assert len(ax)==26 and 28.20<min(series)<=max(series)<28.25
plans=[]
for r in lire(A/'Portées.csv'):
    if r['Document'] not in ['G392','D148','C16']:continue
    val=float(r['Dessin_m'])
    plans.append(dict(feuille=r['Document'],px_m=r['px_m'],plan_m=val,blender_m=bm,plan_moins_blender_m=f(val-bm)))
ecrire('Plans.csv',plans)
J=dict(coupes=coefs,ajustements=aj,entraxe=bm,plage=[min(series),max(series)],projections=rapp)
# Les cadres sont pris dans les pixels des feuilles redressées, sans interpolation.
for k,m,b in [('T478',t,(1280,1034,1764,1337)),('G341',g,(1778,905,2337,1248)),('C18',c,(1168,700,1416,869)),('regle',c,(1026,1205,1604,1265))]:
    l,y,r,bot=b
    if k in coefs:coefs[k]['cadre']=b
    Image.fromarray(m[y:bot,l:r].astype('uint8')).save(doc/(k+'.jpg'),quality=93,optimize=True)
(D/'Resultats.json').write_text(json.dumps(J,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Axes',bm,J['plage'],'Échelle',fit)
for r in sols:
    if r['profil']=='travees' and r['feuille']=='G341':print(r)
print('Défauts de report en pixels', [r['ecart_px'] for r in rapp])
