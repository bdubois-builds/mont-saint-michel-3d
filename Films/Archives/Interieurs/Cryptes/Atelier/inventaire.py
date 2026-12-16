"""Complète le registre sans modifier les fichiers d’archive du projet."""
from pathlib import Path
import openpyxl as xl, copy, hashlib, json, csv
p=Path(__file__).resolve().parents[1]
orig=p.parent/'Merveille'
master=p/'Mont-Saint-Michel-Cryptes.blend'
def empreinte(f):
    with f.open('rb') as src:return hashlib.file_digest(src,'sha256').hexdigest()
assert 'Validité des deux parcours True True' in (p/'Controle-master.txt').read_text()
assert 'Visite autonome validée' in (p/'Controle-visite.txt').read_text()
infos=json.loads((orig/'Passages.json').read_text())
liste=infos['passages']
a={q['id']:q for q in liste}
def etape(l):
    return dict(scene=24,repere='CR • Repère de Saint-Martin',altitude_origine=71.05,seuils=l)
a['GP-SM'].update(etat='Ouvert en 3D',description='Scène 24. Sortie du déambulatoire, double coude, cinq marches existantes. Différence de niveau de 0,76 m dans la maquette.',
    suite='Vérifier la position de la porte et la largeur des deux retours. Le détail des maçonneries est restitué.',
    source='Gout G392 et G244, Corroyer C16.',controle=etape([[10.289,5.343,.76],[5.615,5.343,.758],[5.615,3.065,.756],[3.86,3.065,.76],[2.525,3.065,0.0]]))
a['SM-RO'].update(etat='Ouvert en 3D',description='Scène 24. Neuf hauteurs préexistantes à la sortie ouest. Palier décalé au nord et descente de quinze hauteurs restituées vers la Roue.',
    suite='Confirmer le dénivelé, la position de la chambre et les girons. Le platelage, le recul du portillon et la grille coulissante sont des aménagements de visite.',
    source='Gout G392 et G54, Corroyer C16. Seuils des modèles 10 et 11.',
    controle=etape([[-3.93,-2.233,0.0],[-5.84,-2.233,.417],[-6.337,-2.233,.562],[-8.07,-2.233,1.225],[-10.91,-2.233,1.225],[-10.91,1.467,1.225],[-11.976,1.467,1.225],[-16.49,1.467,-1.14],[-18.27,1.467,-1.14],[-18.43,.667,-1.14],[-19.08,-2.032,-1.14]]))
vis=infos['visite']
vis.update(scene=24,nom='Des Gros Piliers à l’Aumônerie',images=6912,duree_s=288,
    ordre=[{'id':q,'sens':'direct'} for q in ('GP-SM','SM-RO')]+vis['ordre'],
    reprise=dict(scene=23,depuis_image=1825,nombre=5088))
(p/'Passages.json').write_text(json.dumps(infos,ensure_ascii=False,indent=2)+'\n')
wb=xl.load_workbook(orig/'Inventaire-3D.xlsx')
w=wb['Abbaye']
w['A2']='La scène 24 relie les Gros Piliers à l’Aumônerie par Saint-Martin et la Roue. La scène 22 rejoint l’Aquilon au départ de la Roue.'
for i,v in enumerate([
    'Sous le chœur, piles et déambulatoire. La scène 24 quitte les Gros Piliers par le passage sud.',
    'Saint-Martin relie les deux parcours. Cinq marches du côté du chevet, sortie ouest à neuf hauteurs.',
    'Entrée par la porte basse nord, platelage et barreaudage adaptés à la visite 24. L’état de la scène 23 est conservé.',
    'La chapelle communique avec le degré nord-sud dans les scènes 22 à 24.',
    'Sous la terrasse ouest vers le promenoir. Scènes 22 à 24.',
    'La scène 22 descend à l’Aquilon. Les scènes 23 et 24 gagnent la salle des Chevaliers.',
    'Galerie sud, porte occidentale et départ de la vis dans les scènes 23 et 24.',
    'Fin des visites 23 et 24 après le seuil du Cellier.',
    'Accès par la vis et cinq marches à l’ouest depuis les Chevaliers dans les scènes 23 et 24.'],12):
    w['F'+str(i)]=v;w.row_dimensions[i].height=81
w=wb['Passages']
for i,x in enumerate(liste,5):
    for j,k in enumerate(['depart','arrivee','etat','description','suite','source'],1):w.cell(i,j).value=x[k]
    w.row_dimensions[i].height=115
w=wb['Méthode']
w['A2']='Les deux raccords des cryptes sont franchissables dans la maquette. Leur tracé reste à confronter à un relevé sur place.'
w['B5']='Mont-Saint-Michel-Merveille.blend, 27 scènes, cinq bibliothèques relatives.'
w['B6']=empreinte(orig/'Mont-Saint-Michel-Merveille.blend')
w['B8']='Gout, plan après restauration et figures 54 et 244. Corroyer, figure 16. Seuils des scènes des deux cryptes et de la Roue.'
w['B9']='La scène 24 propose 288 secondes de visite et 6 912 positions. Les positions 1 825 à 6 912 reprennent celles de la scène 23.'
w['B14']='Mont-Saint-Michel-Cryptes.blend. 28 scènes, six bibliothèques relatives. Visite-des-cryptes.blend est autonome.'
w['B15']=empreinte(master)
for i in (5,8,9,14):w.row_dimensions[i].height=78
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
feuille('12','Sources Cryptes','5 références de travail. Cliquer sur un repère pour ouvrir sa notice. Chemins et empreintes dans References.csv.',
    ['Fonds','Repère','Titre','Auteur','Droits','Usage'],[21,22,50,33,44,49],
    [tuple(r[k] for k in ('Fonds','Repère','Titre','Auteur','Droits','Usage','Notice')) for r in sources])
f=wb['Sources Cryptes']
for i in range(5,f.max_row+1):f.row_dimensions[i].height=105
f.print_area='A1:F'+str(f.max_row)
wb.active=wb['Passages']
wb.save(p/'Inventaire-3D.xlsx')
