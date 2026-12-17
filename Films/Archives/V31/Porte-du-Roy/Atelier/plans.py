"""Plan et profil établis dans le repère de la maquette. Le DXF est à l’échelle 1, en mètres."""
from papier import *
import papier,ezdxf
from ezdxf import units
p=J/'Trajet-Descente.csv'
c=list(csv.DictReader(open(p)))if p.exists()else []
cam=np.array([[float(q[k])for k in ('x','y','z')]for q in c])
def aide():
    doc=ezdxf.new('R2013',setup=True);doc.units=units.M;ms=doc.modelspace()
    for layer,col in [('FACADES',94),('LANTERNE',5),('AXE_3D',8),('CAMERA_3D',1),('PAVE',3),('VUES',2),('ANNOTATIONS',7)]:doc.layers.add(layer,color=col)
    ms.add_polyline3d(axe[::-1],dxfattribs={'layer':'AXE_3D'})
    ms.add_polyline3d(cam,dxfattribs={'layer':'CAMERA_3D'})
    for k,segment in fac.items():
        if k in ['39','79']:continue
        ms.add_lwpolyline(segment,dxfattribs={'layer':'LANTERNE' if k.startswith('79') else 'FACADES'})
    def note(x,y,t):
        ms.add_text(t,dxfattribs={'height':.53,'layer':'ANNOTATIONS'}).set_placement((x,y))
    for n,t in [(168,'Départ'),(137,'Vieille Auberge'),(107,'Mouton Blanc'),(72,'Auberge Saint-Pierre'),(61,'Clés et Sirène'),(54,'Les Lutins'),(39,'Artichaut'),(26,'Poste'),(0,'Porte du Roy')]:
        x,y,z=axe[n];ms.add_line((x,y),(x+5,y-2.85),dxfattribs={'layer':'ANNOTATIONS'});note(x+5.4,y-3.1,t)
    for q in csv.DictReader(open(J/'Sols.csv')):
        v,w=np.array(fac[q['facade']]);e=(w-v)/np.linalg.norm(w-v)
        u=v+e*float(q['abscisse_locale'])+.53*np.array([-e[1],e[0]])
        ms.add_point((*u,float(q['altitude_pave'])),dxfattribs={'layer':'PAVE'})
    for q in csv.DictReader(open(J/'Vues.csv')):
        a,b,h=[float(q[x])for x in ['x','y','z']];ms.add_circle((a,b,h),.16,dxfattribs={'layer':'VUES'})
    note(35,-123,'Grande Rue   /   V31   /   Implantation de travail   /   Blender, 1 unité = 1 m')
    path=J/'Grande-Rue.dxf';doc.saveas(path)
    assert not ezdxf.readfile(path).audit().errors
if len(c):aide()
d=Livre('Plan-Descente','La Grande Rue • Plan de travail et profil',landscape(A3),1);t=d.texte;d.n=1
d.box(0,0,d.w,d.h,ecru)
d.leg(43,40,'LE MONT-SAINT-MICHEL    /    V31    /    A3 PAYSAGE')
t(42,86,'De Saint-Pierre à la porte du Roy',35,'titre',foret)
t(1144,42,'01    /    01',12,'fort',argile,'d')
t(1144,83,'PLAN DE LA MAQUETTE    •    1  /  400',13,'fort',foret,'d')
d.ligne(42,108,1144,108)
dessiner_plan(d,74,462,2.5*mm,True)
d.ligne(42,536,1144,536)
d.leg(43,569,'PROFIL DE LA RUE    /    Z DU MODÈLE EN MÈTRES')
coupe(d,70,592,665,125)
t(70,764,'Le profil suit le pavé sur 168 m. Les hauteurs sont amplifiées pour faire ressortir les changements de pente.',12,'texte',gris)
d.leg(797,569,'SENS DE LECTURE')
for j,(col,label)in enumerate([(foret,'Axe de la rue et sens du parcours'),(argile,'Portion filmée, images 505 à 612'),(olive,'Devantures du côté des Lutins'),(froid,'Façades opposées et passerelle')]):
    y=599+j*22;d.ligne(797,y-3,819,y-3,col,3.4);t(831,y,label,12.5,'texte',foret)
d.bloc(797,703,340,'Positions et alignements repris dans Blender. Les traits indiquent les faces de travail, sans dessiner de parcelles hypothétiques. Le nord correspond à l’axe Y du projet.',12.1,16)
d.ligne(42,787,1144,787);t(42,811,'ÉTUDE DE RESTITUTION    /    IMPRIMER À 100 % POUR CONSERVER L’ÉCHELLE DU PLAN',10.5,'fort',gris)
t(1144,811,'GRANDE RUE    /    31',10.5,'fort',argile,'d')
d.fin()
