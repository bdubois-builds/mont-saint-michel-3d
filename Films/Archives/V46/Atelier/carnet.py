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
W,H=landscape(A3)
c=canvas.Canvas(str(D/'Mont-V46.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Le jardin haut et la cour du degré · Mesures et restitution')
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
    txt(W-50,40,'V46     /     '+theme.upper(),'b',12,red,'right')
    ln(50,55,W-50,55)
    txt(50,110,title,'s',43)
    txt(51,140,legend,'n',16,sub)
    ln(50,781,W-50,781)
    txt(50,809,'Le Châtelet     /     La Merveille      •      © IGN, LiDAR HD 0367-6847, 4 mars 2026, édition du 20 novembre 2026','n',11.5,sub)
    txt(W-50,809,'V46      /      0'+str(i)+'    —    08','b',12,ink,'right')
def fmt(t,k=1):return ('%.*f'%(k,t)).replace('.',',')
def nombre(t):return f'{t:,}'.replace(',',' ')
def mesure(n,phase='46',v='abs'):return fmt(100*b[n]['surface'+phase][v])
def vues(n):return 'Matiere-'+n+'.jpg'
def fin():c.showPage()
q=json.loads((D/'Mesures/controle.json').read_text())
r=json.loads((D/'Mesures/cadrages.json').read_text())
m=json.loads((D/'Mesures/construction.json').read_text())
v=q['virage']
def note(x,y,t,p,w=318):
    txt(x,y,t,'b',15,red)
    return para(x,y+26,w,p,14.5,21)
def chiffre(x,y,t,lib):
    txt(x,y,t,'s',38);txt(x,y+23,lib,'b',12,sub)
page(1,'Restitution','Le jardin haut et la cour du degré','Mont-Saint-Michel   /   Derrière le Châtelet, entre la tour de la Merveille et le logis.')
photo(vues('Liaison'),50,168,1090,467,dy=.1)
chiffre(51,700,'22','OBJETS 3D TEXTURÉS')
chiffre(374,700,nombre(b['ensemble']['V46']['n']),'PREMIERS RETOURS LiDAR')
chiffre(740,700,mesure('ensemble','45')+' → '+mesure('ensemble')+' cm','DISTANCE 3D MÉDIANE AUX POINTS')
fin()
page(2,'Comparaison   /   01','Le mur vu depuis les créneaux','Les deux vues ont le même cadrage. La lumière et l’exposition restent identiques.')
pageW=535
for i,src in enumerate(['V45-Liaison.jpg',vues('Liaison')]):
    x=50+555*i
    photo(src,x,173,pageW,321)
    txt(x,527,['V45    /    Relevé visible','V46    /    Soutènement reconstruit'][i],'b',15,red)
    c.saveState()
    clip=c.beginPath();clip.rect(x,H-712,pageW,164);c.clipPath(clip,stroke=0)
    c.drawImage(str(I/src),x-247,H-544-610,1016.667,610)
    c.restoreState()
para(50,744,1090,'Le détail montre le jardin, le couronnement et les trois contreforts. Les couvertines sont posées une à une sur le mur incliné.',14.5)
fin()
page(3,'Le puits','Depuis l’allée du jardin','La photographie transmise en cours de travail guide le dessin du portique et des massifs.')
photo(vues('Margelle'),50,164,480,598,'contain')
x=585
txt(x,214,'La margelle et ses ferrures','s',32)
para(x,248,505,'La pierre est moulurée au bord de l’ouverture. Quatre montants, les traverses, les écharpes et les volutes entourent la poulie. Le cuvelage se prolonge sous le sol du jardin.',16,25)
ln(x,354,1138,354)
txt(x,407,'Le dessin des carrés','s',32)
para(x,441,507,'Les huit massifs se resserrent au contact du logis. Les allées en grave passent entre les haies basses. Une palissade de châtaignier accompagne le mur à droite.',16,25)
ln(x,544,1138,544)
txt(x,597,'Ce que la photo laisse ouvert','s',32)
para(x,631,514,'Le diamètre du fût, la profondeur du puits, le détail des ferrures et les espèces végétales restent estimés. La photo sert de référence de forme. Elle ne figure dans aucune texture.',16,25)
fin()
page(4,'Le jardin','Une terrasse au-dessus de la cour','La margelle culmine à 74,02 m et le sol de l’allée est à 73,17 m dans le modèle, en altitude IGN69.')
photo(vues('Jardin'),50,168,801,566)
note(881,202,'Calage', 'Le dessin des parterres suit le relevé vu de dessus. Les retours IGN sur le houppier guident les bouquets de feuilles.',248)
note(881,396,'Matières','Les blocs de granit et les moellons reprennent les matériaux du Mont. Le feuillage mêle plusieurs teintes et laisse traverser la lumière.',248)
note(881,612,'Lecture','Les pièces végétales peuvent être masquées pour examiner la pierre, le sol et les raccords.',248)
fin()
page(5,'Comparaison   /   02','Le retour de l’escalier','La volée de la V45 est conservée. Le muret est ouvert à son extrémité pour dégager le virage.')
for i,src in enumerate(['V45-Degre.jpg',vues('Degre')]):
    x=50+555*i
    photo(src,x,170,535,321)
    txt(x,525,['V45    /    Rive et fond de cour','V46    /    Palier, jardinière et appentis'][i],'b',15,red)
note(50,594,'À gauche', 'Les ruptures du maillage laissaient voir le socle. La paroi du jardin rejoint à présent le degré. La haie borde le palier.',316)
note(426,594,'Au-dessus de la cour','Le versant rejoint le pied de la tour. Chaque ardoise suit la pente mesurée et recouvre la rangée voisine.',312)
note(801,594,'À droite','Le revers du logis, ses dalles, le caniveau et la base de la tour sont conservés. Le contrôle porte aussi sur les accès en contrebas.',329)
fin()
page(6,'Contrôle des raccords','Le palier tournant','La pente suit les points LiDAR. Les quatre marches sont restituées. Le joint supérieur est vérifié sur 9 595 positions.')
photo(vues('Palier'),50,166,753,451.8)
note(839,205,'Continuité',nombre(v['positions'])+' positions sur neuf lignes de contrôle, du haut du degré à la porte. La hauteur libre est testée jusqu’à '+fmt(v['hauteur_testee'],3)+' m.',291)
note(839,421,'Passage public','Le sol et la hauteur sous la porte sont inchangés aux '+nombre(q['seuil']['positions'])+' sondes. Les '+nombre(b['passage']['positions'])+' positions du chemin bas restent dégagées.',291)
chiffre(50,695,fmt(v['ressaut']*100,1)+' cm','RESSAUT MAXIMAL MESURÉ')
chiffre(422,695,nombre(sum(s['points']for s in q['raccords'].values() if isinstance(s,dict))),'SONDES SUR LES TROIS PARCOURS V45')
chiffre(837,695,nombre(q['camera']['images']),'POSITIONS CAMÉRA CONSERVÉES')
fin()
page(7,'Contrôle LiDAR','Distance au maillage en trois dimensions','Même sélection de premiers retours IGN dans les deux versions. Distances en centimètres, après réouverture du fichier.')
X=[67,438,594,768,937,1112]
for x,label in zip(X,['SECTEUR','ÉCHOS','V45  MÉD.','V46  MÉD.','V45  P90','V46  P90']):
    txt(x,198,label,'b',13,sub,'left'if x==67 else 'right')
for j,(k,nom) in enumerate([('ensemble','Deux zones réunies'),('jardin','Jardin haut'),('margelle','Emprise du puits'),('front','Front du soutènement'),('nord','Courette nord'),('couverture','Appentis'),('degre','Volée existante')]):
    y=235+j*45
    if j%2==0:rect(50,y-26,1090,43,pale)
    for x,texte in zip(X,[nom,nombre(b[k]['V46']['n']),mesure(k,'45'),mesure(k),mesure(k,'45','p90'),mesure(k,'46','p90')]):
        txt(x,y,texte,'b' if j==0 or x==768 else 'n',15,ink,'left'if x==67 else 'right')
para(53,584,1080,'Le 90e percentile (P90) est la distance sous laquelle se situent 90 % des retours. Les lignes détaillées se recoupent. Les points de calage servent aussi au contrôle et ne constituent donc pas une validation indépendante.',15,23)
para(53,666,1080,'La hauteur seule reste sensible aux feuillages et aux parois. Sur l’ensemble des deux zones, l’écart vertical absolu médian passe de '+fmt(b['ensemble']['V45']['abs']*100)+' à '+fmt(b['ensemble']['V46']['abs']*100)+' cm. Les retours sous les toits et sous les branches expliquent une partie des écarts les plus grands. Voir les coupes et le détail des résidus.',15,23)
fin()
page(8,'Relecture','Combien de relevé brut reste-t-il visible ?','Pour chacun des cadrages transmis, un rayon est lancé au centre de chaque case d’une grille de 600 × 360.')
for j,(k,nom) in enumerate([('Liaison','Vue derrière le Châtelet'),('Degre','Vue au-dessus du degré')]):
    x=50+j*555;d=r['avant'][k];e=r['apres'][k];assert set(e)=={'V46','Autres constructions'}
    photo(vues(k),x,169,535,243,dy=.12)
    txt(x,451,nom,'s',26)
    txt(x,484,nombre(e['V46'])+' rayons sur les pièces V46  /  216 000','b',15,red)
    para(x,515,525,'Avant les travaux, '+nombre(sum(d.values())-d['Autres constructions'])+' rayons rencontrent le relevé, le socle, le terrain ou un vide. Après reprise, tous les rayons testés aboutissent sur le bâti ou le jardin.',14.5,21)
ln(50,601,1140,601)
note(50,637,'Limites du contrôle','Le test porte sur les deux cadrages et la zone extraite. Les espaces derrière les murs, les intérieurs et le reste du Mont ne sont pas certifiés par ce résultat.',517)
note(605,637,'Fichiers de contrôle','Comparer.html superpose les rendus. Coupes.html affiche les profils et les retours des bandes 21 et 22. Le fichier Jardin-et-degre.blend isole les travaux et leur support.',518)
fin()
c.save()

