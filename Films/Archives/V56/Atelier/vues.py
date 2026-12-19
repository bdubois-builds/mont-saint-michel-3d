"""Stations métriques de l'élévation est, du seuil à la pointe de croupe."""
from axe import xyz3 as p,D
import json
hist=json.load((D/'v46.json').open())
def noms(i):return [hist[j][0]for j in i]
indices=[3,15,16,18,*range(51,69),*range(3536,3545),*range(573,594),*range(4436,4441),4,5,6,7,8,14,17,20,23,24,25,35,36,45,70,19,21,22,42,1261,1262,1263,1264,1265,1268,1276,1279,1286,1287,1288,1484,*range(3786,3817),*range(4460,4468),*range(4234,4242),*range(4468,4516)]
cadres=noms(indices)
if (D/"Mesures/voisins.json").exists():cadres+=json.loads((D/"Mesures/voisins.json").read_text())
proches=noms([17,4504,4505,4506,4507,1262,4238,4241])
vues={
'Pavillon':(1.38,44,p(-12.31,81.02,8.57),p(-7.343,76.411,-3.084)),
'Cheminee':(1.17,45,p(10.33,82.6,-10.54),p(4.841,78.931,-12.48)),
'Logis':(1.25,43,p(10.55,77.16,34.17),p(-.75,71.73,-.38)),
'Arcatures':(1.27,48,p(1.3,73.1,18.6),p(-.43,71.91,0)),
'Chatelet':(1.65,44,p(27.22,80.4,32.82),p(4.4,70.1,-2.8)),
'Gardes':(1.32,43,p(-4.4,65.27,14.68),p(-.1,63.59,.1)),
'Oculus':(1.26,52,p(2.12,65.88,5.22),p(.083,64.79,0)),
'Retour':(1.27,36,p(-14.03,70.56,9.82),p(-5.65,67.01,-1.4)),
'Gable':(1.35,47,p(-5.98,73.52,5.01),p(-2.36,74.2,0)),
'Fenetres':(1.12,43,p(3.65,70.48,5.02),p(1.244,71.62,-.1)),
'Corniche':(1.58,58,p(4.03,74.81,6.67),p(1.64,75.62,0)),
'Croupe':(1.46,53,p(10.93,85.8,18.24),p(-.55,78.34,-3.05)),
'Epi':(1.01,54,p(-3.81,84.42,-.98),p(-.416,83.13,-5.21)),
'Couverture':(1.44,38,p(5.2,93.28,-6.77),p(-.02,78.8,-7.01)),
'Porte':(1.04,42,p(2.9,62.54,5.83),p(-.29,62.52,.0)),
'Profil':(.827,49,p(-2.28,70.31,30.54),p(-.47,71.62,-.2)),
'Diffus':(1.46,44,p(11.92,71.9,20.),p(-.08,70.29,-.15)),
'Matin':(1.61,43,p(-12.5,74.1,23.44),p(-.88,71.5,-.14))}

def reglage(o,key):
    from mathutils import Vector
    ratio,l,at,cible=vues[key]
    o.data.lens=l;o.location=at
    o.rotation_euler=(Vector(cible)-Vector(at)).to_track_quat('-Z','Y').to_euler()
    return ratio

