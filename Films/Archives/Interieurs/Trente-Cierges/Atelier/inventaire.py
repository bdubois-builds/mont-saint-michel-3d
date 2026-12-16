"""Prolonger l'inventaire du projet tout en préservant ses seize étapes de référence."""
from pathlib import Path
import copy,csv,sys,hashlib,json
import openpyxl as xl
p=Path(__file__).resolve().parents[1]
wb=xl.load_workbook(Path(sys.argv[1])/'Inventaire-3D.xlsx')
def ajout(tab,contenu,h):
    w=wb[tab];i=w.max_row+1
    for j,v in enumerate(contenu,1):
        c=w.cell(i,j,v);c._style=copy.copy(w.cell(i-1,j)._style)
        c.alignment=xl.styles.Alignment(wrap_text=True,vertical='center',indent=1)
    w.row_dimensions[i].height=h
    w.auto_filter.ref='A4:'+w.cell(i,len(contenu)).coordinate
    w.print_area='A1:'+w.cell(i,len(contenu)).coordinate
ajout('Hors circuit',['Avant-salle des Trente-Cierges','Bas','Salle','Module 3D','Scène 28. Quatre voûtes. Colonne et couloir à recaler par relevé.'],82)
ajout('Hors circuit',['Notre-Dame des Trente-Cierges','Bas','Chapelle','Module 3D','Scène 28. Deux travées et abside. Retour sud fermé, éclairage indirect simulé.'],82)
q=json.loads((p/'Passages.json').read_text())['passages'][-1]
assert q['id']=='PM-TC'
ajout('Passages',[q[x] for x in ('depart','arrivee','etat','description','suite','source')],137)
w=wb['Méthode'];w['A2']='L’itinéraire de la scène 27 est conservé. Le départ vers la chapelle est une branche distincte en scène 28.'
w['B14']='Mont-Saint-Michel-Trente-Cierges.blend. 32 scènes et neuf bibliothèques. Visite autonome de 32 s.'
w['B15']=hashlib.sha256((p/'Mont-Saint-Michel-Trente-Cierges.blend').read_bytes()).hexdigest()
w['B8']='Portail du cloître et du réfectoire, puis modèles de la chapelle et de la petite salle. Plans et coupes extraits de chaque visite.'
w.row_dimensions[8].height=107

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
feuille('16','Sources Trente-Cierges','Notices des plans et des photos consultées. Le registre References.csv porte les empreintes et les licences.',
    ['Fonds','Repère','Titre','Auteur','Droits','Usage'],[20,21,50,33,47,52],
    [('Commons' if 'commons.wikimedia' in r['Notice'] else 'Imprimés et plans',)+tuple(r[k] for k in ('Repère','Titre','Auteur','Droits déclarés','Usage','Notice')) for r in sources])
s=wb['Sources Trente-Cierges']
for i in range(5,s.max_row+1):s.row_dimensions[i].height=132
s.print_area='A1:F'+str(s.max_row)
wb.active=wb['Passages'];wb.save(p/'Inventaire-3D.xlsx')
test=xl.load_workbook(p/'Inventaire-3D.xlsx')
assert len(test.sheetnames)==16 and test['Passages']['B25'].value==q['arrivee'] and test['Sources Trente-Cierges'].max_row==len(sources)+4
