"""Carnet A3 paysage. Les images Cycles et les figures doivent déjà être calculées."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3,landscape
from PIL import Image
import json,csv,os
D=Path(__file__).resolve().parents[1]
I=D/'Images'
b=json.loads((D/'Mesures/bilan.json').read_text())
assert b['L21-stable']['V44']['n']==133
W,H=landscape(A3)
c=canvas.Canvas(str(D/'Mont-V44.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Les tourelles du Châtelet · Mesures et restitution')
c.setAuthor('Mont-Saint-Michel 3D · Atelier de restitution')
for k,m in [('n','open-sans/OpenSans-Regular'),('b','open-sans/OpenSans-Semibold'),('s','liberation/LiberationSerif-Regular'),('i','liberation/LiberationSerif-Italic')]:
    fm.registerFont(TTFont(k,os.environ.get('POLICES','/usr/share/fonts/truetype')+'/'+m+'.ttf'))
ink='#123c39';sub='#415e59';red='#a44829';grey='#b4c3b9';paper='#faf9f5';pale='#e9efea'
def rect(x,y,w,h,t):
    c.setFillColor(HexColor(t));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def ln(x,y,X,Y,t=grey,ep=.9):
    c.setStrokeColor(HexColor(t));c.setLineWidth(ep);c.line(x,H-y,X,H-Y)
def txt(x,y,text,font='n',size=15,color=ink,align='left'):
    c.setFillColor(HexColor(color));c.setFont(font,size)
    a=fm.stringWidth(text,font,size);X=x-({'right':a,'center':a*.5}.get(align,0))
    assert 0<=X and X+a<W and 0<y<H,(text,X,X+a,y)
    c.drawString(X,H-y,text)
def para(x,y,w,text,size=15,lh=22,color=sub,font='n'):
    line=''
    for word in text.split():
        trial=(line+' '+word).lstrip()
        if fm.stringWidth(trial,font,size)>w:
            txt(x,y,line,font,size,color);y+=lh;line=word
        else:line=trial
    if line:txt(x,y,line,font,size,color)
    return y
def photo(n,x,y,w,h,fit='cover',dx=.5,dy=.5):
    f=I/n
    with Image.open(f)as im:X,Y=im.size
    scale=(max if fit=='cover' else min)(w/X,h/Y)
    c.saveState();p=c.beginPath();p.rect(x,H-y-h,w,h);c.clipPath(p,stroke=0)
    c.drawImage(str(f),x+(w-X*scale)*dx,H-y-h+(h-Y*scale)*(1-dy),X*scale,Y*scale)
    c.restoreState()
def page(i,theme,title,legend):
    rect(0,0,W,H,paper)
    txt(50,40,'M O N T - S A I N T - M I C H E L     /     A T E L I E R   3 D','b',11,sub)
    txt(W-50,40,'V44     /     '+theme.upper(),'b',12,red,'right')
    ln(50,55,W-50,55)
    txt(50,110,title,'s',43)
    txt(51,140,legend,'n',16,sub)
    ln(50,781,W-50,781)
    txt(50,809,'Le Châtelet     /     Tourelles      •      © IGN, LiDAR HD 0367-6847, 4 mars 2026, édition du 20 novembre 2026','n',11.5,sub)
    txt(W-50,809,'V44      /      0'+str(i)+'    —    08','b',12,ink,'right')
def rep(x,y,note):
    txt(x,y,note,'b',12,red)
def note(x,y,label,t,w=327):
    txt(x,y,label,'s',25)
    end=para(x,y+30,w,t,14.4,20.8)
    assert end<773,(label,end)
def paire(n,leg1,leg2):
    for x,label,name,leg in [(50,'V43',n+'-avant.jpg',leg1),(606,'V44',n+'-apres.jpg',leg2)]:
        photo(name,x,173,533,320,'contain')
        txt(x,523,label,'b',14,red)
        para(x+52,523,475,leg,14.5,20)
    ln(50,589,W-50,589)
def fin():c.showPage()
page(1,'Restitution extérieure','Les deux tourelles du Châtelet','Mont-Saint-Michel   /   Relevé des hauteurs, continuité de la terrasse et contrôle du seuil d’entrée')
photo('Matiere-Tourelles.jpg',50,169,745,447,'contain')
for i,(val,l,desc)in enumerate([
    ('2,15 m','Écart initial','Sur les 133 échos retenus au diagnostic L21.'),
    ('2,97 cm','Après recalage','Même sélection et même mesure verticale, en valeur absolue médiane.'),
    ('11,31 cm','Au 90e centile','Neuf mesures sur dix se situent sous cette valeur sur la terrasse étudiée.')]):
    yy=173+155*i
    ln(829,yy,1140,yy)
    txt(829,yy+51,val,'s',41,red)
    txt(829,yy+80,l,'b',15)
    para(829,yy+104,316,desc,13.6,18.6)
rep(50,640,'01    /    RENDU CYCLES    •    VUE DU NORD-EST')
para(50,684,1060,'Le décalage venait en grande partie de la géométrie. La terrasse était trop haute, deux anneaux de créneaux empiétaient sur le passage et le volume voisin recouvrait une partie de la tourelle ouest. La nouvelle terrasse dégage le pied des mâts et la couverture se lit derrière les parapets.',17,25)
fin()
page(2,'Fonds de référence','Lire la façade depuis le parvis','Les photos renseignent les proportions et les détails de pierre. Le LiDAR donne les hauteurs dans le repère du master.')
for num,x,w,l,cred in [(25,50,384,'Couronnement et mâchicoulis','Vi..Cult...    /    CC BY-SA 3.0'),(14,463,300,'Entrée et piédroits','Ptyx    /    CC BY-SA 4.0'),(22,795,345,'Jonction au logis','MARELBU    /    CC BY 3.0')]:
    rect(x,174,w,373,pale)
    photo('Reference-'+str(num)+'.jpg',x,174,w,373,'contain')
    txt(x,575,l,'b',15)
    txt(x,597,'Vue 0'+str(num)+'    •    '+cred,'n',11.5,sub)
ln(50,620,1140,620)
for i,num in enumerate((78,79)):photo('Corroyer-'+str(num)+'.jpg',50+i*94,634,88,133,'contain')
txt(263,659,'Deux plans partiels de l’entrée de l’abbaye','s',23)
para(263,689,854,'Édouard Corroyer, 1877, figures 78 et 79. Ces plans situent les défenses autour du passage. Le rythme des merlons, les joints et le détail des solins relèvent de la restitution. Les trois clichés sont reproduits sous leur licence Wikimedia Commons, détaillée dans Droits/Tourelles.md.',14.4,21)
fin()
page(3,'Avant et après','Une terrasse commune aux deux tourelles','La même caméra et la même lumière permettent de comparer les volumes. Les teintes de cette planche servent au contrôle du relief.')
paire('Sommet','Les deux anneaux se referment sur les mâts. Le bloc du logis recoupe le couronnement à l’ouest.','Les parapets suivent les arcs de façade. Le dallage se poursuit devant le toit et rejoint le retour occidental.')
note(50,630,'Les deux tambours','Le recalage du profil est commun au support et à ses assises. Il se raccorde au-dessus des piédroits. Les deux bandeaux et les jours des tourelles restent en place dans la composition.')
note(417,630,'La terrasse','Le dallage se situe vers 71,35 m IGN69. La crête des merlons se tient autour de 72,80 m. Les mâts et leurs étoffes ont été déplacés ensemble pour garder le mouvement du vent.')
note(783,630,'Le raccord ouest','Le haut du bloc du logis a été découpé sur le côté de la tourelle. Un retour de maçonnerie ferme le bord de la terrasse. Le reste du logis mérite un contrôle plus étendu.',356)
fin()
page(4,'Élévation et altimétrie','Deux coupes dans le nuage de points','Chaque trait représente le premier triangle rencontré depuis le ciel. Les points sont les premiers retours IGN à 15,5 cm ou moins du plan de coupe.')
photo('Profils.png',49,175,829,445,'contain')
rep(899,214,'COUPE A    /    OUEST–EST')
para(899,246,241,'Le plateau bas se retrouve dans les deux bandes de vol. Les parapets et les mâts expliquent les pointes du profil.',14,20)
rep(899,402,'COUPE B    /    SUD–NORD')
para(899,434,241,'La coupe traverse le toit, puis la terrasse et le bord de la tourelle est. La haute souche est distincte du faîtage.',14,20)
ln(50,636,1140,636)
txt(50,676,'Lire les profils dans Coupes.html','s',24)
para(50,708,1050,'Le curseur parcourt 800 coupes au pas de 2,5 cm. Il permet de comparer séparément les bandes 21 et 22. Une façade verticale donne plusieurs hauteurs pour une même position en plan. La distance au triangle le plus proche complète alors la mesure verticale.',15,22)
fin()
page(5,'Matériaux et détails','Le granit, les ardoises et les drapeaux','Étude de matières dans Cycles, avec les matériaux du master et une lumière de contrôle commune.')
photo('Matiere-Terrasse.jpg',50,173,741,445,'contain')
photo('Matiere-Cour.jpg',815,173,325,445,'cover',.61,.47)
txt(50,645,'Le chemin de ronde depuis le nord','b',15)
txt(815,645,'Depuis le parvis','b',15)
para(50,682,710,'La pierre des créneaux reprend le matériau des tambours avec de légères variations par face. Les rangs d’ardoises se recouvrent et dépassent de quelques millimètres pour accrocher la lumière. Les mâts sont scellés derrière le parapet.',14.5,21)
para(815,682,317,'Les ouvertures se lisent entre les fûts. Le traitement des petites baies, des fers et de la couverture est interprété.',14.5,21)
fin()
page(6,'Passage public','Les deux vides au bord du seuil','Contrôle sur une largeur de 2,24 m et une profondeur de 92 cm, avec un point par centimètre sur chaque axe.')
paire('Seuil','Des rayons passaient entre le palier et la dernière marche, de part et d’autre de l’entrée.','Un lit de pose rétablit le raccord sous les pierres. Le nez des marches et les piédroits sont conservés.')
photo('Seuil.png',42,597,321,175,'contain')
note(373,625,'20 925 positions','1 569 rayons tombaient sous 53,20 m. Il n’en reste aucun dans cette grille. La cote des autres points est inchangée, tout comme le dessus du passage jusqu’à 57,47 m.',345)
note(755,625,'2 177 points dans la cour','Les sept tracés de la V43 conservent le même sol et la même hauteur libre. La valeur minimale sous l’avant-porte est de 2,93 m. Ce contrôle ne constitue pas un relevé d’accessibilité.',377)
fin()
page(7,'La cour du Châtelet','Deux surfaces à identifier','Les bandes 21 et 22 détectent deux groupes à environ 2,60 m au-dessus du sol. Leur fonction et leur permanence restent à établir.')
photo('Cour.png',50,170,712,492,'contain')
note(785,201,'Deux empreintes','Les points occupent environ 2,12 × 1,76 m à l’ouest et 2,08 × 1,90 m à l’est. L’intervalle est-ouest entre les deux groupes mesure 1,22 m. La largeur de passage réelle est inconnue.',348)
note(785,385,'Des pentes opposées','Les plans ajustés à 73 et 83 retours sont proches de 54,38 et 54,39 m IGN69. Ils s’inclinent de quelques centimètres par mètre dans des sens opposés.',348)
note(785,566,'Une hypothèse à vérifier','Deux auvents pourraient produire une telle signature. Les matériaux et les appuis ne sont pas identifiables sur ces seuls points. Le modèle garde la cour ouverte.',348)
para(50,690,707,'Les groupes sont définis par une fenêtre de hauteur autour de 54,37 m, toutes classes confondues. Le gris indique les retours hors de cette tranche. Les traits verts montrent les plans ajustés.',13.8,20)
fin()
page(8,'Mesures et limites','Ce que vérifie le recalage','Écarts absolus en centimètres. Les médianes et les 90es centiles sont calculés après réouverture du fichier Blender.')
xs=[64,477,643,789,961,1119]
for idx,l in enumerate(['Zone et type de mesure','Points','V43 méd.','V44 méd.','V43 p90','V44 p90']):
    txt(xs[idx],192,l,'b',13,red,'right' if idx else 'left')
for ii,(zone,label,mode) in enumerate([('L21-stable','L21 stable   /   verticale','V'),('L21','L21 complet   /   verticale','V'),('ouest','Tourelle ouest   /   distance 3D','surface'),('est','Tourelle est   /   distance 3D','surface'),('toit','Couverture   /   distance 3D','surface'),('couronne','Couronnement   /   distance 3D','surface'),('cadre','Cadre de 11 × 10 m   /   distance 3D','surface')]):
    Y=228+34*ii
    if ii%2==0:rect(50,Y-23,1090,33,pale)
    t=b[zone]
    vals=[label,str(t[mode+'43']['n'])]+[('%.2f'%(100*t[mode+k][s])).replace('.',',') for s in ['abs','p90']for k in ['43','44']]
    for i,v in enumerate(vals):txt(xs[i],Y,v,'b' if i==3 else 'n',14,ink,'right'if i else 'left')
ln(50,466,1140,466)
note(50,507,'Les deux bandes','La médiane verticale de L21 stable atteint 3,71 cm sur la bande 21 et 2,44 cm sur la bande 22. Le filtrage initial est reconstitué sur la grille de la V43. Il reste fixe pour les deux versions.')
note(417,507,'Un cas extrême','Sur 133 points, 124 ont un écart inférieur à 20 cm. Un rayon touche le pavoisement à 3,90 m au-dessus du retour. Le dallage se trouve à 4 mm de ce point dans le modèle.')
note(783,507,'Portée des résultats','Les groupes se recoupent. Les mêmes données ont servi au calage et au contrôle. Les écarts indiquent la concordance locale avec le nuage, sans garantir la précision de l’ensemble du Mont.',355)
ln(50,670,1140,670)
para(51,704,1090,'Le master contient 6 682 objets, dont 12 ajouts. Les 2 304 positions de la caméra active ont été vérifiées. Aucun triangle identique n’a été trouvé parmi les ajouts à la précision de contrôle de 0,1 mm.',14,20)
txt(51,758,'Lambert-93    /    E = 367 760 + X    •    N = 6 846 810 + Y    /    IGN69    •    Données détaillées, droits et recettes de calcul dans l’atelier V44.','i',13.8,sub)
fin()
c.save()

