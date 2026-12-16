"""Complète le registre sans modifier les fichiers d’archive du projet."""
from pathlib import Path
import openpyxl as xl, copy, hashlib, json, csv
p=Path(__file__).resolve().parents[1]
orig=p.parent/'Cryptes'
master=p/'Mont-Saint-Michel-Hotes.blend'
def empreinte(f):
    with f.open('rb') as src:return hashlib.file_digest(src,'sha256').hexdigest()
assert 'Validité des deux parcours True True' in (p/'Controle-master.txt').read_text()
assert 'Visite autonome validée' in (p/'Controle-visite.txt').read_text()
infos=json.loads((orig/'Passages.json').read_text())
liste=infos['passages']
a={q['id']:q for q in liste}
a['V07-08'].update(etat='Ouvert en 3D',description='Scène 25. Première volée côté foyers, quatorze hauteurs de 17,4 cm, palier puis passage oblique. Dernier centimètre au seuil de la crypte.',
    suite='Préciser les girons et le couvrement par relevé. La troisième porte ouvre sur un départ restitué sans prolongement vérifié.',
    source='Gout G392, Corroyer C16, photos H017 et H031. Volées et niveaux de la maquette.',
    controle=dict(scene=25,repere='HT • Repère des Hôtes',altitude_origine=69.36,
        seuils=[[20.4,.26,0],[20.4,-4.88,2.44],[20.4,-8.45,2.44],[21.361,-13.339,2.44],[21.414,-13.666,2.45]]))
vis=infos['visite']
vis.update(scene=25,nom='Des Hôtes à l’Aumônerie',images=8496,duree_s=354,
    ordre=[{'id':'V07-08','sens':'direct'}]+vis['ordre'],
    reprise=dict(scene=24,depuis_image=1585,nombre=6912))
(p/'Passages.json').write_text(json.dumps(infos,ensure_ascii=False,indent=2)+'\n')
wb=xl.load_workbook(orig/'Inventaire-3D.xlsx')
w=wb['Abbaye']
w['A2']='La visite 25 commence dans la salle des Hôtes et dessert les étapes 07 à 16. La branche de l’Aquilon reste accessible dans la scène 22.'
w['F11']='Vers les Gros Piliers par la volée ouest. Refend, vantaux, passage oblique et verrières du midi repris dans la scène 25.'
w['F12']='Entrée nord par le passage de la Merveille. Au sud, le déambulatoire communique avec Saint-Martin.'
w.row_dimensions[11].height=88
for i in range(13,21):
    t=w['F'+str(i)].value
    if t:w['F'+str(i)]=t.replace('22 à 24','22 à 25').replace('23 et 24','23 à 25').replace('visite 24','visite 25')
w=wb['Passages']
for i,x in enumerate(liste,5):
    for j,k in enumerate(['depart','arrivee','etat','description','suite','source'],1):w.cell(i,j).value=x[k]
    w.row_dimensions[i].height=115
w=wb['Méthode']
w['A2']='La visite 25 reprend les accès modélisés. Les profils exacts des voûtes et des escaliers demandent un relevé.'
w['B5']='Mont-Saint-Michel-Cryptes.blend. Scène 24, six bibliothèques relatives.'
w['B6']=empreinte(orig/'Mont-Saint-Michel-Cryptes.blend')
w['B8']='Gout, plan après restauration. Corroyer, figure 16. Photographies de la salle des Hôtes et élévations du modèle.'
w['B9']='La scène 25 propose 354 secondes de visite et 8 496 positions. Les 6 912 dernières reprennent celles de la scène 24.'
w['B14']='Mont-Saint-Michel-Hotes.blend. 29 scènes, sept bibliothèques relatives. Visite-des-Hotes.blend est autonome.'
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
feuille('13','Sources Hôtes','8 références de travail. Cliquer sur un repère pour ouvrir sa notice. Chemins et empreintes dans References.csv.',
    ['Fonds','Repère','Titre','Auteur','Droits','Usage'],[21,22,50,33,44,49],
    [tuple(r[k] for k in ('Fonds','Repère','Titre','Auteur','Droits','Usage','Notice')) for r in sources])
f=wb['Sources Hôtes']
for i in range(5,f.max_row+1):f.row_dimensions[i].height=105
f.print_area='A1:F'+str(f.max_row)
wb.active=wb['Passages']
wb.save(p/'Inventaire-3D.xlsx')
