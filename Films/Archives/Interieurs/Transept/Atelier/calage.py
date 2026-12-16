"""Positions pointées sur les feuilles entières, origine supérieure gauche, u vers la droite.
Repère plan (-N,E). On ne change ni l'échelle de l'Atlas, ni les positions du master."""
import csv,json,numpy as np,math
from pathlib import Path
from PIL import Image
D=Path(__file__).resolve().parents[1]
def lire(n):return json.loads((D/n).read_text())
def ecrire(n,d): (D/n).write_text(json.dumps(d,ensure_ascii=False,indent=1))
def table(n,h,t):
 with (D/n).open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(h);w.writerows(t)
reg=lire('Matrices-Atlas.json');R=lire('Coupes.json')
U=np.array(R['vers_croisee'])
# Affines 3×3 agissant sur colonnes u,v,1. Changement d'axes pour la feuille.
V=np.array([[0,-1,0],[1,0,0],[0,0,1]])@U[[0,1,3]][:,[0,1,3]]
def pt(A,v):return (A@np.r_[v,1.])[:2]
def rotation(k):
    w,h=Image.open(D/'Documents'/(k+'.jpg')).size
    if k in ('G392','G341'):return np.array([[0,-1,h],[1,0,0],[0,0,1]])
    if k=='B1':return np.array([[0,1,0],[-1,0,w],[0,0,1]])
    return np.eye(3)
def matrice(o,l,ang=0,c=(0,0)):
    x,y=o
    a,b=np.cos(ang)/l,np.sin(ang)/l
    return np.array([[a,b,c[0]-a*x-b*y],[b,-a,c[1]-b*x+a*y],[0.,0.,1.]])
def etude():
    # Axe des absides pris au milieu de la corde du vide à 5,85 m à l'est.
    def milieu(g,borne):
        xi=[]
        for groupe,n,pol in R['traces']['Bas']:
            if groupe!=g:continue
            for ligne in pol:
                for (x,y),(u,v) in zip(ligne,ligne[1:]):
                    if min(y,v)<=5.85<max(y,v):xi.append(x+(u-x)*(5.85-y)/(v-y))
        return [max(z for z in xi if z<borne),min(z for z in xi if z>borne)]
    ab=[milieu('TC',-11),milieu('SM',12)]
    # Témoins des plans. Pour le haut, deux nus et milieu des quatre piles.
    # Pour le bas, centre des absides relevé à leur naissance.
    pts={'D148':[[1585,2558],[2459,2530]],'C16':[[795,899],[1141,884]],'G392':[[783,1015],[1167,1018]],
         'D137':[[1585,2787],[2743,2787],[2154.5,2734]],'C17':[[779,981],[1231,981],[1004,949]]}
    b=np.array([[451,245],[668,260],[437,481],[648,502]])*2.5+[2930,3282]
    pts['B1']=(np.array([[151,388],[961,439]])*2.5+[2930,3282]).tolist()
    # Relevé Desquesmes. L'échelle dérive de la moyenne des deux entraxes transversaux.
    v0=b[1::2]-b[::2];l=np.linalg.norm(v0,axis=1).mean()/10
    M=matrice(b.mean(0),l,np.arctan2(*v0.mean(0)[::-1]))
    # Centre de la paire CO / GP de l'Atlas. Échelle inchangée, direction perpendiculaire à l'axe de l'église.
    J=pt(V,np.mean([[31.38,-23.28],[31.825,-25.97]],axis=0))
    co={'D137':[2155,2111.8],'C17':[999.5,700],'D148':[2020.9,2091.8],'C16':[965,719],'G392':[967,807]}
    noms={};tab=[];larg=[];ref={};ids={}
    for k,P in pts.items():
        haut=k in ['D137','C17','B1']
        if k=='B1':a=m=M;e=l
        else:
            e=reg[k]['pixels_m']
            a=V@np.vstack([np.array(reg[k]['vers_HT']).T,[0,0,1]])
            m=matrice(co[k],e,c=J)
        val=[-17.777,19.26,0.] if haut else [np.mean(y) for y in ab]
        lab=['Pignon nord','Pignon sud','Croisée'] if haut else ['Abside TC','Abside SM']
        W=val[1]-val[0]
        # Largeur sur l'axe local plutôt que la distance oblique.
        u,v=[pt(m,i)[0] for i in P[:2]]
        larg.append([k,lab[0],lab[1],round(e,4),round(v-u,4),round(W,4),round(v-u-W,4)])
        pp=[]
        for name,r,x in zip(lab,P,val):
            xx=pt(m,r);z=pt(a,r)
            tab.append([k,name,*r,*np.round(pt(np.linalg.inv(rotation(k)),r),2),*np.round(z,4),*np.round(xx,4),round(x,4),round(z[0]-x,4),round(xx[0]-x,4)])
            pp.append([name,r,x])
        noms[k]=dict(haut=haut,appui=co.get(k,b.tolist()),points=pp,ppm=e,local=(m@rotation(k)).tolist(),atlas=(a@rotation(k)).tolist())
        print(k,larg[-1][4:],np.round([pt(m,r)[0]-x for r,x in zip(P,val)],2))
    table('Pointes.csv',['Feuille','Amer','u_redresse','v_redresse','u_original','v_original','S_atlas','E_atlas','S_local','E_local','S_master','Atlas_moins_master_S','Local_moins_master_S'],tab)
    table('Portées.csv',['Document','Nord','Sud','px_m','Dessin_m','Blender_m','Difference_m'],larg)
    # Recherche du bord inférieur des traits de sol par profil de luminance.
    rows=[]
    for k,rs in [('T478',[(1330,1398,1223),(1630,1716,1223),(1330,1398,1303),(1630,1716,1311),(1143,1260,1330)]),('G341',[(1854,1917,1125),(2210,2263,1119),(1854,1917,1216),(2210,2263,1218)])]:
        a=np.asarray(Image.open(D/'Documents'/(k+'.jpg')).convert('L'))
        if k=='G341':a=np.rot90(a,-1)
        H=[]
        for (l,r,v),zone in zip(rs,['Dalle nord','Dalle sud','Sol nord','Sol sud','Chevaliers']):
            q=a[v-7:v+8,l:r].mean(1);i=np.argmax(np.diff(q))
            h=float(i+v-6.5);H.append(h)
            rows.append([k,zone,l,r,v-7,v+7,h,round(q[i+1]-q[i],2)])
        d1,d2,n,s=H[:4];ref[k]=dict(traits=H,intervalles=[n-d1,s-d2],ecart_px=(s-d2)-(n-d1))
        print(k,ref[k])
    table('Profils.csv',['Feuille','Station','u_debut','u_fin_exclu','haut','bas','trait_v','contraste'],rows)
    pp=323/30
    # Le trait d'axe descend à u=1522, le sol supérieur a une pente non résolue dans T478.
    ref['T478']['matrice']=matrice([1522,1223.5],pp,c=(0,80.61)).tolist()
    stats=lire('Grilles.json');RZ={}
    for k,q,z,n in [('TC',0,70.35,12.726),('SM',1,71.05,-12.303)]:
        ec=ref['T478']['intervalles'][q]/pp;dh=80.61-z-ec
        RZ[k]=dict(z=z,lecture=ec,hausse=dh)
        for m in ['0.1','0.05']:
            a=stats[k][m];g=stats[k][m]['min'][-1]
            with (D/'Sondages.csv').open(encoding='utf-8-sig') as f:
                zone=np.array([[float(r[i]) for i in [1,2,8]] for r in list(csv.reader(f))[1:] if r[0]==k and r[-1]=='maille '+m])
            assert len(zone)==a['n']==a['total']
            RZ[k][m]=dict(n=len(zone),avant=g,reste=g-dh,intersections=int((zone[:,2]<dh).sum()),apres_min_lecture=g-dh-4/pp,apres_max_lecture=g-dh+4/pp)
        print(k,RZ[k]['0.05'],dh)
    ecrire('Etude.json',dict(angle=np.rad2deg(math.atan2(U[0,1],U[0,0])),centre=np.linalg.inv(U)[:2,3].tolist(),cordes=ab,ancrage=J.tolist(),plans=noms,coupes=ref,simulations=RZ))
if __name__=='__main__':etude()
