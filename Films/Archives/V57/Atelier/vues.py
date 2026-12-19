"""Points de vue des trois secteurs de contrôle, en mètres dans le repère du Mont."""
from repere import D, xyz as p
import json,sys
vues={
'Gabriel':(1.67,43,(-122,-94,24),(-92,-70,14.5)),
'Fanils':(1.48,43,(-113,-58,34),(-91,-67,13.5)),
'Guerite':(1.35,50,(-111,-77,23),(-93,-70,14)),
'Cour':(1.57,39,(-81,-66,20),(-92,-69,14)),
'Enclos':(1.33,46,(-98,-72,23),(-87,-60,15)),
'Chevet':(1.38,44,p(64,-26,103),p(25,-4,89)),
'Rayon':(1.48,45,p(53,4,92),p(29,0,87)),
'Chapelles':(1.45,43,p(23,-35,93),p(19,-11,87.5)),
'Nord':(1.53,44,p(41,30,98),p(20,7,87)),
'Bases':(1.48,44,p(46,-12,84.1),p(27,-3,80.8)),
'Pres':(1.28,52,p(39,5,84),p(31.9,1,86)),
'Crypte':(1.41,48,p(43,5,79.4),p(29,1,77.02)),
'Raccord':(1.42,46,p(39,-20,83.4),p(26,-4,79.86)),
'Retour':(1.48,45,p(47,27,88),p(24,7,80)),
'Pignon':(.87,43,p(82,33,90),p(45,22,83)),
'Lancettes':(1.03,46,p(66,20,86),p(45,24,88)),
'Refec':(1.32,45,p(71,48,101),p(43,22,87))}
def liste(keys):
    c=json.loads((D/'cadre-avant.json').read_text())
    return set(n for key in keys for n in c['f' if key in list(vues)[:5] else 'r' if key in list(vues)[5:14] else 'm'])
def reglage(o,key):
    from mathutils import Vector
    ratio,l,at,cible=vues[key]
    o.data.lens=l;o.location=at
    o.rotation_euler=(Vector(cible)-Vector(at)).to_track_quat('-Z','Y').to_euler()
    return ratio

vues.update({
'Arrivee':(1.717,55,(-46.,-443.,111.),(0.,-10.,55.)),
'Panorama':(1.811,51,(246.,-369.,151.),(0.,-6.,55.)),
'Survol':(1.777,39,(174.,-158.,154.),(3.,1.,69.)),
'Sommet':(1.777,46,p(97.,-74.,131.),p(9.,0.,94.)),
'Orient':(1.777,51,p(99.,35.,107.),p(27.,11.,84.)),
'Grands':(1.69,47,p(84.,-9.,102.),p(27.,0.,88.)),
'Parvis':(1.66,48,(-129.,-116.,40.),(-84.,-75.,17.)),
'Couesnon':(1.777,43,(-157.,-96.,46.),(-95.,-64.,17.)),
'Balcons':(1.777,42,p(36.,-68.,95.),p(23.,-7.,81.)),
'VersLaMer':(1.73,49,p(73.,53.,104.),p(36.,21.,82.)),
'Abbaye':(1.524,42,p(76.,-1.,99.),p(27.,-1.,93.))})
vues.update({
'Moulin':(1.48,48,(-135,-78,27),(-115,-49,16.)),
'Acces':(1.48,42,(-91,-55,26),(-112,-47,19.6)),
'Tour':(1.291,47,(-98,-26,38),(-114,-48,16.2)),
'Ciel':(1.197,42,(-113,-50,44),(-114,-49,15.)),
'Rue3':(1.34,49,(90,-67,34),(104,-73,22.6)),
'Rue5':(1.34,51,(100,-49,35),(111,-52,21.8)),
'Rue7':(1.34,46,(85,-78,29),(98,-83,16.4)),
'RueHaute':(.71,22,(109.44,-50.01,13),(111.5,-56,18.05)),
'GrandeRue':(.71,21,(102.13,-68.32,10.98),(101.03,-74,16.091)),
'Pans':(.71,22,(95.173,-83.71,10.12),(98.97,-80,14.73))})
partage={k:('g' if i<4 else 'b')for i,k in enumerate(list(vues)[-10:])}
def selection(keys):
    c=json.loads((D/'cadre-rues.json').read_text())
    c.update(json.loads((D/'cadre-autres.json').read_text()))
    return set(n for key in keys for n in c[partage[key]])
def suites(z,g):
    partage.update(dict.fromkeys(g,z))
    vues.update(g)
suites('v',{
'Terrasse':(1.381,50,(99.5,-3.1,49),(81.,5.,39.5)),
'Loggia':(1.428,46,(95.5,10.,44.),(81,4.85,40.1)),
'Hauteurs':(1.26,52,(91.,1.,57.),(80,4.85,38.8))})
suites('s',{
'Jumeaux':(1.5,47,(36.,-64.,58.),(47.,-45.,44.)),
'Bosquet':(1.62,44,(57.,-42.,63.),(48.,-45.,44.)),
'Verger':(1.3,49,(80,-33,54),(66,-32,39)),
'Jardin':(1.4,43,(71.,-48.,50.),(66.,-32.,39.))})
suites('t',{
'Angle':(1.341,50,(5.,35.,105.),(1.,15.,92.)),
'Plomb':(1.32,51,(4.,16.,118.),(2.,14.95,89.22)),
'Passage':(1.317,43,(-22.,7.,94.),(-11.8,10.21,81.)),
'Degre':(1.391,46,(-13.3,9.,102.),(-11.8,10.21,81.))})

suites('t',{
'Calotte':(1.22,48,p(16,21,99),p(6.2,14.12,90.)),
'Tete':(1.44,43,p(12,22,94),p(6.1,14.25,89.)),
'Abs':(1.26,43,p(12,19.91,87),p(6.49,14.9,86.24))})
def voyage(k,t):
    # Interpolation de caméra seule, géométrie immobile à la position 398.
    import numpy as np
    if k==0:
        a,b=(-114,-378.,96.),(-39.,-354.,107.)
        c,d=(0.,-3.,58.),(2.,-4.,59.);l=46.7
    elif k==1:
        a,b=(-155.,-108.,47.),(-143.,-86.,39.)
        c,d=(-101.,-59.,16.5),(-102.,-61.,16.6);l=41.
    else:
        a,b=p(78.,-16.,100.),p(75.,8.,103.)
        c,d=p(25.,-2.,89.),p(25.,3.,89.32);l=46.5
    def lerp(u,v):return tuple(np.array(u)*(1-t)+np.array(v)*t)
    return 16/9,l,lerp(a,b),lerp(c,d)
for k in range(3):
    for i in range(5):vues['Vol%d%d'%(k,i)]=voyage(k,i/4)

suites('s',{'Comble':(1.454,43,(57.412,-44.213,44.64),(49.14,-40.8,40.88)),
'Palier':(1.58,45,(55.2,-35.112,48.7),(48.2,-40.61,40.62))})
