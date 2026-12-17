"""Planche et relevé XYZ du projet, incluant les tracés antérieurs et les hauteurs des ressauts."""
from dessin import *
from reportlab.lib.pagesizes import landscape,A3
from reportlab.lib.units import mm
from math import sin,cos
import ezdxf
W,H=landscape(A3)
c=Canvas(str(D/'Plan-Terrasses.pdf'),pagesize=(W,H))
c.setTitle('Terrasses du bourg   /   calage et profils   /   V.33')
d=ezdxf.new('R2010');d.units=6;m=d.modelspace()
for n,k in [('Depose',1),('Reprise',4),('Palier',5),('Existant',8),('Montee',30),('Descente',6),('Appuis',3),('Cameras',5)]:d.layers.add(n,color=k)
boite(c,0,0,W,H,paille);boite(c,0,0,765,H,'#edf0e7')
unite=mm*10/3
def pt(x,y,*z):return 48+(float(x)-46)*unite,64+float(y)*unite
def trace(t,col,w,layer):
    m.add_polyline3d(t,dxfattribs={'layer':layer})
    for p,q in zip(t,t[1:]):ligne(c,*pt(*p),*pt(*q),col,w)
for i in range(50,121,5):
    ligne(c,*pt(i,0),*pt(i,75),'#cdd5c7',.4)
    if i%10==0:texte(c,pt(i,0)[0],46,str(i),9,'texte',gris,'c')
for j in range(0,76,5):
    ligne(c,*pt(46,j),*pt(120,j),'#cdd5c7',.4)
    if j%10==0:texte(c,40,pt(46,j)[1]-3,str(j),9,'texte',gris,'d')
def vect(r,ks):return tuple(float(r[k]) for k in ks)
for l in table('Axes').values():trace(l,'#96a49f',2.3,'Existant')
for p in lire('Depose'):trace([vect(p,'xyz'),vect(p,'uvw')],'#bd907c',1.12,'Depose')
s=lire('Profils')
for p in s:trace([vect(p,['x','y','dessus']),vect(p,['u','v','dessus'])],'#15604d',2.78,'Reprise')
trace([(63.15+1.94*cos(t),68.91+1.94*sin(t),39.726) for t in [i*1.395/24-1.448 for i in range(25)]],encre,2,'Palier')
trace([p['eye'] for p in table('Vol')],roux,1.66,'Montee')
desc=[vect(r,'xyz')for r in lire('Trajet-Descente')]
m.add_polyline3d(desc,dxfattribs={'layer':'Descente'})
for r in lire('Racines'):
    a=vect(r,'xyz')
    m.add_point(a,dxfattribs={'layer':'Appuis'})
    rond(c,*pt(*a),1.32,'#8da037')
for i,p in enumerate(poses,1):
    xyz=vect(p,'xyz');x,y=pt(*xyz)
    dx,dy={1:(17,-9),2:(-16,-9),12:(1,19),13:(-19,19),14:(-6,-21),3:(0,-18),6:(11,-26),9:(-13,24),10:(22,6),8:(16,-25),11:(-6,25),7:(17,10),4:(9,-14)}.get(i,(0,0))
    ligne(c,x,y,x+dx,y+dy,encre,1);rond(c,x,y,2.2,encre);x+=dx;y+=dy
    rond(c,x,y,12,paille);rond(c,x,y,10,encre)
    texte(c,x,y-3.5,'%02d'%i,9.3,'fort',blanc,'c')
    m.add_circle(xyz,.29,dxfattribs={'layer':'Cameras'})
    m.add_text('%02d'%i,height=.47,dxfattribs={'layer':'Cameras'}).set_placement(xyz)
texte(c,44,H-32,'LE MONT-SAINT-MICHEL     /     VILLAGE      +      V.33',11,'fort')
texte(c,44,H-64,'Les jardins suspendus',26,'titre')
for a,b,n in [(50,69,'Châtelet'),(53,47,'La Croix'),(72,71,'Palier'),(82,45,'Le lacet'),(101,55,'Les cours'),(85,10,'Grande Rue')]:
    texte(c,*pt(a,b),n,14,'ital')
x,y=pt(52,9)
for k in range(2):boite(c,x+5*k*unite,y,5*unite,4,[encre,'#9da696'][k])
for k in range(3):texte(c,x+k*5*unite,y-13,str(5*k)+(' m'if k==2 else ''),9,'texte',gris,'c')
texte(c,x,y+14,'1 / 300   SUR A3 À 100 %',9,'fort')
texte(c,44,20,'Axes X et Y du modèle, en mètres. Les hauteurs Z sont propres au film. Le fichier DXF contient aussi la descente.',10,'texte',gris)
texte(c,792,H-38,'01    /    IMPLANTATION',11,'fort',roux)
texte(c,792,H-78,'Les quatorze cadrages',30,'titre')
texte(c,W-41,H-77,'Z   /   m',10,'fort',gris,'d')
for i,(n,t,ref,_) in enumerate(stations):
    y=H-111-i*22.8
    texte(c,792,y,'%02d'%n,12,'fort',roux)
    texte(c,830,y,t,13,'texte')
    texte(c,W-41,y,('%0.1f'%float(poses[n-1]['z'])).replace('.',','),11,'texte',gris,'d')
ligne(c,792,421,W-41,421)
for k,(col,nom) in enumerate([('#15604d','Couronnements repris'),('#bd907c','Anciens tracés masqués'),('#96a49f','Murs de la montée conservés'),('#8da037','Plantations et appuis'),(roux,'Trajectoire de la montée')]):
    y=392-21*k;ligne(c,794,y+4,820,y+4,col,2.8);texte(c,831,y,nom,12)
texte(c,792,265,'Linéaire des murs',23,'titre')
for j,q in enumerate(['Palier','Croix','Lacet','Cours']):
    val=sum(float(r['longueur']) for r in s if r['zone']==q)
    y=231-27*j
    texte(c,792,y,q,12,'fort')
    boite(c,875,y,2.81*val,9,'#548266')
    texte(c,W-41,y,('%0.2f m'%val).replace('.',','),12,'texte',encre,'d')
bloc(c,792,110,'Longueurs horizontales des axes droits. La bordure cintrée du palier est indiquée séparément. Les tracés servent au calage de la maquette et restent à confronter à un relevé des fonds de cour.',345,12,17)
c.showPage()
boite(c,0,0,W,H,paille)
texte(c,44,H-41,'02    /    PROFILS DÉVELOPPÉS      +      V.33',11,'fort',roux)
texte(c,44,H-90,'Les changements de niveau',32,'titre')
texte(c,44,H-120,'Longueur et hauteur à la même échelle. Les cotes extrêmes donnent le dessus du chaperon en mètres dans le modèle.',13,'texte',gris)
for i,nom in enumerate(['Sous la pelouse','Traverse','Mur du verger','Bas du verger','Rive de la cour','Rive de la courette']):
    x=44+(i%2)*559;y=H-326-218*(i//2)
    rang=[r for r in s if r['mur']==nom]
    h=[float(r['dessus']) for r in rang]
    L=sum(float(r['longueur'])for r in rang)
    e=min(482/L,116/(max(h)-min(h)+.68))
    texte(c,x,y+158,nom,20,'titre')
    texte(c,x+504,y+158,('L    %.2f m'%L).replace('.',','),11,'fort',gris,'d')
    ligne(c,x,y+143,x+504,y+143)
    z0=min(h)-.66
    t=x
    for r,z in zip(rang,h):
        b=float(r['longueur'])*e
        boite(c,t,y,b,(z-z0)*e,'#c5d4c6')
        ligne(c,t,y+(z-z0)*e,t+b,y+(z-z0)*e,encre,2.8)
        ligne(c,t,y,t,y+(z-z0)*e,blanc,.85);t+=b
    for a,z in [(x,h[0]),(t,h[-1])]:
        texte(c,a,y+(z-z0)*e+6,('%.2f'%z).replace('.',','),10,'fort',roux,'g' if a==x else 'd')
    ligne(c,x,y,t,y,gris,.65)
    texte(c,x,y-15,'0',10,'texte',gris)
    texte(c,t,y-15,('%.2f m'%L).replace('.',','),10,'texte',gris,'d')
texte(c,44,24,'La bande grisée est coupée pour la lecture. Elle ne représente ni le terrain naturel ni une cote de fondation.',10,'texte',gris)
# Comparer les deux anciennes lèvres sur un même plan vertical, dans le sens de la marche.
c.showPage()
boite(c,0,0,W,H,paille)
texte(c,44,H-41,'03    /    DÉTAIL DU PALIER      +      CAMÉRA 13',11,'fort',roux)
texte(c,44,H-88,'La jonction sous la courtine',33,'titre')
image(c,png('Avant',13),44,423,541,304.31)
image(c,png('Apres',13),605,423,541,304.31)
texte(c,44,400,'V.32    /    Une lame de pierre à droite des marches',11,'fort')
texte(c,605,400,'V.33    /    Le couronnement rejoint le grand mur',11,'fort')
rang=[r for r in s if r['mur']=='Sous la courtine']
a,b=vect(rang[0],'xy');u,v=vect(rang[-1],'uv')
from math import hypot
L=hypot(u-a,v-b)
def en_coupe(x,y,z):
    d=((x-a)*(u-a)+(y-b)*(v-b))/L
    return 72+51*d,56+51*(z-39)
for k in range(40,46):
    _,j=en_coupe(a,b,k)
    ligne(c,72,j,467,j,bord,.6)
    texte(c,61,j-3,str(k),10,'texte',gris,'d')
for r in lire('Depose'):
    if 38767<=int(r['face'])<=38887:
        ligne(c,*en_coupe(*vect(r,'xyz')),*en_coupe(*vect(r,'uvw')),'#bd907c',1.42)
precedent=None
for r in rang:
    h=float(r['dessus'])
    p=en_coupe(*vect(r,'xy'),h);q=en_coupe(*vect(r,'uv'),h)
    if precedent:ligne(c,*precedent,*p,encre,2.4)
    ligne(c,*p,*q,encre,3.5);precedent=q
ligne(c,72,56,467,56,gris)
texte(c,72,40,'0 m',10,'texte',gris)
texte(c,467,40,('%.2f m'%L).replace('.',','),10,'texte',gris,'d')
texte(c,531,336,'Deux tracés, une seule rive',23,'titre')
bloc(c,531,300,'Dans le modèle précédent, une dalle gagnait 3,31 m de hauteur sur environ 1,3 m de longueur horizontale. Elle prolongeait le relief du soutènement jusque sur le parapet. Sur le côté opposé, deux couvertines se croisaient près du panneau.',555,14,20)
bloc(c,531,196,'La nouvelle rive comporte sept paliers de pierre. Le niveau des dalles varie de 39,63 à 41,48 m. Ces valeurs décrivent la restitution et ne constituent pas des mesures prises sur place.',555,14,20)
for x,k,t in [(531,'#bd907c','Tracés précédents'),(786,encre,'Nouveau profil')]:
    ligne(c,x,99,x+31,99,k,2.8);texte(c,x+45,95,t,12)
texte(c,531,52,'Projection sur le nouvel axe, de la courtine vers les marches. Z du modèle en mètres.',10,'texte',gris)
c.save();d.saveas(J/'Terrasses.dxf')
