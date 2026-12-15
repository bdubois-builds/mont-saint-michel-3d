"""Dériver le nouvel inventaire et le registre des références locales."""
import csv,openpyxl,copy
from pathlib import Path
p=Path(__file__).resolve().parent.parent
source=p.parent/'Mont-Saint-Michel/Traverse/References/par-zone/abbaye/interieur/grande-roue-poulain/manifest.csv'
with source.open() as f, (p/'References.csv').open('w',newline='') as g:
    regist=csv.DictWriter(g,fieldnames=['libpath','title','author','license','license_url','page_url'],extrasaction='ignore')
    regist.writeheader()
    photos=sorted([r for r in csv.DictReader(f) if r['src_kind']=='commons'],key=lambda t:t['libpath'])
    assert len(photos)==8
    for r in photos:regist.writerow(r)
classeur=openpyxl.load_workbook(p.parent/'Promenoir'/'Inventaire-3D.xlsx')
w=classeur['Abbaye']
w['A2']='Sur 12 salles fermées, 5 sont accessibles dans la visite V21. La Roue, le Promenoir et les Chevaliers disposent de modules 3D séparés. Il reste 4 salles à construire.'
w['D14']='Module 3D'
w['D14']._style=copy.copy(w['D17']._style)
w['F14']='Treuil en bois, fosse, arcades, galeries et traîneau. Axe calé sur le poulain. Raccords de visite vers Saint-Martin et Saint-Étienne à construire.'
w.row_dimensions[14].height=max(w.row_dimensions[14].height or 0,54)
w=classeur['Méthode']
w['A2']='La visite V21 conserve son tracé. La salle de la Roue, le promenoir des moines et la salle des Chevaliers existent en modules Blender autonomes.'
w['A9']='Modules 10, 13 et 14'
w['B9']='Salle-de-la-Roue.blend, Promenoir-des-moines.blend et Salle-des-Chevaliers.blend. Implantation commune dans une copie liée. Cotes interprétées.'
w.row_dimensions[9].height=max(w.row_dimensions[9].height or 0,56)
classeur.save(p/'Inventaire-3D.xlsx')
from collections import Counter
w=openpyxl.load_workbook(p/'Inventaire-3D.xlsx')['Abbaye']
compte=Counter(w.cell(i,4).value for i in range(5,21) if w.cell(i,5).value=='Salle')
assert compte=={'Parcourable':5,'À créer':4,'Module 3D':3}
print(compte)
