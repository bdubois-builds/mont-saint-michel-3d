"""Planche comparative sur fond d’archives. Formats en millimètres."""
from feuille import *
from donnees import *
from functools import partial
f=formatfr
sign=lambda x,n=2:('+' if float(x)>0 else '')+formatfr(x,n)
vert='#02695D'; rouille='#A44021'; acier='#24486D'; pal='#E4F0E9'
K=contours()
noms=['Trente-Cierges','Saint-Martin']
def tableau(x,y,largeurs,rows,pas=10,pt=10.5):
    for ri,row in enumerate(rows):
        box(x,y+ri*pas,sum(largeurs),pas,ink if not ri else w if ri%2 else '#E5E9E5')
        for i,(t,large) in enumerate(zip(row,largeurs)):
            if not t:continue
            px=x+sum(largeurs[:i])
            txt(px+(3 if i==0 else large-3),y+ri*pas+pas*.5+1.4,t,pt if ri else pt-.6,'B' if not ri or not i else 'R',w if not ri else ink,'l' if i==0 else 'r',large-5)
def badge(x,y,t,s,a):
    box(x,y,a,25,pal)
    txt(x+4,y+11,t,17,'S',vert);leg(x+4,y+19,s,a-6)
def fond(k,x,y,a,h,rec=None):
    return image('Documents/'+k+'.jpg',x,y,a,h,rec)
def points(tr,k,zone,d):
    p0,p1,p2=[tr(*repere(k,zone,t)) for t in ['haut','bas','cle']]
    seg(*p0,*p1,w,1.12);seg(*p0,*p1,rouille,.52)
    for i,(xx,yy) in enumerate([p0,p1,p2]):
        seg(xx-3,yy,xx+3,yy,w,1.38)
        seg(xx-3,yy,xx+3,yy,rouille,.55)
        if i==2:rond(xx,yy,1.1,rouille,w,.3)
    x,y=p1[0]+d,p1[1]-17
    box(x-11,y-3.6,22,7.2,rouille)
    txt(x,y+1.3,str(int(G[k][zone]['etage']))+' px',10,'B',w,'c')
def edifice(tr,k,x,y,a,h,section='-2.0'):
    fenetre(x,y,a,h)
    for s in ['TC','SM','dalle']:
        for l in K[section][s]:
            if len(l)<2:continue
            pts=[tr(*project(k,n,z)) for n,z in l]
            if max(px for px,py in pts)<x or min(px for px,py in pts)>x+a:continue
            trace(pts,w,.66)
            trace(pts,vert,.34)
    P.restoreState()
def rep(x,y,s,c):
    seg(x,y-1.2,x+8,y-1.2,c,.9)
    txt(x+11,y,s,9.2,'B',c)
def etage(z,champ='sol_a_sol'):return valeur('G341',z,champ)
def met(r):return [f(r['blender_m'])+' m',f(r['lecture_m'])+' m',sign(100*float(r['lecture_moins_blender_m']),0)+' cm',f(r['sensibilite_basse_m'])+' à '+f(r['sensibilite_haute_m'])+' m']
debut(1,'Le transept au-dessus des cryptes','01    /    Hauteurs comparées','Variante des voûtes   •   Contrôle sur archives')
leg(16,39,'NORD     /     TRENTE-CIERGES')
txt(264,39,'SAINT-MARTIN     /     SUD',9,'B',slate,'r')
tr=fond('G341',16,43,248,152)
# Cadre rétropojeté depuis T478. Aucune retouche locale de l’image ou du dessin.
cadre=[tr(*project('G341',(1522-u)*30/323,80.61+(1223.5-v)*30/323)) for u,v in [(1320,1050),(1740,1050),(1740,1202),(1320,1202)]]
trace(cadre+cadre[:1],w,.95)
trace(cadre+cadre[:1],acier,.5,[3,1.3])
for z,d in [('TC',19),('SM',-19)]:points(tr,'G341',z,d)
rep(16,202,'Zone de recalage au-dessus des sols',acier)
rep(129,202,'Traits de sol et premier contour de voûte',rouille)
txt(16,210,'Dessin de Corroyer de 1875 reproduit par Paul Gout, tome II, p. 341. Extrait tourné de 90° et présenté en niveaux de gris.',9,'R',slate,'l',250)
titre(277,47,'Décision de restitution')
para(277,56,'Conserver la variante pour la visite. La seconde image rend plausible la position des sols. Les deux dessins de Corroyer partagent une même origine et laissent la forme précise des voûtes à confirmer.',126,11.6,5.8)
badge(277,85,'−4 cm','NORD    /    DESSIN MOINS 3D',61)
badge(343,85,'+11 cm','SUD    /    DESSIN MOINS 3D',61)
note(277,121,'Un calage en partie haute','La règle de la coupe AD50 1 Fi 5-478 donne 323 pixels pour 30 m. La superposition des parties hautes donne pour le tirage publié par Gout une rotation de −1,39° et 12,33 pixels par mètre. Les sols et les cryptes sont exclus de cet ajustement.',126)
note(277,166,'Ce que mesurent les écarts','Chaque hauteur va du dallage du transept au sol de la crypte du même côté. Dans Blender, la valeur est la moyenne des deux sections courantes à 2 m de part et d’autre de la croisée. Le sol nord dépasse le sud de 0,74 m dans la variante.',126,rouille)
tableau(16,217,[79,43,44,44,52,49,77],[['Distance verticale','Tracé de 1875','Réf. AD50','Blender','Tirage Gout','Écart','Sensibilité du tirage']]+[[label,str(int(G['G341'][z]['etage']))+' px',f(valeur('T478',z)['lecture_m'])+' m',*met(etage(z))] for z,label in zip(['TC','SM'],noms)],11)
para(16,259,'La dernière colonne donne les valeurs extrêmes obtenues en décalant chaque trait de ±2 pixels et en variant la fenêtre de recalage. Elle décrit la sensibilité de la lecture graphique. Les erreurs d’échelle de la feuille de référence, les déformations locales du papier et les transformations du monument restent à évaluer.',388,10.2,5,slate)
end()
debut(2,'Du dallage à la clé des voûtes','02    /    Coupes Blender','Sections projetées sur le dessin de 1875')
for z,x,region,label in [('TC',16,(0,195,246,133),'NORD     /     Notre-Dame-des-Trente-Cierges'),('SM',214,(313,195,246,133),'SUD     /     Saint-Martin')]:
    leg(x,39,label,190)
    tr=fond('G341',x,43,190,103,region)
    edifice(tr,'G341',x,43,190,103)
    points(tr,'G341',z,31 if z=='TC' else -31)
    r=etage(z,'dallage_au_premier_trait')
    txt(x,153,'Premier contour à '+str(int(float(r['distance_px'])))+' px du sol haut, soit environ '+f(r['lecture_m'])+' m.',10.4,'B',rouille)
rep(16,163,'Coupe Blender à 2 m à l’ouest, projetée sans retouche',vert)
rep(167,163,'Lecture graphique',rouille)
txt(404,163,'La profondeur réelle du trait sur le dessin reste indéterminée.',9,'R',slate,'r')
rows=[['Crypte','Section','Sol bas Z','Intrados Z','Sol haut Z','Hauteur libre','Sol haut à intrados']]
for r in tab('Blender'):
    rows.append([noms[int(r['zone']=='SM')],{'-2.0':'Ouest','0.002':'Doubleau','2.0':'Est'}[r['E']],*[f(r[t],3)+' m' for t in ('sol','intrados','dallage','hauteur_libre','dalle_vers_intrados')]])
tableau(16,171,[60,39,46,50,50,60,83],rows,8.5,10)
note(16,241,'Travée courante et doubleau','Sous le doubleau, la hauteur libre diminue de 36 cm au nord et de 22 cm au sud par rapport aux deux travées. Les traits du dessin peuvent mêler coupe et arrière-plan. Une mesure à la clé de chaque arc lèverait cette ambiguïté.',184)
note(214,241,'Interprétation du premier trait','Les traits sont proches des profils courants à 3 cm au nord et 2 cm au sud. Le même calcul sur la feuille AD50 repère le bord du trait un pixel plus haut que le pointage initial. Ce seul choix représente déjà 9 cm. Les millimètres du tableau décrivent le modèle.',190,rouille)
end()
debut(3,'Les points à vérifier sur place','03    /    Limites du calage','Préparation du relevé   •   Feuille de contrôle')
titre(16,45,'La figure de 1877')
fond('C18',16,51,114,78)
fond('regle',16,132,114,12)
leg(16,151,'Corroyer, fig. 18    /    Extraits à deux agrandissements',114)
note(138,58,'Une échelle à écarter','La barre imprimée de 50 m occupe environ 470 pixels. Prise au pied de la lettre, elle donne à peine 18 m entre les pignons visibles. Les plans de l’église haute indiquent environ 37 à 38 m. La figure reste utile pour lire la disposition générale.',98,rouille)
para(138,116,'Les deux sols sont séparés d’un seul pixel après correction du niveau de chaque bras. Cette image ne permet pas de fixer leur dénivelé.',98,10.5,5.1,slate)
titre(249,45,'L’entraxe des absides',155)
para(249,55,'Les treize sections en plan entre E +5,55 et +6,15 m donnent de '+f(J['plage'][0],3)+' à '+f(J['plage'][1],3)+' m. Le tableau retient la section à E +5,85 m et la compare aux pointages des plans.',155,10.5,5.1)
pp={r['feuille']:r for r in tab('Plans')}
tableau(249,81,[67,42,46],[['Feuille','Entraxe','Plan moins 3D']]+[[l,f(pp[k]['plan_m'],3)+' m',sign(pp[k]['plan_moins_blender_m'],3)+' m'] for l,k in [('Gout, pl. XXXV','G392'),('AD50, 28 Fi 148','D148'),('Corroyer, fig. 16','C16')]],9.6,9.6)
para(249,129,'La variante mesure '+f(J['entraxe'],3)+' m. Gout a servi au placement. Les autres plans demandent de vérifier la position des parements et les états représentés avant de déplacer une chapelle.',155,10.4,5.1,slate)
seg(16,159,404,159,line)
titre(16,171,'Relevé commun aux deux bras')
para(16,180,'Rattacher les deux sols hauts à un même repère. Reporter ensuite chaque distance dans sa verticale. Photographier la mire et les deux extrémités des trois profils. Conserver le nord à gauche sur les coupes transversales.',388,10.5,5.2)
tableau(16,193,[67,65,67,58,63,68],[['Crypte','Repère et unité','Sol haut à sol bas','Clé ouest¹','Doubleau¹','Clé est¹'],['Trente-Cierges','','','','',''],['Saint-Martin','','','','','']],11)
txt(16,233,'¹ Distance verticale depuis le sol haut jusqu’à l’intrados. Noter aussi la position des axes d’abside et la cote de chaque point de mesure.',9.3,'R',slate)
note(16,246,'Fonds documentaire','AD50, 1 Fi 5-478, 28 Fi 137 et 148. Corroyer, édition de 1877, fig. 16 à 18. Gout, 1910, t. II, p. 341 et pl. XXXV. Les fichiers Sources.csv et Notices-POP.csv donnent la provenance et les liens.',185)
note(214,246,'Critère pour l’intégration','Obtenir une coupe cotée indépendante ou les cotes actuelles dans un repère commun. En cas de changement, reprendre les seuils et les paliers, puis contrôler les maillages et les trajectoires avant de remplacer le master.',190,rouille)
end()
P.save()
