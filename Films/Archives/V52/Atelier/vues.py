from repere import xyz as p,D
import json
# format (largeur sur hauteur, focale en mm sur 36, point de vue et point visé)
vues={
'Lanternon':(1.26,50,p(-4.1,-11.34,129.10),p(0,0,131.1)),
'Pointe':(.56,62,p(-6,-24,143.5),p(0,0,146.10)),
'Toit':(1.15,45,p(-9.8,-25,120.4),p(0,0,122.58)),
'Lucarne':(1.54,43,p(1.35,-9.20,119.94),p(.03,-4.12,118.63)),
'Pinacles':(1.17,48,p(7.66,-6.75,135.47),p(-.2,-.65,136.45)),
'Chapiteaux':(1.44,49,p(-.8,-5.66,131.19),p(-.38,-1.54,131.64)),
'Balcon':(1.5,46,p(-2.54,-6.35,128.68),p(-.80,-1.88,129.74)),
'Ange':(.76,59,p(5,-11,155.),p(.04,0,155.35)),
'Tour':(.60,53,p(-36,-80,122),p(0,0,130.77)),
'Soir':(.72,45,p(42,-53,110),p(0,0,134.)),
'Diffus':(1.26,50,p(-4.1,-11.34,129.10),p(0,0,131.1)),
'Couverture':(1.2,48,p(15,13,137.9),p(0,0,122.4)),
'Fleurons':(1.4,62,p(-.34,-5.95,137.9),p(.23,-.81,138.43)),
'Revers':(1.35,51,p(2.72,11.31,132.6),p(0,0,131.35))}
hist=json.load((D/'v46.json').open())
cadres=[hist[i][0]for i in [2,3,28,29,30,31,32,41,50]]
def reglage(o,key):
    from mathutils import Vector
    ratio,l,at,cible=vues[key]
    o.data.lens=l;o.location=at
    o.rotation_euler=(Vector(cible)-Vector(at)).to_track_quat('-Z','Y').to_euler()
    return ratio

