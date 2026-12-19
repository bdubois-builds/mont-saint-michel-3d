"""Planches métriques vectorielles du carnet. Les cotes sont celles de la maquette."""
from reportlab.lib.colors import HexColor
from math import ceil, floor
from edition import lire, H, ENCRE, PIN, CRAIE, ROUILLE, GRIS, SERIF, GRAS, SANS, PAPIER

def fr(x):
    return f'{x:.1f}'.replace('.',',')

def plan(c,p):
    c.page('trajet','Le contournement du calvaire','A     /     Plan de détail')
    x,y=48,154
    e=197
    def place(q):return x+e*(q[0]-93.04),y+e*(-19.96-q[1])
    c.rect(x,y,833,494,'#ebece1')
    for i in range(8):
        u=x+e*(.46+i*.5)
        c.trait([(u,y),(u,y+494)],'#dee1d5')
    for i in range(5):
        v=y+e*(.04+i*.5)
        c.trait([(x,v),(x+833,v)],'#dee1d5')
    for i,palier in enumerate(p['socle']):
        verts=list(map(place,palier['contour']))
        a=c.c.beginPath()
        a.moveTo(verts[0][0],H-verts[0][1])
        for u,v in verts[1:]:a.lineTo(u,H-v)
        a.close()
        c.c.setLineWidth(1.25)
        c.c.setStrokeColor(HexColor('#9a8e7e'))
        c.c.setFillColor(HexColor(['#e5dac4','#d3c5af','#c6b7a0','#baaa93'][min(i,3)]))
        c.c.drawPath(a,fill=1)
    c.texte(*place((94.10,-21.04)),'Socle',16,GRAS,ENCRE,'c')
    for etat,col in [('avant',ROUILLE),('apres',PIN)]:
        q=p['passage'][etat]
        c.c.setDash(4,5)
        c.trait(list(map(place,q['droite'])),col,1.8)
        c.c.setDash()
        c.trait(list(map(place,q['axe'])),col,3.8)
        for pt in (q['axe'][0],q['axe'][-1]): c.disque(*place(pt),5,ENCRE)
    u,v=place(p['passage']['avant']['droite'][24])
    c.disque(u,v,7,ROUILLE)
    c.disque(u,v,3,PAPIER)
    c.trait([(u+7,v-7),(u+73,v-92),(u+107,v-92)],ROUILLE,1.3)
    c.texte(u+114,v-86,'Contact initial',17,GRAS,ROUILLE)
    c.texte(824,193,'N',16,GRAS,ENCRE,'c')
    c.trait([(824,256),(824,205),(818,219),(824,205),(830,219)],ENCRE,2)
    c.texte(816,600,'1 m',14,GRAS,ENCRE,'d')
    c.trait([(816-e,605),(816-e,612),(816,612),(816,605)],ENCRE,2)
    for k,(t,col) in enumerate([('Axe V64',ROUILLE),('Axe V65',PIN),('Bande droite du relevé, à 30 cm',GRIS)]):
        xx=48+183*k
        if k==2:c.c.setDash(4,5)
        c.trait([(xx,685),(xx+48,685)],col,2 if k==2 else 4)
        c.c.setDash()
        c.texte(xx+62,691,t,16,GRAS,col)
    c.texte(917,189,'Au ras des marches',27,SERIF,ENCRE)
    c.para(917,230,'La ligne pointillée de la V64 mord sur le gradin. Au repère orange, la sonde atteint le soubassement, 46,7 cm au-dessus de la cote attendue.',286,18)
    c.texte(917,421,'43,1 cm',39,SERIF,PIN)
    c.para(917,453,'Déplacement horizontal maximal de la caméra sur les 58 premières images du plan P034. Les deux extrémités restent fixes.',282,17)
    c.para(917,604,'Le passage longe encore la marche basse. Le contrôle porte sur la saillie haute.',281,17)
    c.texte(48,729,'Projection horizontale des axes et des gradins de la maquette. P034 suit le tracé de gauche à droite, en sens inverse de l’axe du relevé.',15,SANS,GRIS)
    c.c.showPage()

def coupes(c,p):
    c.page('profils','Quatre profils de marche','B à D     /     Détail des reprises')
    def ligne(x,y,col,t):
        c.trait([(x,y),(x+52,y)],col,3)
        c.texte(x+63,y+5,t,15,GRAS,col)
    c.c.setDash(5,3)
    ligne(48,155,ROUILLE,'V64')
    c.c.setDash()
    ligne(195,155,PIN,'V65')
    c.texte(366,160,'Hauteurs en mètres dans le modèle. Les deux points repèrent les sondes du contrôle initial.',16,SANS,GRIS)
    for k,q in enumerate(p['coupes']):
        x=48+604*(k%2)
        y=196+246*(k//2)
        c.trait([(x,y),(x+558,y)])
        titre=['B   Ruelle de l’Église','C   Premier accès au palier','C   Second accès au palier','D   Sous la promenade'][k]
        c.texte(x,y+32,titre,23,SERIF)
        a,b=q['temoins']
        def ecart(t):return fr(abs(q[t][b]-q[t][a])*100)
        c.texte(x+555,y+31,ecart('avant')+'  →  '+ecart('apres')+' cm',17,GRAS,PIN,'d')
        h=q['avant']+q['apres']
        mini=floor(min(h)*10)/10
        maxi=ceil(max(h)*10)/10
        t=q['abscisses']
        def X(i):return x+58+490*(t[i]-t[0])/(t[-1]-t[0])
        def Y(v):return y+188-127*(v-mini)/(maxi-mini)
        c.rect(X(a),Y(maxi),X(b)-X(a),127,'#eee6d4')
        for z in (mini,round((mini+maxi)*5)/10,maxi):
            c.trait([(X(0),Y(z)),(X(-1),Y(z))])
            c.texte(x+48,Y(z)+5,fr(z),14,SANS,GRIS,'d')
        for etat,col in [('apres',PIN),('avant',ROUILLE)]:
            if etat=='avant':c.c.setDash(5,4)
            c.trait([(X(j),Y(v))for j,v in enumerate(q[etat])],col,3 if etat=='apres' else 1.8)
            c.c.setDash()
            for j in (a,b):c.disque(X(j),Y(q[etat][j]),4.6 if etat=='apres' else 3,col)
        c.texte(x+57,y+214,q['axe']+'    /    Bande '+q['bande'],14,SANS,GRIS)
        c.texte(x+550,y+214,'Longueur '+fr(100*(t[-1]-t[0]))+' cm',14,GRAS,GRIS,'d')
    c.para(48,706,'Chaque profil suit une coupe droite qui traverse les deux sondes d’origine, prolongée de 41 cm de chaque côté. Les 93 hauteurs par version décrivent la première surface rencontrée depuis le haut. L’échelle verticale est adaptée à chaque coupe.',1155,16)
    c.c.showPage()

def ajouter(c):
    p=lire('Controle/profils.json')
    plan(c,p)
    coupes(c,p)

