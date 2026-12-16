"""Complète le registre sans modifier les fichiers d’archive du projet."""
from pathlib import Path
import openpyxl as xl, copy, hashlib, json, csv
p=Path(__file__).resolve().parents[1]
orig=p.parent/'Refectoire'
master=p/'Mont-Saint-Michel-Cloitre.blend'
def empreinte(f):
    with f.open('rb') as src:return hashlib.file_digest(src,'sha256').hexdigest()
assert 'Validité des deux parcours True True' in (p/'Controle-master.txt').read_text()
assert 'Visite autonome validée' in (p/'Controle-visite.txt').read_text()
infos=json.loads((orig/'Passages.json').read_text())
liste=infos['passages']
a={q['id']:q for q in liste}
a['V05-06'].update(etat='Ouvert en 3D',description='Scène 27. Galerie orientale du cloître, passage de plain-pied dans le pignon ouest, allée du réfectoire et reprise du parcours 26.',
    suite='Recaler les axes, l’épaisseur et le niveau des deux sols sur des coupes historiques datées. Tester ensuite le passage V04–05.',
    source='Maquette de la scène 26. C029, C040, C043, C059, R024, R028 et R029. Sections AA et BB du modèle 27.',
    controle=dict(scene=27,repere='HT • Repère des Hôtes',altitude_origine=69.36,hauteurs=[],
        seuils=[[12.75,3.49,9],[14.29,3.49,9],[15.45,3.49,9.005],[16.69,3.49,9],[18.52,3.48,9]],
        largeur_brute_m=1.56,largeur_a_1_20_m=1.538,coupe='X = 15,45 m'))
vis=infos['visite']
vis.update(scene=27,nom='Du cloître à l’Aumônerie',images=12000,duree_s=500,
    ordre=[{'id':'V05-06','sens':'direct'}]+vis['ordre'],
    reprise=dict(scene=26,depuis_image=1297,nombre=10704))
(p/'Passages.json').write_text(json.dumps(infos,ensure_ascii=False,indent=2)+'\n')
wb=xl.load_workbook(orig/'Inventaire-3D.xlsx')
w=wb['Abbaye']
w['A2']='La visite 27 relie les étapes 05 à 16. La scène 22 conserve le détour par l’Aquilon.'
w['F9']='La caméra longe les colonnettes en quinconce et traverse le portail oriental du cloître de plain-pied. Vérifier V04–05 côté abbatiale.'
w['F10']='Entrée par le pignon ouest. Le parcours se retourne avant la table centrale, puis ressort au sud vers les Hôtes.'
w.row_dimensions[9].height=106
w.row_dimensions[10].height=105
w=wb['Passages']
for i,x in enumerate(liste,5):
    for j,k in enumerate(['depart','arrivee','etat','description','suite','source'],1):w.cell(i,j).value=x[k]
    w.row_dimensions[i].height=115
w=wb['Méthode']
w['A2']='Les cotes du portail sont tirées du modèle. La précision historique reste à examiner sur les relevés datés.'
w['B5']='Mont-Saint-Michel-Refectoire.blend. Scène 26 et huit bibliothèques relatives.'
w['B6']=empreinte(orig/'Mont-Saint-Michel-Refectoire.blend')
w['B8']='Photographies des deux salles, coupe longitudinale AA et section BB à travers le portail dans le modèle.'
w['B9']='La scène 27 dure 500 secondes à 24 i/s. Les 10 704 dernières poses et les courbes d’exposition et de ciel reprennent la scène 26.'
w['B14']='Mont-Saint-Michel-Cloitre.blend. 31 scènes et neuf bibliothèques. La visite du cloître est autonome.'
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
feuille('15','Sources Cloître','10 références de travail. Cliquer sur un repère pour ouvrir sa notice. Chemins et empreintes dans References.csv.',
    ['Fonds','Repère','Titre','Auteur','Droits','Usage'],[21,22,50,33,44,49],
    [tuple(r[k] for k in ('Fonds','Repère','Titre','Auteur','Droits','Usage','Notice')) for r in sources])
f=wb['Sources Cloître']
for i in range(5,f.max_row+1):f.row_dimensions[i].height=105
f.print_area='A1:F'+str(f.max_row)
wb.active=wb['Passages']
wb.save(p/'Inventaire-3D.xlsx')
