"""Tracé métrique A3 et DXF en XYZ, en mètres dans le repère du film."""
from dessin import *
import ezdxf
from reportlab.lib.pagesizes import landscape,A3
from reportlab.lib.units import mm
W,H=landscape(A3)
c=Canvas(str(D/'Plan-Jardins.pdf'),pagesize=(W,H))
c.setTitle('Jardins de rue  /  Implantation et prises de vue  /  V32')
boite(c,0,0,W,H,paille)
boite(c,0,0,765,H,'#edf0e7')
d=ezdxf.new('R2010');d.units=6;m=d.modelspace()
for n,k in [('Couronnements',8),('Vol',30),('Terrasse',4),('Contacts',3),('Joints',1),('Cameras',5)]:d.layers.add(n,color=k)
def pt(x,y,*z):return 52+(float(x)-46)*mm*10/3,67+float(y)*mm*10/3
for i in range(50,116,5):
    ligne(c,*pt(i,0),*pt(i,70),'#cdd5c7',.4)
    if i%10==0:texte(c,pt(i,0)[0],49,str(i),9,'texte',gris,'c')
for j in range(0,71,5):
    ligne(c,*pt(46,j),*pt(116,j),'#cdd5c7',.4)
    if j%10==0:texte(c,40,pt(46,j)[1]-3,str(j),9,'texte',gris,'d')
def chemin(seq,col,ep,calque):
    m.add_polyline3d(seq,dxfattribs={'layer':calque})
    for p,q in zip(seq,seq[1:]):ligne(c,*pt(*p),*pt(*q),col,ep)
for i,p in enumerate(table('Axes').values()):chemin(p,'#4c756a'if i<3 else '#a6aea7',3.1 if i<3 else 2.2,'Couronnements')
chemin([p['eye'] for p in table('Vol')],roux,1.75,'Vol')
ligne(c,*pt(56.593,46.38),*pt(64.624,46.38),encre,3.5)
m.add_line((56.593,46.38,41.957),(64.624,46.38,41.957),dxfattribs={'layer':'Terrasse'})
for r in lire('Racines'):
    a=[float(r[k])for k in 'xyz'];mur=r['surface'].startswith('mur')
    m.add_point(a,dxfattribs={'layer':'Joints' if mur else 'Contacts'})
    rond(c,*pt(*a),1.65 if mur else .81,'#8f541d' if mur else '#799050')
for p in poses:
    xyz=[float(p[k])for k in 'xyz'];i=int(p['vue']);x,y=pt(*xyz)
    rond(c,x,y,12,paille);rond(c,x,y,10,encre)
    texte(c,x,y-3.5,'%02d'%i,9.4,'fort',blanc,'c')
    m.add_circle(xyz,.29,dxfattribs={'layer':'Cameras'})
    m.add_text('%02d'%i,height=.47,dxfattribs={'layer':'Cameras'}).set_placement(xyz)
texte(c,45,H-39,'MONT-SAINT-MICHEL     /     LE VILLAGE      +      LES JARDINS                                       V.32',11,'fort')
texte(c,45,H-77,'Le long de la montée',32,'titre')
for a,b,n in [(50.9,18,'Vers le Châtelet'),(53.2,39,'Croix de Jérusalem'),(71,48,'Les volées'),(78,30,'Le lacet'),(82,11,'Grande Rue')]:
    texte(c,*pt(a,b),n,15,'ital')
x,y=pt(55,8);e=mm*10/3
for k in range(2):boite(c,x+5*k*e,y,5*e,4,[encre,'#9da696'][k])
for k in range(3):texte(c,x+k*5*e,y-13,str(5*k)+(' m'if k==2 else ''),9,'texte',gris,'c')
texte(c,792,H-40,'IMPLANTATION    /    01',11,'fort',roux)
texte(c,792,H-84,'Les douze cadrages',30,'titre')
for i,(n,t,ref,_) in enumerate(stations):
    y=H-124-i*29
    texte(c,792,y,'%02d'%n,12,'fort',roux)
    texte(c,830,y,t,14,'texte')
    texte(c,W-41,y,('%0.1f m'%float(poses[n-1]['z'])).replace('.',','),11,'texte',gris,'d')
ligne(c,792,381,W-41,381)
texte(c,792,351,'Repères',21,'titre')
for i,(col,nom) in enumerate([(roux,'Trajectoire de montée  /  216 positions'),('#799050','Contacts au sol et dans les jardins'),('#4c756a','Murets végétalisés'),('#a6aea7','Autres couronnements du modèle'),(encre,'Caméras et mur de la Croix')]):
    y=319-i*24;ligne(c,792,y+4,811,y+4,col,3.4);texte(c,824,y,nom,12)
bloc(c,792,175,'Coordonnées en mètres dans le repère Blender. Les hauteurs indiquent la cote Z des caméras. Les points des massifs figurent les contacts avec le terrain. Les numéros reprennent les noms des caméras.',341,12,17)
texte(c,792,67,'A3 à 100 %    /    1:300    /    X vers la droite, Y vers le haut',11,'fort')
texte(c,792,42,'Document de restitution visuelle, sans valeur de relevé cadastral.',10,'texte',gris)
c.showPage();c.save()
d.header['$PDMODE']=34;d.header['$PDSIZE']=.029
d.saveas(J/'Jardins.dxf')
