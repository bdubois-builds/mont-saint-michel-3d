"""Repères commentés des travaux du réseau de circulation."""
from pathlib import Path
import json
import sys
d=Path(sys.argv[1] if len(sys.argv)>1 else '.')/'Controle'
j=json.loads((d/'etude.json').read_text())
s=[]
def note(titre,p,texte,photo=None):
    r=dict(titre=titre,xyz=[round(float(t),4) for t in p],texte=texte)
    if photo:r['photo']=photo
    s.append(r)
def points(n):
    return j[n]['details']['points']
note('La Liberté • retour de la tour',points('voirie')[0],'Un lit continu et 42 dalles suivent le bord de la courtine jusqu’au-delà du coude.','VR01')
note('Le palier oriental',points('voirie')[1],'Le calepinage reprend le biais du mur. Quinze pierres ferment la lacune près de la première marche.','VR02')
note('Le degré de Gabriel',points('voirie')[2],'Le sol rapporté couvrait une moitié de marche. Le chant du palier et la contremarche ont été repris.','VR03')
note('Le jardin sud du Tripot',points('doublons')[0],'Le couronnement en double est retiré. Un retour en pierre et une bande plantée relient les deux soutènements décalés.','VR04')
note('La venelle du Tripot',[59.533,-18.112,44.26],'La coupe d’onglet ferme la pointe ouverte à l’extérieur du virage.','VR05')
note('Le calvaire',[94.31,-20.53,27.62],'Les quatre pots et leurs bouquets reposent sur le plateau de granite. Le chemin contourne le socle de la croix.','VR06')
note('La montée aux Poulains',[-59.278,-74.751,24.055],'Les deux tronçons du chaperon se rejoignent sur une coupe commune.','VR07')
note('Le portillon du jardin',points('portillon')[0],'Les deux vantaux ouvrent vers le jardin. Cette disposition est proposée pour la visite. Les piles sont conservées.','VR08')
note('La Liberté • deux niveaux',[99.36,-98.72,15.02],'La rive haute est bordée d’une plinthe et d’une main courante. La volée inférieure rejoint le palier à son extrémité.')
note('Ruelle des Cocus',points('retours')[0],'La rive du toit de la maison 062 est rentrée localement. La façade conserve son implantation.')
note('Gabriel • le fût',points('retours')[1],'L’arête côté escalier est rentrée de 16,5 cm. Trois pierres ferment le raccord du côté opposé.')
note('Gabriel • la baie',points('retours')[2],'Le renfoncement de la baie redonne du passage entre la tour et l’abri. La base et le sommet de la tour restent en place.')
note('Escalier du jardin haut',points('rives')[0],'Les pierres de parement sont resserrées au pied des marches en suivant le mur de soutènement.')
note('Gabriel • le palier du moulin',points('rives')[1],'Le bord des dalles est ajusté du côté de la montée, sans déplacer les marches.')
note('Parvis du Châtelet',[51.70,25.60,52.01],'Deux potelets se superposaient aux bornes en fer de la corde. Les bornes et leur corde restent en place.')
note('Le logis des remparts',[134.29,43.25,17.95],'Le tracé passe devant la saillie du logis, en empruntant les pavés existants.')
note('La placette du Grand Degré',points('mobilier')[3],'Le pupitre est tourné et décalé sur une assise stable.')
note('Le perron occidental',[-53.86065,8.60611,63.17445],'Le trajet emprunte le degré existant. Les deux embranchements sont conservés.')
note('Le second angle du jardin sud',points('doublons')[1],'La fondation en place est conservée sous la reprise du parapet.')
for i,r in enumerate(points('elagage')):
    note('Dégagement du feuillage · '+str(i+1),r,'Seule la partie basse du feuillage qui traversait le passage est reprise sur cet arbre.')
(d/'atlas.json').write_text(json.dumps(dict(interventions=s),ensure_ascii=False,indent=1)+'\n')

