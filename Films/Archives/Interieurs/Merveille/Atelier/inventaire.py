"""Complète le registre sans modifier les fichiers d’archive du projet."""
from pathlib import Path
import openpyxl as xl, copy, hashlib, json, csv
from reperes import *
p=Path(__file__).resolve().parents[1]
orig=p.parent/'Degre-nord-sud'
master=p/'Mont-Saint-Michel-Merveille.blend'
def empreinte(f):
    with f.open('rb') as src:return hashlib.file_digest(src,'sha256').hexdigest()
assert 'Validité des deux parcours True True' in (p/'Controle-master.txt').read_text()
assert 'Visite autonome validée' in (p/'Controle-visite.txt').read_text()
infos=json.loads((orig/'Passages.json').read_text())
liste=infos['passages']
a={q['id']:q for q in liste}
def etape(l):
    return dict(scene=23,repere=ROLE,altitude_origine=Z,seuils=[[round(x,5) for x in pt] for pt in l])
a['PM-CH'].update(etat='Ouvert en 3D',description='Scène 23. Vestibule oriental, montée en deux volées de 4 et 6 hauteurs, retour par la galerie sud et 10 hauteurs en descente.',
    suite='Mesurer le palier et la largeur du tableau. La distribution des marches est interprétée.',source='Gout G392, Corroyer C16, POP AP56P00514 et vues CH003 à CH031.',
    controle=etape([(*pm(26.87,1.617),0),(AX,-26.4,0),(AX,-24.875,0),(AX,-23.691,.744),(AX,-23.228,.744),(AX,-21.452,SEUIL),(AX,-20.9,SEUIL),(-22.15,-18.556,SEUIL),(-19.54,-18.556,0),(-18.734,-17.144,0)]))
a['CH-CL'].update(etat='Ouvert en 3D',description='Scène 23. Passage ouest en biais, vis de 45 hauteurs restituées, puis 5 marches vers le Cellier. Dénivelé total de 8,56 m dans le modèle.',
    suite='Confirmer sens et nombre des marches, profil du noyau et position des jours. Vérifier les parements extérieurs.',source='Corroyer C155, C15 et C16. Gout G303, G388 et G392.',
    controle=etape([(-27.17,-4.01,0),(-28.51,-4.01,0),(*pol(0,.819),0)]+[(*pol(DELTA+(i-.5)*DA,.819),BAS+i*DZ) for i in range(N-1,0,-1)]+[(*pol(0,.819),BAS),(-28.49,-3.654,BAS),(-27.17,-3.654,CELL)]))
a['CL-AU'].update(description='Scènes 19 et 23. Les deux tableaux sont dégagés dans les copies de visite. Les studios d’origine sont conservés.',
    suite='Contrôler le profil du seuil et les huisseries sur place.')
a['CH-AU'].update(etat='Via le Cellier',description='La scène 23 rejoint l’Aumônerie par le Cellier. La succession des étapes de la visite ne prouve pas la présence d’une porte directe.',
    suite='Documenter séparément le tracé du circuit public actuel.',source='CH-CL et CL-AU, itinéraire de restitution.')
infos['visite']=dict(scene=23,repere=ROLE,nom='De la Roue à l’Aumônerie',images=5088,ips=24,duree_s=212,trajectoire='Trajectoire.csv',
    ordre=[dict(id=i,sens=s) for i,s in [('SE-RO','inverse'),('SE-PM','direct'),('PM-CH','direct'),('CH-CL','direct'),('CL-AU','direct')]],
    branche=dict(scene=22,ordre=['SE-RO','SE-PM','PM-AQ','AQ-G7'],bifurcation='Promenoir'))
(p/'Passages.json').write_text(json.dumps(infos,ensure_ascii=False,indent=2)+'\n')
wb=xl.load_workbook(orig/'Inventaire-3D.xlsx')
w=wb['Abbaye']
w['A2']='La scène 23 relie la Roue à l’Aumônerie, par le promenoir et le Cellier. La branche de l’Aquilon reste dans la scène 22. Les autres parcours sont partiels.'
for i,v in enumerate([
    'La scène 23 commence à la Roue et franchit les sept marches vers la chapelle.',
    'La chapelle communique avec le degré nord-sud dans les scènes 22 et 23.',
    'Deux volées sous la terrasse ouest vers le promenoir, communes aux scènes 22 et 23.',
    'Deux itinéraires depuis le promenoir. La scène 22 descend à l’Aquilon. La scène 23 continue vers les Chevaliers.',
    'Galerie sud à 1,86 m, porte occidentale et départ de la vis intégrés dans la scène 23. Cotes à confirmer.',
    'Fin de la visite 23, après le seuil du Cellier. Le studio 15 conserve les vantaux fermés.',
    'Les cinq marches existantes à l’ouest rejoignent la vis. Accès par les Chevaliers dans la scène 23.'],14):
    w['F'+str(i)]=v;w.row_dimensions[i].height=81
w=wb['Passages']
for i,x in enumerate(liste,5):
    for j,k in enumerate(['depart','arrivee','etat','description','suite','source'],1):w.cell(i,j).value=x[k]
    w.row_dimensions[i].height=103
w=wb['Méthode']
w['A2']='La scène 23 relie les deux niveaux de la Merveille. Les passages testés dans la maquette restent des restitutions. Voir Sources Merveille.'
w['B5']='Mont-Saint-Michel-Galerie.blend, 26 scènes et quatre bibliothèques liées.'
w['B6']=empreinte(orig/'Mont-Saint-Michel-Galerie.blend')
w['B8']='Gout, plans aux deux niveaux et figure 303. Corroyer, figures 15 et 16 et texte p. 155. POP et photographies récentes.'
w['B9']='Scène 23, visite continue de 212 secondes, 5 088 positions. Les scènes 18 à 22 restent accessibles dans le master.'
w['B14']='Mont-Saint-Michel-Merveille.blend. 27 scènes, cinq bibliothèques relatives. La visite de la scène 23 existe aussi en fichier autonome.'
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
feuille('11','Sources Merveille','12 fichiers de travail. Cliquer sur un repère pour ouvrir sa notice. Chemins et empreintes dans References.csv.',
    ['Fonds','Repère','Titre','Auteur','Droits','Usage'],[21,22,50,33,44,49],
    [tuple(r[k] for k in ('Fonds','Repère','Titre','Auteur','Droits','Usage','Notice')) for r in sources])
f=wb['Sources Merveille']
for i in range(5,f.max_row+1):f.row_dimensions[i].height=105
f.print_area='A1:F'+str(f.max_row)
wb.active=wb['Passages']
wb.save(p/'Inventaire-3D.xlsx')
