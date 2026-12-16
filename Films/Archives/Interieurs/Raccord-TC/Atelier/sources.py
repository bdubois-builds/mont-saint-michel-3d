"""Joindre les trois extraits de l'atlas et trois pièces du fonds numérisé, sans rééchantillonner les originaux."""
from dessins import *
import shutil,hashlib
TC=D.parent/'Trente-Cierges'
SRC=D/'Sources'
SRC.mkdir(exist_ok=True)
fond=D.parent/'RefRaccord'
for n in ['D148','C16','G392']:
    if not (SRC/(n+'.jpg')).exists():shutil.copyfile(TC/'Plans'/(n+'.jpg'),SRC/(n+'.jpg'))
for n in ['C31','G341','T478']:
    if not (SRC/(n+'.jpg')).exists():shutil.copyfile(fond/(n+'.jpg'),SRC/(n+'.jpg'))
for n in ['GPL-3.0.txt','Credits-modele.md','Licences-modele.md','Matrices-Atlas.json']:
    shutil.copyfile(TC/n,D/n)
def digest(n):return hashlib.sha256((SRC/(n+'.jpg')).read_bytes()).hexdigest()
with (TC/'References.csv').open(encoding='utf-8-sig') as f:
    it=csv.reader(f);head=next(it);rows=[r+[digest(r[0])] for r in it if r[0] in ['D148','C16','G392']]
src='https://github.com/bdubois-builds/mont-saint-michel-3d/blob/e54be8390df8bf8eff0b77dc7ff454d1e896e087/'
for row in rows:row[6]='Pointé des piles et de la colonne. Extrait déjà calé dans le dossier Trente-Cierges.'
params=[
 ('T478','Coupe transversale dans l’axe du transept de l’église, vers 1873. AD50, 1 Fi 5-478','Édouard Corroyer','Reproduction publiée par histoirepontorson.eu','https://histoirepontorson.eu/mont-saint-michel/','Niveaux sous le bras nord du transept','abbaye/interieur/transept-croisee/plans/ad50_1fi5-478_coupe-transversale-transept-corroyer.jpg','47d6f9bfbcbd6bda0bba01077e0dd57683f82bef9cea3c7077e8dd3bf8534023'),
 ('C31','Bâtiments de Roger II, au nord de la nef, 1877, p. 109, fig. 31','Édouard Corroyer','Imprimé de 1877','https://archive.org/details/descriptiondelab00corr','Écart vertical Aquilon et promenoir','abbaye/interieur/salles-diverses/plans/corroyer1877_fig31_batiments-de-roger-ii-aquilon-promenoir-dortoir.jpg','87038a88428d2536c051e149bd2aa3668623fd5fc86dae00b9776ca8701c1f5e'),
 ('G341','Coupe transversale du Mont en 1875, publiée par Paul Gout, t. II, p. 341','Édouard Corroyer, reproduction par Paul Gout','Imprimé de 1910',next(r[5] for r in rows if r[0]=='G392'),'Contrôle iconographique du profil nord. Même dessinateur que T478.','documents/plans-gravures/plans/gout1910_v02_p341_coupe-transversale-du-mont-1875-corroyer.jpg','49518355f599b48d53e9e051f44a60ab6dcd06f871787d033434fa4ac266f77e')]
for n,title,a,dr,url,usage,file,sha in params:
    assert sha==digest(n)
    rows.append([n,title,a,'Domaine public. '+dr,'',url,usage,src+'Traverse/References/par-zone/'+file,sha,digest(n)])
with (D/'Sources.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(head+['SHA-256 du JPEG fourni']);w.writerows(rows)
niveaux=[['C31',466,897,10,1719,1441,'Aquilon','Promenoir',6.36],['T478',1360,1683,30,1330,1303,'Chevaliers','Sous le bras nord',0]]
with (D/'Niveaux.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow('Piece,Debut_barre_u,Fin_barre_u,Barre_m,Sol_bas_v,Sol_haut_v,Depart,Arrivee,Difference_modele_m,Estimation_dessin_m,Sensibilite_2px_par_trait_m'.split(','))
    for n,x0,x1,u,y0,y1,*r in niveaux:
        w.writerow([n,x0,x1,u,y0,y1,*r,round((y0-y1)*u/(x1-x0),2),round(4*u/(x1-x0),2)])
