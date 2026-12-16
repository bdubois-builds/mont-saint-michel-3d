"""État des sources et des liaisons. Met à jour une copie du classeur du master précédent."""
from pathlib import Path
import openpyxl as xl,sys,copy,hashlib,json,csv
p=Path(__file__).resolve().parents[1]
wb=xl.load_workbook(p.parent/'Notre-Dame-sous-Terre/Inventaire-3D.xlsx')
master=p/'Mont-Saint-Michel-Aquilon.blend'
w=wb['Abbaye']
for i,t in [(14,'Treuil et fosse. Les sept marches arrivent au palier de la Roue. Portillon ouvert dans les vues générales et la traversée 20.'),
(15,'Chapelle, autel, Pietà et peinture. Porte de la Roue praticable dans le master de visite. Le raccord au grand escalier nord-sud reste à lever.'),
(17,'Deux nefs et trémie. La descente jusqu’à l’Aquilon est continue dans les vues générales et la scène 18. L’ancien studio 12 reste inchangé.'),
(19,'Sept travées. Seuil ouvert côté Cellier dans la visite et les scènes 16 et 19. Le studio 15 conserve ses vantaux fermés.'),
(20,'Trois nefs et vingt et une voûtes. Passage à l’Aumônerie testé. Cinq marches de l’escalier ouest et retour vers les Chevaliers encore partiel.')]:
    w.cell(i,6).value=t
w=wb['Hors circuit']
for j,v in enumerate(['Salle de l’Aquilon','Bas','Salle','Module 3D','Scène 18. Degré du promenoir complet. Le court tronçon de galerie 7 et la hauteur des sols sont des hypothèses. Pas de porte directe vers Notre-Dame.'],1):
    o=w.cell(14,j,v);o._style=copy.copy(w.cell(8,j)._style)
w.row_dimensions[14].height=84;w.auto_filter.ref='A4:E14';w.print_area='A1:E14'
w=wb['Méthode']
w['A2']='L’Aquilon rejoint les modules hors circuit. La feuille Passages distingue les raccords de la maquette et les liaisons à lever.'
w['B5']='Mont-Saint-Michel-Notre-Dame.blend. 20 scènes de départ, dont les 16 studios historiques conservés.'
w['B6']=w['B15'].value
w['B8']='Gout, planches XV, XVI et XVIII et p. 627. Corroyer, fig. 31 et 54. Vues POP Mémoire et photographies récentes dans Sources Aquilon.'
w['B9']='Les scènes 18 à 20 montrent trois liaisons en continu. La scène 18 seule est aussi livrée en version autonome avec ses cadrages.'
w['B14']='Mont-Saint-Michel-Aquilon.blend. 24 scènes. Deux fichiers liés requis, le master précédent et Aquilon-et-Promenoir.blend.'
w['B15']=hashlib.sha256(master.read_bytes()).hexdigest()
for i in (5,8,9,14):w.row_dimensions[i].height=66

import csv
from openpyxl.styles import Font,Alignment,PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.properties import PageSetupProperties
def lignes(n):
    with (p/n).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
def feuille(n,titre,sous,colonnes,largeurs,data):
    s=wb.create_sheet(titre)
    s.freeze_panes='C5';s.sheet_view.showGridLines=False;s.sheet_view.zoomScale=85
    s.sheet_properties.pageSetUpPr=PageSetupProperties(fitToPage=True)
    s.sheet_properties.tabColor='00675F'
    s.page_setup.orientation='landscape';s.page_setup.paperSize=s.PAPERSIZE_A3
    s.page_setup.fitToWidth=1;s.page_setup.fitToHeight=0;s.print_title_rows='1:4'
    s.auto_filter.ref=f'A4:F{4+len(data)}'
    for i,v in enumerate(largeurs,1):s.column_dimensions[get_column_letter(i)].width=v
    for i,v in enumerate([n+'    /    '+titre,sous],1):
        s.merge_cells(start_row=i,start_column=1,end_row=i,end_column=6)
        s.cell(i,1)._style=copy.copy(w.cell(i,1)._style);s.cell(i,1).value=v;s.row_dimensions[i].height=36
    s.row_dimensions[3].height=8;s.row_dimensions[4].height=28
    for j,v in enumerate(colonnes,1):
        c=s.cell(4,j,v);c._style=copy.copy(w['A4']._style)
    for i,row in enumerate(data,5):
        s.row_dimensions[i].height=88 if len(row[2])>130 else 68
        for j,v in enumerate(row[:-1],1):
            c=s.cell(i,j,(v or '—').replace('\n',' '))
            c.alignment=Alignment(wrap_text=True,vertical='center',horizontal='left',indent=1)
            c.font=Font(name='Calibri',size=11,bold=j<3,color=('00675F' if j==2 else '142F38'),underline='single' if j==2 else None)
            c.fill=PatternFill('solid',fgColor='F3F7F6' if i%2 else 'FFFFFF')
            if j==2:c.hyperlink=row[-1]
sources=lignes('References.csv')
def usage(k):
    if k in ('D77','P19','P20','P21','P22'):return 'Comparaison uniquement. Aumônerie de la Merveille, autre bâtiment.'
    if k in ('P28','P29','P30','P17','P32','P31','P33'):return 'État de visite, garde-corps, grande baie, bancs et appareil des murs.'
    if k in ('AP07R06549','AP07R06567','APMH00081269'):return 'Escalier et raccords historiques. Ces clichés ne fixent pas tous les niveaux actuels.'
    if k in ('AP56P00515','AP66N00031','D75','D76','D11','G16','W63'):return 'Implantation et changements de niveau. Vérifier la date figurée avant tout report.'
    if k=='C31':return 'Ordre de grandeur des hauteurs lu sur la coupe à l’échelle.'
    if k=='D26':return 'Profil des bases et des chapiteaux, figure 54 pour l’Aquilon.'
    if k=='D25':return 'Photographie de l’escalier dans Gout, tome II, page 627.'
    return 'Comparaison des appuis, des jours et des escaliers. Cotes non déduites de la photographie.'
for r in sources:
    k=r['Repère']
    if k=='D77':r['Titre']='Gout 1910, fig. 292, plan de l’Aumônerie après restauration (fichier indexé 299)'
    if k=='C31':r['Titre']='Corroyer, 1877, fig. 31. Coupe Aquilon, promenoir et dortoir'
    if k=='G16':r['Titre']='Gout 1910, pl. XVI. Niveau du promenoir au XIᵉ siècle'
    if k=='W63':r['Titre']='Plan de situation au niveau de l’Aquilon, document de repérage'
    r['Usage']=usage(k)
with (p/'References.csv').open('w',encoding='utf-8-sig',newline='') as f:
    cw=csv.DictWriter(f,fieldnames=sources[0].keys());cw.writeheader();cw.writerows(sources)
feuille('08','Sources Aquilon','57 documents comparés. Cliquer sur un repère pour consulter la notice. Les empreintes et les chemins figurent dans References.csv.',
    ['Fonds','Repère','Titre','Auteur ou fonds','Droits','Usage'],[20,23,50,32,42,54],
    [('POP Mémoire' if r['Repère'].startswith('AP') else ('Commons' if r['Repère'].startswith('P') else 'Plan ou livre'),r['Repère'],r['Titre'],r['Auteur'],r['Droits'],r['Usage'],r['Notice']) for r in sources])
ep=wb['Sources Aquilon']
for i in range(5,ep.max_row+1):ep.row_dimensions[i].height=102
R=[]
def lien(a,b,statut,preuve,reste,source,uid,mesure=None):
    R.append(dict(id=uid,depart=a,arrivee=b,etat=statut,description=preuve,suite=reste,source=source,controle=mesure))
lien('Promenoir','Aquilon','Ouvert','Scène 18. Palier haut à 70,35 m, sol bas à 63,99 m. Volées de 14, 9 et 13 hauteurs.','Escalier attesté. Vérifier les cotes sur un relevé.','Gout p. 627, Corroyer fig. 31 et POP AP07R06521','PM-AQ',dict(scene=18,repere='AQ • Repère du dallage',seuils=[[21.82,-2.16,6.36],[17.965,-2.16,3.842],[13.848,-1.964,2.27027],[10.364,-1.7,0]]))
lien('Aquilon','Galerie 7','Restitution','Dernière partie de la scène 18. Neuf hauteurs et passage sous le plein cintre.','Tracer les deux prolongements seulement après rapprochement avec les états plus récents.','Gout pl. XV, XVIII et vue P17','AQ-G7',dict(scene=18,repere='AQ • Repère du dallage',seuils=[[2.363,-1.678,0],[0,-1.678,-1.53],[-1.95,-1.678,-1.53]]))
lien('Cellier','Aumônerie','Ouvert','Scène 19. Deux ensembles de vantaux et le fond occultant retirés sur la copie de visite.','Raccord au degré des Chevaliers à étudier séparément.','Cellier, scène 16, et contrôle des deux tableaux','CL-AU',dict(scene=19,repere='CL • Repère du Cellier',seuils=[[-3.4,-6.709526,0],[-1.424,-6.709526,.042],[2.32,-6.709526,0]]))
lien('Saint-Étienne','Roue','Ouvert','Scène 20. Sept hauteurs sur 1,167 m, portillon rabattu et couverture du passage restaurée.','Vérifier la manœuvre du battant si une animation de porte est requise.','Saint-Étienne, scènes 11 et 14','SE-RO',dict(scene=20,repere='SE • Repère de la chapelle',seuils=[[11.237,-1.685,0],[13.252,-1.685,1.167],[14.518,-1.685,1.167]]))
lien('Aquilon','Notre-Dame-sous-Terre','Lumière seule','Le petit jour w figure au sud. Le niveau et l’état des reprises sont incertains.','Ne pas percer de porte directe. Examiner le retour par la galerie ouest.','Gout pl. XV et texte des p. 425 à 428','AQ-ND')
lien('Aquilon','Annexe 13','Obturé','Anciennes arcades au nord, reprises et baie.','Dissocier une éventuelle variante XIᵉ du parcours de visite.','Gout XV, XVIII et AP07R06516','AQ-13')
lien('Saint-Étienne','Promenoir','À construire','Priorité 1. Galerie et escalier nord-sud sous la terrasse ouest.','Rapprocher les deux seuils, le passage de la galerie 7 et les plans après restauration.','Étape 12 et AP56P00515','SE-PM')
lien('Promenoir','Chevaliers','À construire','Priorité 2. Les amorces de galeries et le changement de direction restent à réunir.','Relever le palier de distribution et les murs d’appui.','Gout XVI et POP APMH00081269','PM-CH')
lien('Chevaliers','Cellier','Partiel','Priorité 3. Cinq marches de l’amorce ouest existent au Cellier.','Contrôler les niveaux et le débouché haut avant de prolonger.','Cellier et plans du niveau bas','CH-CL')
lien('Chevaliers','Aumônerie','À vérifier','Étapes 14 et 15 consécutives du circuit. Le trajet peut emprunter des espaces intermédiaires.','Comparer les dégagements et les paliers de la Merveille.','Circuit du projet','CH-AU')
lien('Gros Piliers','Saint-Martin','Partiel','Le trajet guidé s’arrête aux Gros Piliers.','Mesurer les paliers et les portes du transept sud.','Étapes 8 et 9','GP-SM')
lien('Saint-Martin','Roue','Partiel','Le modèle de Saint-Martin s’arrête aux départs de passages.','Documenter les retours intermédiaires, sans réunir les deux volumes en ligne droite.','Étapes 9 et 10','SM-RO')
for i in range(5,12):
    lien(wb['Abbaye'][f'B{i}'].value,wb['Abbaye'][f'B{i+1}'].value,'Existant à revoir','Étapes du trajet guidé initial, non modifiées ici.','Contrôler l’enveloppe piétonne avant de relier ce tronçon aux autres visites.','Trajet guidé initial','V%02d-%02d'%(i-4,i-3))
feuille('09','Passages','Un parcours contrôlé désigne une portion de la maquette. Les étapes consécutives ne sont pas nécessairement mitoyennes.',
        ['Départ','Arrivée','État','Description','Suite proposée','Référence'],[28,27,22,52,54,32],
        [(x['depart'],x['arrivee'],x['etat'],x['description'],x['suite'],x['source'],None) for x in R])
ws=wb['Passages']
for i,x in enumerate(R,5):
    ws.row_dimensions[i].height=82
    co=ws.cell(i,3);co.font=Font(name='Calibri',bold=True,color='FFFFFF',size=11)
    co.fill=PatternFill('solid',fgColor=({'Ouvert':'24645D','Restitution':'A35F34','Partiel':'836445'}.get(x['etat'],'50616A')))
    ws.cell(i,2).font=Font(name='Calibri',size=11,bold=True,color='142F38')
ws.sheet_properties.tabColor='A35F34'
wb.active=ws;wb.save(p/'Inventaire-3D.xlsx')
(p/'Passages.json').write_text(json.dumps(dict(unite='m',espace='Coordonnées locales de chaque repère Blender, seuils ordonnés dans le sens du trajet. Cubage interprété.',passages=R),ensure_ascii=False,indent=2)+'\n')
assert len(xl.load_workbook(p/'Inventaire-3D.xlsx').sheetnames)==9
print(len(R),len(sources))
