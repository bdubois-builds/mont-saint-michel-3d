"""Fiches des 54 constats initiaux et liens vers les photographies virtuelles."""
from legendes import *
from pathlib import Path as P
import csv,json
def trouver(i):
    renvoi={2:'Fanils',3:'Rue3',4:'Moulin',5:'Rue5',7:'Rue7',8:'Enclos',9:'Jumeaux',10:'Enclos',11:'Terrasse',15:'Acces',17:'Calotte',18:'Loggia'}
    return renvoi.get(i)
def notes():
    cartes=json.load(open('Mesures/legende.json'))
    mes=list(csv.DictReader(open('Mesures/trois-releves.csv')))
    assert len(cartes)==len(mes)==len(sujets)==54
    for i,(c,r,nom) in enumerate(zip(cartes,mes,sujets),1):
        assert c['id']==r['id']
        if i in precisions:note=precisions[i]
        elif trouver(i):note=next(d[3] for d in duos if d[0]==trouver(i))
        elif r['bandes']=='0':note='Les deux bandes ne confirment pas ensemble cet écart. Chercher une vue latérale ou une coupe avant de déplacer l’ouvrage.'
        elif r['classe']=='2':note='Le laser signale le sol. Distinguer le terrain des feuilles, murs et passages à plusieurs niveaux.'
        else:note='Les deux bandes concordent. Contrôler l’emprise, la rive du toit et ses raccords avec les ouvrages voisins.'
        c.update(r,nom=nom,texte=note,vue=trouver(i))
    P('Mesures/fiches.json').write_text(json.dumps(cartes,indent=1,ensure_ascii=False))
if __name__=='__main__':notes()
