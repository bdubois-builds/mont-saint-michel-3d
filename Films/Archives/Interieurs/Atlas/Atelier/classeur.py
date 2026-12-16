"""Regrouper les tables et distinguer la position des files de leur portée."""
from registre import *
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter
import re
def produire():
    ecarts=[['Plan','File','Piles','Distance médiane (m)','Moyenne ΔX (m)','Moyenne ΔY (m)','Entre axes extrêmes, archive (m)','Entre axes extrêmes, modèle (m)','Différence de longueur (m)']]
    for k in ordre[:8]:
        fam='AU' if niveau[k]==0 else 'HO' if niveau[k]==1 else None
        if not fam:continue
        d=analyse(k)
        ids=[fam+str(j) for j in range(1,7)]
        if not all(o in d and not pli(k,o) for o in ids):continue
        ext=np.linalg.norm(point(k,ids[-1])-point(k,ids[0]))
        mdl=np.linalg.norm(np.subtract(model[ids[-1]],model[ids[0]]))
        ecarts.append([k,noms[fam],len(ids),*np.round([np.median(normes(k,fam)),*np.mean([d[o] for o in ids],0),ext,mdl,ext-mdl],3)])
    ecrire('Files.csv',ecarts)
    ecrire('Stations.csv',[['Dessin','Plan de coupe','Cote HT (m)','Abscisse','Ordonnée','Traits DXF']]+[
        [f.stem,'XYZ'[g['axe'][0]],g['axe'][1],*('XYZ'[j] for j in g['axe'][2]),sum(len(l) for _,_,l in g['lignes'])]
        for f in sorted((p/'Geometrie').glob('*.json')) for g in [geom(f.stem)]]+[['Profil-V04','Axe des marches','Variable','Distance s','Z',sum(len(l) for _,_,l in geom('Profil-V04')['lignes'])]])
    ecrire('Priorites.csv',[
        ['Ordre','Secteur','Observation','Prochain contrôle','Documents','Ouvrir la superposition'],
        [1,'Trente-Cierges','Aucun impact dans la grille centrale de 81 rayons.','Relever les deux travées, l’abside, le sol et les baies sur les coupes du transept.','C16, D148, G392, Gout pl. XVI',web+'#Trente-Cierges'],
        [2,'Avant-salle','6 impacts sur le bord du vestibule. La salle reste à identifier en volume.','Localiser la pile centrale sous les quatre voûtes, les passages et le soupirail.','Gout, t. II, fig. 311 et p. 479–480',web+'#Trente-Cierges'],
        [3,'Hôtes et Aumônerie','La troisième pile est décalée de 0,78 m suivant X entre les deux files dans la maquette.','Comparer les axes extrêmes, les appuis et les phases de travaux avant de modifier les volées.','Onglet Files et coupes Est, Hotes',web+'#G134E'],
        [4,'Cloître et réfectoire','Le retour sud du pignon est plus incertain que le centre du portail.','Reprendre les parements et l’épaisseur du pignon. Conserver la caméra 27.','C17 et D137, PO1 et RE2',web+'#D137'],
        [5,'Aquilon et promenoir','Huit observations sont isolées au pli du livre.','Recaler chaque demi-feuille avec des appuis locaux. Vérifier le niveau de l’escalier.','G388, G392 avec C15 et C16',web+'#G392'],
        [6,'Logis de l’abbé','La distribution intérieure n’a pas été auditée pièce par pièce.','Séparer état existant et projet de restauration. Inventorier chaque niveau.','POP, APMH00114933 à APMH00114938','']])
    b=Workbook();b.remove(b.active)
    b.properties.title='Le Mont-Saint-Michel • Contrôle des restitutions'
    b.properties.creator='Atelier du Mont-Saint-Michel'
    tables=[('Priorités','Priorites',[9,26,47,51,31,26]),('Plans','Synthese',[16,13,17,17,17,22,16,26]),
      ('Files','Files',[14,24,11,20,16,16,22,22,20]),('Niveaux','Niveaux',[15,15,22,16,16,15,18,18,19]),
      ('Contrôles','Controles',[13,13,27,20,14,14,14,14,23,23,16]),('Stabilité','Stabilite',[13,13,16,26,26]),
      ('Sondages','Sondages',[18,12,12,14,14,52,14]),('Passage V04','Passage-V04',[12,14,16,16,16,16,43,16,45,16,20]),('Stations','Stations',[21,16,16,15,15,19]),
      ('Sources','Bibliographie',[14,52,30,36,25,25,20]),('POP','Index-POP',[21,58,23,30,24])]
    for nom,src,largeur in tables:
        s=b.create_sheet(nom);s.sheet_view.showGridLines=False
        s.sheet_properties.pageSetUpPr.fitToPage=True
        s.page_setup.orientation='landscape';s.page_setup.fitToWidth=1;s.page_setup.fitToHeight=0
        s.sheet_properties.tabColor='B44F28' if src=='Priorites' else '006966'
        s.freeze_panes='B2';s.print_title_rows='1:1'
        for j,w in enumerate(largeur,1):s.column_dimensions[get_column_letter(j)].width=w
        with (p/(src+'.csv')).open(encoding='utf-8-sig') as f:
            for i,line in enumerate(csv.reader(f),1):
                ht=45 if i==1 else 24
                for j,txt in enumerate(line,1):
                    url=txt.startswith('https://')
                    if url:v='Ouvrir ↗'
                    elif re.fullmatch(r'-?\d+(\.\d+)?',txt) and src not in ['Bibliographie','Index-POP']:v=float(txt)
                    else:v=txt
                    c=s.cell(i,j,v)
                    if url:c.hyperlink=txt
                    fg='FFFFFF' if i==1 else 'A4441D' if url or 'pli' in txt else '103F40'
                    c.font=Font(name='Calibri',size=11,color=fg,bold=i==1 or j==1,underline='single' if url else None)
                    c.fill=PatternFill('solid',fgColor='104C4B' if i==1 else 'EEF4F1' if i%2==0 else 'FBF9F3')
                    c.alignment=Alignment(vertical='center',wrap_text=True,indent=1)
                    if isinstance(v,float):
                        if v%1 or 'm)' in s.cell(1,j).value:c.number_format='0.000'
                    else:ht=max(ht,17*(1+int(len(v)/(.83*largeur[j-1])))+9)
                s.row_dimensions[i].height=min(ht,205)
        s.auto_filter.ref=s.dimensions
    b.save(p/'Registre.xlsx')
if __name__=='__main__':produire()
