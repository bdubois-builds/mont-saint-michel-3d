"""Points de vue en repère abbatial. Longueurs en mètres, focales en mm."""
from repere import xyz as p,D
import json
hist=json.load((D/'v46.json').open())
indices=[2,3,4,5,6,7,8,10,11,12,13,18,23,24,25,26,35,36,45,46,68,70,337,*range(3962,3968),3987,4301]
soutiens=[hist[i][0]for i in [7,8,10,18,3962,3963,3966,3967]]
voisins=json.loads((D/'Mesures/voisins.json').read_text())
cadres=[hist[i][0] for i in indices]+voisins
proches=[hist[i][0] for i in [8,10,18,46,68,70,*range(3962,3968),3987]]+[n for n in voisins if n.startswith(('V47','V48','V50 • 01','V50 • 02'))]
vues={
'Eperon':(1.35,34,p(-86.8,-26.7,75.4),p(-64.7,-10.9,71.03)),
'Courtine':(1.41,37,p(-85.,-5.2,71.77),p(-64.2,-6.9,72.9)),
'Sud':(1.34,39,p(-73.1,-31.8,74.17),p(-64.,-12.86,71.4)),
'Appuis':(1.61,36,p(-79.15,-17.8,83.47),p(-64.86,-9.7,74.22)),
'Verrieres':(1.48,51,p(-71.8,-4.71,74.54),p(-63.5,-6.21,73.98)),
'Archeres':(1.56,40,p(-72.23,-7.3,66.56),p(-63.93,-6.45,66.85)),
'Glacis':(1.52,34,p(-73.8,-16.38,80.24),p(-65.76,-11.96,74.92)),
'Fruit':(1.3,37,p(-81.2,-3.4,62.),p(-66.8,-7.84,60.46)),
'Tuyaux':(1.68,38,p(-67.58,-9.45,77.97),p(-63.79,-6.42,78.28)),
'Ressaut':(1.42,39,p(-71.21,-20.3,69.69),p(-64.13,-13.33,69.65)),
'Raccord':(1.42,39,p(-66.35,-21.75,78.04),p(-61.23,-11.84,74.92)),
'Soir':(1.55,32,p(-81.94,-21.14,69.22),p(-64.5,-8.4,72.79)),
'Face':(1.39,32,p(-83.69,-7.8,77.1),p(-64.67,-8.6,70.34)),
'Belvedere':(1.44,36,p(-72.7,-3.6,88.1),p(-63.96,-9.79,77.29))}

def reglage(o,key):
    from mathutils import Vector
    ratio,l,at,cible=vues[key]
    o.data.lens=l;o.location=at
    o.rotation_euler=(Vector(cible)-Vector(at)).to_track_quat('-Z','Y').to_euler()
    return ratio

vues['Volet']=(1.43,36,p(-59.52,-19.49,66.92),p(-60.42,-12.95,64.25))
vues['Seuil']=(1.51,37,p(-69.48,-9.26,85.9),p(-63.93,-10.36,78.38))
