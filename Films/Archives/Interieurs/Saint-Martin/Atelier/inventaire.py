"""Actualiser les quatre feuilles en conservant les sources de l'inventaire de la Roue."""
import copy,hashlib,openpyxl
from pathlib import Path
from collections import Counter
p=Path(__file__).resolve().parents[1]
master=p.parent/'Master-Mont/Mont-Saint-Michel-Master.blend'
with master.open('rb') as f: sha=hashlib.file_digest(f,'sha256').hexdigest()
wb=openpyxl.load_workbook(p.parent/'Roue/Inventaire-3D.xlsx')
w=wb['Abbaye']
w['A2']='Sur 12 salles fermées, 5 font partie de la visite V21 et 4 autres sont implantées dans le master. Les passages entre ces salles restent partiels.'
w['D13']='Module 3D'
w['D13']._style=copy.copy(w['D14']._style)
for i,t in {
    13:'Sous le bras sud du transept. Berceau, doubleau, abside en cul-de-four et verre à plombs. Seuls les départs de passage sont représentés.',
    14:'Treuil, fosse, galeries, traîneau et prolongement des rails au seuil. La circulation vers les deux chapelles reste à compléter.',
    17:'Deux nefs, voûtes et chapiteaux. Retrait du parvis repris dans le master. Accès à pied depuis les autres salles à compléter.',
    18:'Sous le cloître. Quatre vaisseaux, deux cheminées, galerie, vitraux et escaliers. Embrasures dégagées dans le master.'
}.items():
    w['F'+str(i)]=t
    w.row_dimensions[i].height=max(w.row_dimensions[i].height or 0,58)
w=wb['Méthode']
w['A2']='Le master réunit la visite et quatre salles supplémentaires dans le même repère. Les cotes de restitution sont indicatives.'
w['A5']='Master vérifié'
w['B5']='Mont-Saint-Michel-Master.blend, 12 scènes. La scène 00 rassemble 6 396 objets. Les contrôles de parcours antérieurs concernent la visite V21.'
w['C5']='Projet de base'
w['C5'].hyperlink='https://github.com/bdubois-builds/mont-saint-michel-3d/tree/482e1bd272ae37fcfd632775683c9e29c880a2fc'
w['A6']='SHA-256 du master';w['B6']=sha
w['B8']='Édouard Corroyer (1877), figures 15 à 17. Pour Saint-Martin, figure 16, repère B′, et Paul Gout (1910), figures 54 et 244.'
w['A9']='Étapes 09, 10, 13 et 14'
w['B9']='Saint-Martin, Roue, Promenoir et Chevaliers. Géométries et matériaux partagés avec les scènes de prises de vues 10 à 13. Éclairages de studio distincts.'
for i in (5,6,8,9): w.row_dimensions[i].height=max(w.row_dimensions[i].height or 0,61)
wb.save(p/'Inventaire-3D.xlsx')
w=openpyxl.load_workbook(p/'Inventaire-3D.xlsx')['Abbaye']
compte=Counter(w.cell(i,4).value for i in range(5,21) if w.cell(i,5).value=='Salle')
assert compte=={'Parcourable':5,'À créer':3,'Module 3D':4}
print(sha,compte)
