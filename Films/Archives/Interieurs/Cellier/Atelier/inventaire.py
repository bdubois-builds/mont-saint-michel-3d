"""Mettre à jour l'inventaire des intérieurs pour le Cellier."""
import copy,hashlib,openpyxl,sys
from pathlib import Path
from collections import Counter
p=Path(__file__).resolve().parents[1]
master=p/'Master-lie.blend'
with master.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
wb=openpyxl.load_workbook(Path(sys.argv[1]) if len(sys.argv)>1 else p.parent/'Aumonerie/Inventaire-3D.xlsx')
w=wb['Abbaye']
w['A2']='Les 12 salles fermées de cet inventaire sont modélisées. La visite V21 en parcourt 5. Les 7 autres sont intégrées dans le master. Les circulations restent partielles.'
assert w['B20'].value=='Cellier'
w['D20']='Module 3D'
w['D20']._style=copy.copy(w['D13']._style)
w['F19']='Deux nefs et sept travées sous la salle des Hôtes. Huit fenêtres. Porte du Cellier fermée dans les scènes 15 et ouverte dans les scènes 16.'
w['F20']='Trois nefs sous les Chevaliers. Douze piles carrées, vingt et une voûtes et cinq jours au nord. Cinq marches du degré ouest. Sans boutique.'
w.row_dimensions[20].height=74
w=wb['Méthode']
w['A2']='La maquette rassemble la visite et sept salles supplémentaires. Les cotes des restitutions sont indicatives.'
w['A5']='Master lié vérifié'
w['B5']='Master-lie.blend contient 18 scènes. La scène 16 présente le Cellier. Elle partage les maillages de l’Aumônerie. La bibliothèque externe est le master Saint-Martin.'
w['C5']='Projet de base'
w['C5'].hyperlink='https://github.com/bdubois-builds/mont-saint-michel-3d/tree/2d266081a534b35d1191f439559275062341df84'
w['A6']='SHA-256 du master lié';w['B6']=sha
w['B8']='Édouard Corroyer (1877), fig. 15 à 17, 56, 58 et 59. Paul Gout (1910), fig. 54, 244, 284, 285, 303, 304 et 449. Voir les notices POP dans References.csv pour le Cellier.'
w['A9']='Étapes 09 à 11 et 13 à 16'
w['B9']='Saint-Martin, Roue, Saint-Étienne, Promenoir, Chevaliers, Aumônerie et Cellier. Les lumières du studio 16 sont indépendantes des vues depuis la baie.'
for i in (5,6,8,9):w.row_dimensions[i].height=max(w.row_dimensions[i].height or 0,66)
import csv
from openpyxl.styles import Font,Alignment,PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.properties import PageSetupProperties
for i,label,val in [(14,'Master autonome','Mont-Saint-Michel-Cellier.blend ouvre les 18 scènes sans bibliothèque externe. Les 338 images sont intégrées.'),
    (15,'SHA-256 du master autonome','2b9266b18e3cab9536785df26bc809ba69587c4756781bd43110fa26d9f12e0d')]:
    for k in 'ABC':w[k+str(i)]._style=copy.copy(w[k+'6']._style)
    w['A'+str(i)]=label;w['B'+str(i)]=val;w.row_dimensions[i].height=49
w.print_area='A1:C15'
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
feuille('05','Sources du Cellier','21 documents de travail. Cliquer sur la référence pour ouvrir la source. Les licences figurent dans References.csv.',
        ['Fonds','Référence','Titre','Auteur ou fonds','Date catalogue','Usage'],[23,23,50,42,22,56],
        [('POP Mémoire' if r['Repère'].startswith('AP') else ('Document' if r['Repère'].startswith('D') else 'Commons'),r['Repère'],r['Titre'],r['Auteur ou fonds'],r['Date du catalogue'][:10],r['Usage'],r['Source']) for r in lignes('References.csv')])
feuille('06','Pistes POP','89 notices à étudier. Filtrer par secteur puis cliquer sur la référence. Les attributions anciennes mêlant roue, ossuaire et chapelle sont classées séparément.',
        ['Secteur','Référence','Légende de la notice','Auteur ou fonds','Date','À examiner'],[29,23,51,38,20,56],
        [(r['Secteur'],r['Numéro'],r['Légende du catalogue'],r['Auteur ou fonds'],r['Date'],r['Piste de lecture'],r['Notice']) for r in lignes('Pistes-POP.csv')])
wb.save(p/'Inventaire-3D.xlsx')
w=openpyxl.load_workbook(p/'Inventaire-3D.xlsx')['Abbaye']
compte=Counter(w.cell(i,4).value for i in range(5,21) if w.cell(i,5).value=='Salle')
assert compte=={'Parcourable':5,'Module 3D':7}
print(sha,compte)
