"""Fabrique les trois feuilles de contrôle A3."""
from feuille import *
import json,csv,math
import numpy as np
etude=json.loads((D/'Mesures.json').read_text())
plans=etude['plans']
v=etude['variant']
labels={'D148':'Corroyer  ·  1873','C16':'Corroyer  ·  1877','G392':'Gout  ·  1910'}
def lire(n):
    with (D/n).open() as f:return list(csv.DictReader(f))
tr=lire('Traces.csv')
def sig(x):return ('+' if x>0 else '')+fr(x)
def cartouche(x,y,tag,num,detail):
    box(x,y,124,29)
    txt(x+5,y+6.7,tag.upper(),8.8,'B',teal)
    txt(x+5,y+17,num,19,'T')
    txt(x+5,y+24.4,detail,9.3,'R',slate,mx=114)
def carte(k,x,y,a,h,zone=None):
    q=plans[k]
    x0,y0,x1,y1=q['roi']
    if zone is not None:
        cx,cy=q['centres'][zone];r=q['rayons'][zone]
        m=(cx-x0-r*1.56,cy-y0-r*1.45,r*3.12,r*1.94)
    else:m=None
    trans=image('Documents/'+k+'.png',x,y,a,h,m)
    def point(p):return trans(p[0]-x0,p[1]-y0)
    fenetre(x,y,a,h)
    if zone is None:
        for i,(u,f,r) in enumerate(q['piles']):
            X,Y=point([u,f])
            rond(X,Y,1.8,w)
            rond(X,Y,1.15,bleu)
            txt(X,Y-6,i+1,9,'B',bleu,'c')
    for j,(centre,rayon) in enumerate(zip(q['centres'],q['rayons'])):
        if zone is not None and j!=zone:continue
        X,Y=point(centre);R=rayon*a/((x1-x0) if m is None else m[2])
        u,t=centre
        arc=[point([u+rayon*math.cos(b),t-rayon*math.sin(b)]) for b in np.linspace(0,math.pi,110)]
        trace(arc,w,1.05);trace(arc,teal,.54)
        seg(X,Y-R*1.4,X,Y+R*.4,w,.9);seg(X,Y-R*1.4,X,Y+R*.4,teal,.47)
        B=np.array(q['Q']);d=np.array(q['T'])
        def axis(pos):
            return point([(v['axes'][j]-d[0]-pos*B[1,0])/B[0,0],pos])
        ax1=axis(t-rayon*1.37);ax2=axis(t+rayon*.42)
        seg(*ax1,*ax2,w,1.15);seg(*ax1,*ax2,clay,.63,(2,1))
        if zone is not None:
            for r in tr:
                if r['feuille']==k and r['zone']==('TC','SM')[j]:
                    rond(*point([float(r['u_px']),float(r['v_px'])]),.46,ocher)
        rond(X,Y,1.42,teal,w,.39)
    P.restoreState()
def legende(x,y,points=False):
    seg(x,y,x+9,y,teal,.7);txt(x+12,y+1.1,'Courbe et axe du dessin',9.5,'B',teal)
    seg(x+63,y,x+72,y,clay,.72,(2,1));txt(x+75,y+1.1,'Axe Blender sur huit piles',9.5,'B',clay)
    rond(x+135,y,1.15,ocher if points else bleu)
    txt(x+139,y+1.1,'Points retenus' if points else 'Centres de pile',9.5,'B',slate)
debut(1,'Quel écart entre les deux absides ?','Plan  /  Transept et cryptes','Trente-Cierges au nord     •     Saint-Martin au sud')
txt(16,39,'On mesure la distance nord–sud entre les axes des deux murs courbes. La longueur de la diagonale donnerait une autre cote.',12,'R',slate)
cartouche(16,47,'Variante Blender',fr(v['mediane'])+' m','Médiane de 75 paires de cordes, à trois hauteurs.')
cartouche(148,47,'Plans à l’échelle de l’Atlas','28,18 à 29,16 m','Même convention que dans la précédente étude.')
cartouche(280,47,'Décision','Conserver les axes','Une cote indépendante est nécessaire avant déplacement.')
carte('D148',16,85,207,125)
legende(16,218)
txt(16,229,'D148   /   Édouard Corroyer, 1873   ·   Archives de la Manche, 28 Fi 148',9.2,'B',slate)
txt(16,235,'Église basse, extrait agrandi. Le nord est à gauche et l’est en haut sur les trois feuilles.',9.4,'R',slate)
titre(235,91,'Le choix du repère change le verdict')
para(235,101,'Les trois dessins donnent des résultats différents. Les points verts viennent des arcs intérieurs. Les huit piles du chœur, en bleu, calent le modèle sans utiliser ces deux arcs.',166,11.2,5.65)
def ab(x):return 243+(x-27.8)*66.5
for k in range(5):
    xx=ab(28+k*.5)
    seg(xx,128,xx,191,line,.25)
    txt(xx,197,fr(28+.5*k,1),9,'R',slate,'c')
xx=ab(v['mediane']);seg(xx,125,xx,191,ink,.48,(1.2,1))
txt(xx,122,'Blender   '+fr(v['mediane'])+' m',9.5,'B',ink,'c')
for j,(code,f) in enumerate(plans.items()):
    y=137+j*23
    txt(235,y+1,code,10,'B')
    a,b=map(ab,[f['lecture'],f['local']])
    seg(a,y,b,y,slate,.36);rond(a,y,1.7,teal);box(b-1.55,y-1.55,3.1,3.1,clay)
    txt(a,y-3.9,fr(f['lecture']),9.3,'B',teal,'c')
    txt(b,y+6.3,fr(f['local']),9.3,'B',clay,'c')
rond(238,206,1.4,teal);txt(242,207,'Échelle de l’Atlas',9.7,'B',teal)
box(295,204.65,2.7,2.7,clay);txt(302,207,'Calage local sur huit piles',9.7,'B',clay)
para(235,220,'Sur la même feuille de 1873, l’écart passe de +0,32 m à −0,17 m. Déplacer un mur à partir d’un seul de ces deux résultats risquerait d’aggraver l’autre.',166,10.8,5.4)
box(16,246,388,25,ink)
txt(22,255,'LA MESURE À OBTENIR',10,'B','#A3DCD0')
para(22,262,'Relever sur un même plan coté les deux arcs intérieurs et au moins deux piles du chœur. Mesurer séparément la portée entre axes et la position de chaque axe par rapport aux piles. Une portée juste peut dissimuler un décalage commun des deux cryptes.',373,11,5.3,w)
end()
debut(2,'Lire les six courbes des parements','Détail  /  Tracé des intrados','Agrandissements indépendants  ·  Échelles graphiques distinctes')
legende(16,40,True)
txt(404,41,'Le point vert désigne le centre ajusté. La ligne en tirets vient du modèle.',10,'R',slate,'r')
for j,k in enumerate(plans):
    x=16+j*132
    txt(x,54,k+'   /   '+labels[k],13,'B')
    q=plans[k]
    for i,nom in enumerate(('Trente-Cierges','Saint-Martin')):
        y=61+i*91
        carte(k,x,y,124,76,i)
        r=next(a for a in lire('Intrados.csv') if a['feuille']==k and a['zone']==('TC','SM')[i])
        txt(x,y+82.2,nom,10,'B',ink)
        txt(x+124,y+82.2,r['points']+' points   /   résidu '+fr(float(r['residu_px']))+' px',9.4,'R',slate,'r')
seg(16,241,404,241,line,.28)
note(16,250,'Ce qui est pointé','On suit le bord clair du vide intérieur. Les ouvertures axiales, les retours de mur et les filets qui traversent le dessin sont écartés du calcul.',122)
note(148,250,'Ce que mesure le résidu','C’est l’écart quadratique moyen entre les points et le cercle, en pixels du scan. Il décrit la régularité du trait et ne donne aucune précision sur la pierre.',122)
note(280,250,'Deux lectures de Corroyer','Les dessins de 1873 et de 1877 ont le même auteur. Les traiter comme des relevés indépendants donnerait trop de poids à une même tradition graphique.',122)
end()
debut(3,'Contrôler les distances et les échelles','Mesures  /  Vérification','Métrologie du modèle  ·  Aucune transformation enregistrée dans Blender')
def tableau(y,X,headers,vals,wid=388):
    box(16,y,wid,10,ink)
    for x,s in zip(X,headers):txt(x,y+6.65,s,9,'B',w)
    for i,row in enumerate(vals):
        yy=y+10+10*i
        box(16,yy,wid,10,w if not i%2 else '#EDF1EB')
        for j,(x,s) in enumerate(zip(X,row)):txt(x,yy+6.75,s,10.3,'B' if j==0 else 'R',ink)
titre(16,44,'Trois lectures d’une même portée')
txt(404,44,'Distances en mètres    /    Écart signé du calage local par rapport à Blender',9.5,'R',slate,'r')
tableau(50,[20,85,139,191,244,290,348],['Feuille','Ancien pointé','Courbes · Atlas','Huit piles','Écart local','Résidu des piles','Une pile retirée'],[
 [k+'    '+labels[k],fr(q['ancien'],3),fr(q['lecture'],3),fr(q['local'],3),sig(q['ecart']),fr(q['residu'],3),' à '.join(fr(i) for i in q['retrait'])] for k,q in plans.items()])
para(16,98,'Les deux premières colonnes de mesures utilisent la même échelle. La troisième ajuste translation, rotation et échelle uniforme sur les huit piles de la crypte des Gros Piliers. Le dernier test retire chaque pile à tour de rôle. Ces amplitudes décrivent la sensibilité du calcul.',387,10.6,5.3)
titre(16,120,'Relire les graduations imprimées')
image('Documents/C16-regle.png',16,127,171,18.5)
image('Documents/G392-regle.png',232,127,126,20.9)
leg(16,154,'C16   /   Barre de 50 mètres')
leg(232,154,'G392   /   Du zéro au dix, sur la feuille redressée')
tableau(161,[20,61,115,173,228,288],['Feuille','Tronçon','Extrémités en px','Pixels par mètre','Portée déduite','En décalant chaque extrémité de 1 px'],[
 [r['feuille'],r['debut_m']+' à '+r['fin_m']+' m',r['u_debut']+' et '+r['u_fin'],fr(float(r['px_m']),3),fr(float(r['largeur_m']),3),' à '.join(fr(float(r[f]),3) for f in ['minimum_m','maximum_m'])] for r in lire('Regles.csv')])
note(16,214,'Limites du dessin','La règle de C16 varie selon le tronçon. Sur G392, un décalage de lecture aux extrémités suffit à inclure la variante. D148 reprend l’échelle calculée dans l’Atlas à partir du modèle.',122)
note(148,214,'Lecture dans Blender','Sur les deux parois, 25 stations communes vont de 5,20 à 6,40 m vers l’est, par pas de 5 cm. Les trois coupes, décalées de 25 cm en hauteur, donnent de 28,218 à 28,251 m.',122)
note(280,214,'Précision à retenir','Les millimètres servent à refaire les calculs. Le changement d’échelle domine les variations du pointé. Aucun des tests ne permet de fixer définitivement la position des maçonneries.',122)
seg(16,248,404,248,line,.3)
txt(16,256,'SOURCES ET REPRODUCTION',9,'B',teal)
para(16,263,'Édouard Corroyer, 28 Fi 148 (1873) et figure 16 (1877). Paul Gout, Le Mont-Saint-Michel, planche XXXV (1910), état après restauration. Détail des provenances dans Documents/Sources.csv. Variante Mont-Saint-Michel-Voutes.blend, révision 67fee9c. Les repères en plan sont locaux.',386,10.1,5)
end()
P.save()
