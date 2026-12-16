"""Lecteur autonome. Le même gabarit sert en local et sur GitHub Pages."""
from dessins import *
bounds=dict(T=[-47,12,60,84],V=[-19,6,66,79],P=[-30,-6,61,76],O=[-13,13,60,90],E=[-17,13,60,90],A=[-26,-12,62,75],D=[-25,-4,67,79])
comments=dict(T='Les trois points désignent le sol des Chevaliers, des Trente-Cierges et de Saint-Martin. La coupe de Corroyer suggère un ordre différent pour les deux cryptes.',V='La coupe traverse la montée de quatre puis six marches. La descente vers les Chevaliers est oblique par rapport à ce plan.',P='Les sols de l’Aquilon et du promenoir sont distants de 6,36 m dans le modèle.',O='De bas en haut, le cellier, les Chevaliers et le cloître.',E='De bas en haut, l’aumônerie, les Hôtes et le réfectoire.',A='Le premier repos de la descente est à 67,832 m.',D='La branche des Trente-Cierges conserve le niveau bas du vestibule.')
notes={'27':'À la sortie du promenoir, la galerie s’élève de 1,86 m avant de redescendre aux Chevaliers. La coupe V traverse la montée.','22':'Après le tronçon partagé avec la scène 27, le promenoir rejoint l’Aquilon en 36 hauteurs. Les sondages incluent les joints repris sur les deux repos.','28':'La caméra de la scène 28 gagne la chapelle sans marche sur son axe. Le niveau historique de la crypte reste à confirmer.','04':'Travail de contrôle sur un axe construit. Il ne s’agit pas d’un vol enregistré. Les 545 points sont espacés de 2,5 cm.'}
v={k:[] for k in routes}
for i,r in enumerate(vol):
    k=r['Scene'];axis='E' if i<4 else 'T' if i<9 else 'P' if i<15 else 'V' if i<18 else 'O' if i<20 else 'A' if i<22 else 'P' if i<24 else 'O'
    v[k].append([r['Volée'],int(r['Premier_point']),int(r['Dernier_point']),int(r['Hauteurs_signees']),axis])
v['22']=[[a,i-6912,j-6912,n,u] for a,i,j,n,u in v['27'][8:15]]+v['22']
v['28']=[['La colonne',130,311,0,'D'],['Le seuil',396,505,0,'D'],['Le sanctuaire',565,744,0,'T']]
v['27'].insert(0,['Le portail du réfectoire',396,540,0,'O'])
marks=R['marques'];marks['04']=[[1,'Depuis l’abbatiale'],[210,'Les dix degrés'],[366,'Vers la galerie du cloître']]
obj=dict(t=sections,c=data,h=res,r={k:a.round(4).tolist() for k,a in routes.items()},v=v,bounds=bounds,notes=notes,comments=comments,marks=marks)
html=(D/'Atelier'/'lecteur.html').read_text().replace('__DATA__',json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
(D/'Parcours.html').write_text(html)
base='https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/Interieurs/Niveaux-Nord/'
for path in ['Niveaux-Nord.pdf','Fiche-terrain.pdf','Escaliers.blend','LIRE-MOI.md']:
    url=base+path if not path.endswith('.md') else base.replace('raw.githubusercontent.com','github.com').replace('/main/','/tree/main/').rstrip('/')
    html=html.replace('href="'+path+'"','href="'+url+'"')
(D/'calculs'/'niveaux-nord.html').write_text(html)

