from pathlib import Path
import csv,json,io
from PIL import Image
D=Path(__file__).resolve().parents[1]
J=D/'Etudes'
def lire(n):return list(csv.DictReader((J/(n+'.csv')).open()))
def table(n):return json.loads((J/(n+'.json')).read_text())
def jpg(f,largeur,qualite=90):
    im=Image.open(f).convert('RGB');im.thumbnail((largeur,largeur),Image.Resampling.LANCZOS)
    b=io.BytesIO();im.save(b,format='JPEG',quality=qualite,optimize=True);return b.getvalue()
def png(ver,i):return D/'Rendus'/ver/('Vue-%02d.png'%i)
def photo(n):return J/'Photos'/(n+'.jpg')
photos={r['id']:r for r in lire('Reperes')}
poses=lire('Vues')
stations=[
(1,'À hauteur des boutiques','R03 R297','Les enseignes et les maisons donnent l’échelle. Sur la gauche, des touffes rompent la ligne du mur sans fermer la perspective vers le premier escalier.'),
(2,'Au bord du chaperon','R05 R07','Les tiges partent de la terre et franchissent les pierres de couronnement. Les feuilles du lierre suivent le relief de chaque assise.'),
(11,'Les plantes des joints','R09 R305','La végétation s’interrompt aux nez de marches. Quelques fougères et des plages de lichen occupent les creux du parement.'),
(3,'Derrière les toitures','J017 J019','Vu depuis les toits, le sol se découvre derrière les arbres. Un sous-bois bas et une bande de terre suivent la pente entre deux murs.'),
(12,'Le jardin dans le lacet','J029 J036','Des hortensias blancs et bleus ponctuent les deux côtés du coude. Les arbustes sont groupés près des murs pour laisser respirer la pelouse.'),
(4,'Le long du passage','R10 R11','Le couvert décroît près du rétrécissement. Les pots et la main courante restent lisibles de l’autre côté des marches.'),
(5,'La dernière portion de rue','R264 J038','Le vol longe le jardin à l’image 101. Les nouvelles retombées se détachent sur la pierre ombragée avant l’ouverture vers le ciel.'),
(6,'Le départ des volées','J033 R20','À l’image 119, la végétation accompagne les changements de niveau. La double volée et les garde-corps gardent la priorité dans le cadre.'),
(7,'La terrasse vue du ciel','J021 J032','Le rectangle de gazon reste libre. Les bordures, le portillon et les marches permettent de lire les niveaux sans tracer un nouveau chemin.'),
(9,'La pelouse et les marches','R14 R17','Un érable pourpre marque la rive du pré. Au ras du sol, de petites rosettes suivent les dalles et les touffes se raréfient vers le centre.'),
(8,'Le mur de la Croix','J014 J015','Le parement mêle des pierres grises et brunes dans un mortier clair. La croix de métal et sa figure simplifiée se lisent depuis la pelouse.'),
(10,'Sous le feuillage','R163 R164','La vue oblique montre les couronnes et les ombres portées sur le gazon. Le feuillage pourpre est une interprétation de la couleur visible sur les photos.')]
assert sorted(x for _,_,q,_ in stations for x in q.split())==sorted(photos)
