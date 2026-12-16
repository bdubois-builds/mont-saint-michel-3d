"""Report des passages dans une copie du registre d’origine. Les seuils sont les sols théoriques."""
from pathlib import Path
import openpyxl as xl,copy,hashlib,json,csv
from niveaux import *
p=Path(__file__).resolve().parents[1]
orig=p.parent/'Aquilon'
master=p/'Mont-Saint-Michel-Galerie.blend'
def empreinte(f):
    with f.open('rb') as src:return hashlib.file_digest(src,'sha256').hexdigest()
assert 'Validité des deux parcours True True' in (p/'Controle-master.txt').read_text()
infos=json.loads((orig/'Passages.json').read_text())
liste=infos['passages']
par_id={q['id']:q for q in liste}
seuils=[[4.355,-26.052,SE],[4.355,-25.38,SEUIL],[4.355,J,SEUIL],[X1,J,SEUIL],[X0,J,BAS],[C,J,BAS]]
h=BAS
for u,v,n in GROUPES:
    seuils.append([C,u,round(h,6)])
    h+=n*(-BAS/24)
    seuils.append([C,v,round(h,6)])
seuils.extend([[C,-2.265,0],[-1.17,-2.265,0],[0,-2.265,0]])
rep='Promenoir • repère de la Merveille'
par_id['SE-PM'].update(etat='Ouvert en 3D',description='Scène 22. Deux marches du seuil, douze en descente puis vingt-quatre en montée. Répartition restituée.',
    suite='Vérifier les hauteurs et les deux retours latéraux sur un relevé.',source='Gout fig. 60 et 284, plan après restauration, POP AP56P00514 et P035.',
    controle=dict(scene=22,repere=rep,seuils=seuils,altitude_origine=70.35))
for ident,num in [('PM-CH',1),('CH-CL',2)]:
    obj=par_id[ident];obj['description']='Priorité '+str(num)+'. '+obj['description'].split('. ',1)[-1]
liste.append(dict(id='G7P-ND',depart='Galerie haute 7′',arrivee='Notre-Dame-sous-Terre',etat='Fermé',description='Seuil en retrait au repos. Aucun passage praticable dans cette restitution.',
    suite='Recaler les deux sols et identifier l’état de la porte. Le jour w est à un autre étage.',source='Gout XVI et plan après restauration G392.',controle=None))
infos['visite']=dict(scene=22,repere=rep,nom='De la Roue à l’Aquilon',images=2688,ips=24,duree_s=112,trajectoire='Trajectoire.csv',
    ordre=[dict(id=i,sens=s) for i,s in [('SE-RO','inverse'),('SE-PM','direct'),('PM-AQ','direct'),('AQ-G7','direct')]])
(p/'Passages.json').write_text(json.dumps(infos,ensure_ascii=False,indent=2)+'\n')
wb=xl.load_workbook(orig/'Inventaire-3D.xlsx')
w=wb['Abbaye']
w['F15']='La Roue et la galerie nord-sud communiquent par la chapelle dans la scène 22. La scène 20 conserve le premier passage seul.'
w['D16']='Module 3D'
w['F16']='Galerie sous la terrasse ouest. Scène 21 pour les vues fixes, scène 22 pour les deux volées et le raccord au promenoir. Cotes interprétées.'
w['F17']='Désormais traversable depuis la Roue jusqu’à l’Aquilon dans la scène 22. Reste à raccorder les Chevaliers.'
for i in (15,16,17):w.row_dimensions[i].height=83
w=wb['Passages']
for i,a in enumerate(liste,5):
    for j,k in enumerate(['depart','arrivee','etat','description','suite','source'],1):
        c=w.cell(i,j)
        if i==4+len(liste):c._style=copy.copy(w.cell(i-2,j)._style)
        c.value=a[k]
    w.row_dimensions[i].height=91
w.auto_filter.ref=f'A4:F{4+len(liste)}';w.print_area=f'A1:F{4+len(liste)}'
w=wb['Méthode']
w['A2']='La scène 22 relie la Roue, Saint-Étienne, la galerie, le promenoir et l’Aquilon. Les liaisons à confirmer restent dans Passages.'
w['B5']='Mont-Saint-Michel-Aquilon.blend, 24 scènes et deux bibliothèques liées.'
w['B6']=empreinte(orig/'Mont-Saint-Michel-Aquilon.blend')
w['B8']='Gout XV, XVI, XVIII et plan après restauration. Corroyer, POP et photographies récentes. Voir Sources Galerie et Sources Aquilon.'
w['B9']='Scène 21 autonome, dix vues fixes. Scène 22 dans le master, 112 secondes et 2 688 poses de caméra. Les visites 18 à 20 restent séparées.'
w['A14']='Master lié'
w['B14']='Mont-Saint-Michel-Galerie.blend. 26 scènes, quatre bibliothèques relatives. Arborescence dans LIRE-MOI.md.'
w['A15']='SHA-256 du master lié';w['B15']=empreinte(master)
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
feuille('10','Sources Galerie','30 fichiers de travail. Cliquer sur un repère pour ouvrir sa notice. Chemins et empreintes dans References.csv.',
    ['Fonds','Repère','Titre','Auteur','Droits','Usage'],[21,22,50,33,44,49],
    [tuple(r[k] for k in ('Fonds','Repère','Titre','Auteur','Droits','Usage','Notice')) for r in sources])
f=wb['Sources Galerie']
for i in range(5,f.max_row+1):f.row_dimensions[i].height=105
f.print_area='A1:F'+str(f.max_row)
wb.active=wb['Passages']
wb.save(p/'Inventaire-3D.xlsx')
wb2=xl.load_workbook(p/'Inventaire-3D.xlsx')
assert wb2['Méthode']['B15'].value==empreinte(master) and wb2['Passages']['C11'].value=='Ouvert en 3D'
assert wb2['Sources Galerie'].max_row==34 and wb2['Abbaye']['D16'].value=='Module 3D'
