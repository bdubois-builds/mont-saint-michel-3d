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
(12,'Le bord du palier','R305 R257','Le dallage formait une pointe au-dessus du petit escalier. Un massif suit maintenant son arrondi. Le lierre passe sur la bordure et rejoint la végétation plus basse.'),
(1,'À hauteur des marches','R10 R11','Depuis la rue, la pente du mur faisait disparaître la distinction entre la marche et le jardin. À droite, un retour en pierre ferme le palier et laisse voir le départ des deux volées.'),
(2,'Au-dessus du tournant','R14 R17','On distingue le changement de direction au milieu des marches. Les deux murets superposés sont réunis et la terre occupe le repli derrière leur angle.'),
(13,'Le virage du panneau','R15 R16','Au passage de la caméra, deux couvertines divergeaient près du panneau. Le nouveau muret borde un massif de rosettes aux feuilles dressées. Le débouché entre les murs reste libre.'),
(14,'Le dernier ressaut','R20 R09','À droite du cadre, le mur formait une lame qui remontait jusqu’à la courtine. Le parapet se termine maintenant par une tête en pierre. La photographie de rue permet de comparer le grain des parements.'),
(5,'Sous la Croix de Jérusalem','J021 J032','La pelouse forme le repère du haut. Le nouveau couronnement longe la pente sur sa rive basse. Le massif suit le mur de soutènement sans fermer le pré.'),
(7,'La traverse à l’ombre','J014 J015','Le second mur coupait le pied du talus. Une seule rive en redents suit maintenant le changement de niveau. La roche reste visible entre les touffes de fougères.'),
(3,'Les trois niveaux du jardin','J029 J036','Du premier escalier aux arbres du haut, les plans se détachent grâce aux ombres sous les couronnements. La nouvelle maçonnerie suit les niveaux du jardin sur deux retours.'),
(8,'La terrasse suspendue','J017 J019','Les tiges franchissent les chaperons et retombent sur le parement. Les auges et les consoles sont modélisées côté terre. Leur disposition est une hypothèse paysagère.'),
(11,'Le granit du lacet','J033 J038','Les joints suivent des lits légèrement irréguliers. Quelques assises se dédoublent. La patine du granit varie entre les creux et les faces exposées.'),
(4,'La sente du rocher','R256 R264','La rive aval se dédoublait à mi-pente. Le mur descend maintenant par paliers. Des touffes discontinues reprennent le pied rocheux de l’autre côté du passage.'),
(10,'Les deux cours en contrebas','R255 R259','Deux pointes de mur se croisaient devant les volets. Une ligne de couronnement relie les deux volées. Les venelles photographiées donnent une indication de largeur et de matière.'),
(9,'Aux fenêtres des maisons','R169 R309','Les jardinières reprennent les axes des baies de la maquette. Les vues du presbytère documentent le voisinage. La présence de pots à ces fenêtres reste à vérifier.'),
(6,'Dans la cour basse','R167 R213','Les pavés, les grilles de sol et les potées prolongent la matière des venelles. La Licorne et l’hôtel Saint-Pierre donnent des exemples de cours du bourg. La disposition derrière ces deux façades est proposée.')]
assert sorted(x for _,_,q,_ in stations for x in q.split())==sorted(photos)
