"""Mettre à jour l'inventaire des intérieurs pour l’Aumônerie."""
import copy,hashlib,openpyxl,sys
from pathlib import Path
from collections import Counter
p=Path(__file__).resolve().parents[1]
master=p/'Master-lie.blend'
with master.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
wb=openpyxl.load_workbook(Path(sys.argv[1]) if len(sys.argv)>1 else p.parent/'Saint-Etienne/Inventaire-3D.xlsx')
w=wb['Abbaye']
w['A2']='Sur les 12 salles fermées de cet inventaire, 5 sont parcourues dans la visite V21 et 6 autres sont implantées dans le master. Les circulations restent partielles.'
assert w['B19'].value=='Aumônerie'
w['D19']='Module 3D'
w['D19']._style=copy.copy(w['D13']._style)
w['F19']='Deux nefs et sept travées sous la salle des Hôtes. Huit fenêtres, porte du Cellier et premières marches du degré. Sans aménagement commercial.'
w.row_dimensions[19].height=70
w['F20']='À construire derrière les vantaux de l’Aumônerie, sous les Chevaliers. La porte est modélisée du côté de l’Aumônerie.'
w.row_dimensions[20].height=70
w=wb['Méthode']
w['A2']='La maquette rassemble la visite et six salles supplémentaires. Les cotes des restitutions sont indicatives.'
w['A5']='Master lié vérifié'
w['B5']='Master-lie.blend contient 16 scènes. Afficher la scène 15 pour l’Aumônerie et la scène 14 pour Saint-Étienne. Le fichier dépend du master Saint-Martin.'
w['C5']='Projet de base'
w['C5'].hyperlink='https://github.com/bdubois-builds/mont-saint-michel-3d/tree/2d266081a534b35d1191f439559275062341df84'
w['A6']='SHA-256 du master lié';w['B6']=sha
w['B8']='Édouard Corroyer (1877), fig. 15 à 17, dont J sur les fig. 15 et 16, fig. 56 et 58. Paul Gout (1910), fig. 54 et 244 pour Saint-Martin, fig. 284, 285 et 449 pour Saint-Étienne.'
w['A9']='Étapes 09 à 11, 13 à 15'
w['B9']='Saint-Martin, Roue, Saint-Étienne, Promenoir, Chevaliers et Aumônerie. Géométries et matières partagées avec les scènes 10 à 15. Soleils de studio distincts.'
for i in (5,6,8,9):w.row_dimensions[i].height=max(w.row_dimensions[i].height or 0,66)
wb.save(p/'Inventaire-3D.xlsx')
w=openpyxl.load_workbook(p/'Inventaire-3D.xlsx')['Abbaye']
compte=Counter(w.cell(i,4).value for i in range(5,21) if w.cell(i,5).value=='Salle')
assert compte=={'Parcourable':5,'À créer':1,'Module 3D':6}
print(sha,compte)
