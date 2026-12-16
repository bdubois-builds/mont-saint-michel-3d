"""Conserver l’inventaire antérieur et ajouter la restitution hors circuit."""
from pathlib import Path
import openpyxl,sys,hashlib,copy
from collections import Counter
p=Path(__file__).resolve().parents[1]
master=Path(sys.argv[2]) if len(sys.argv)>2 else p.parent/'Mont-Saint-Michel-Notre-Dame.blend'
with master.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
wb=openpyxl.load_workbook(Path(sys.argv[1]) if len(sys.argv)>1 else p.parent/'Cellier/Inventaire-3D.xlsx')
w=wb['Hors circuit']
assert w['A8'].value=='Notre-Dame-sous-Terre'
w['D8']='Module 3D'
w['D8']._style=copy.copy(wb['Abbaye']['D20']._style)
w['E8']='Scènes 17. Deux nefs et deux sanctuaires. Sol et hauteurs estimés. Pas de liaison praticable avec la visite.'
w.row_dimensions[8].height=68
w=wb['Méthode']
w['A2']='La visite et huit modules se partagent un master. Notre-Dame-sous-Terre reste hors des 16 étapes de la visite. Les cotes sont indicatives.'
w['A5']='Master de départ'
w['B5']='Mont-Saint-Michel-Cellier.blend. Les 18 scènes précédentes sont conservées. La salle du Cellier et l’Aumônerie continuent de partager des maillages.'
w['A6']='SHA-256 du master de départ'
w['B6']=w['B15'].value
w['B8']='Édouard Corroyer (1877), fig. 16. Paul Gout (1910), fig. 269 et 270. Plan CEM (2025). Les références du Cellier figurent au cinquième onglet.'
w['A9']='Scènes de salles'
w['B9']='Saint-Martin, Roue, Saint-Étienne, Promenoir, Chevaliers, Aumônerie, Cellier et Notre-Dame-sous-Terre. Les 34 lumières des scènes 17 sont isolées de la visite.'
w['B14']='Mont-Saint-Michel-Notre-Dame.blend. Vingt scènes et 339 images intégrées. Aucun lien Blender externe. Le module est placé sous la partie ouest.'
w['B15']=sha
w.row_dimensions[14].height=68
wb['Sources du Cellier']['A2']='21 documents de travail du Cellier. Les références ouvrent les notices. Les licences du Cellier figurent dans le dossier de cette salle.'
wb['Pistes POP']['A2']='Sélection initiale de 89 notices. La série AP59P02286 à AP59P02296 est traitée dans les sources de Notre-Dame-sous-Terre.'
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
feuille('07','Sources de Notre-Dame','38 références. Cliquer sur les repères pour consulter les notices. Les crédits, licences et empreintes figurent dans References.csv.',
        ['Fonds','Repère','Titre','Auteur ou fonds','Date','Usage'],[23,23,52,39,21,54],
        [('POP Mémoire' if r['Repère'].startswith('AP') else ('Document' if r['Repère'].startswith('D') else 'Commons'),r['Repère'],r['Titre'],r['Auteur'],r['Date'][:10],r['Usage'],r['Notice']) for r in lignes('References.csv')])
wb.save(p/'Inventaire-3D.xlsx')
w=openpyxl.load_workbook(p/'Inventaire-3D.xlsx')['Abbaye']
compte=Counter(w.cell(i,4).value for i in range(5,21) if w.cell(i,5).value=='Salle')
assert compte=={'Parcourable':5,'Module 3D':7}
print(sha,compte)
