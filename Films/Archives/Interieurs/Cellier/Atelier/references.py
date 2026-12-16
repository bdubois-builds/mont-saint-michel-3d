"""Sources du Cellier et index de pistes. Entrées locales, sans reproduction des fichiers POP."""
from pathlib import Path
import csv,hashlib,sys,re
from collections import Counter
R=Path(__file__).resolve().parents[1]
d=Path(sys.argv[1])
def lire(n):
    with (d/n).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def ecrire(n,entete,donnees):
    with (R/n).open('w',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(entete);w.writerows(donnees)
fiches=lire('cellier.csv')
comptes=Counter()
notes={'P01':'Disposition de la boutique. Enduit clair et luminaire suspendu.',
       'P02':'Perspective vers la porte ouverte. Appuis et niveau du sol.',
       'P03':'Vue vers les vantaux fermés. Arc segmentaire et éclairage actuel.',
       'P04':'Vue ancienne vers l’Aumônerie. Seuil et niche à droite.',
       'D01':'Corroyer, figure 15. Plan général, murs et communications.',
       'D02':'Corroyer, figure 59. Coupe de la Merveille occidentale et superposition des supports.',
       'D03':'Corroyer, p. 155. Trois nefs, piles carrées, cinq fenêtres et escalier ouest.',
       'D04':'Gout, figure 303. Plan après restauration et rythme des travées.',
       'D05':'Gout, figure 304. Proportions des piles et retombées.',
       'D06':'Orientation générale. Schéma de situation.',
       'AP07R06527':'Passage vers l’Aumônerie, reprise de maçonnerie et niche.',
       'AP54L01970':'Porte des jardins, état de 1908.',
       'AP77LT02592':'Dallage en bandes et proportions des piles en 1952.'}
rows=[]
for r in sorted(fiches,key=lambda a:a['library_path']):
    name=Path(r['library_path']).name
    family='P' if '/commons/' in r['library_path'] else ('D' if '/plans/' in r['library_path'] else 'AP')
    comptes[family]+=1
    ident=Path(name).stem if family=='AP' else family+str(comptes[family]).zfill(2)
    f=(d/'pop' if family=='AP' else d/'refs'/('commons' if family=='P' else 'plans'))/name
    rows.append([ident,r['title'],r['author'],r['date_taken'],notes.get(ident,'Vue du Cellier. Contrôle visuel des volumes et de la finition.'),r['page_url'],r['license'],r['license_url'],name,r['git_path'],hashlib.sha256(f.read_bytes()).hexdigest()])
assert comptes=={'P':4,'D':6,'AP':11},comptes
ecrire('References.csv',['Repère','Titre','Auteur ou fonds','Date du catalogue','Usage','Source','Droits','Lien de licence','Fichier','Chemin du dépôt','SHA-256'],rows)
notices={r['REF']:r for r in lire('all.csv')}
pistes=[]
for ident,r in notices.items():
    leg=r['LEG']
    if re.search('gros[- ]pil',leg,re.I):g='Crypte des Gros Piliers';u='Contrôler les piles et la lumière du modèle existant.'
    elif re.search('aquilon',leg,re.I):
        g='Aquilon';u='Situer la crypte et ses accès par rapport au Promenoir. Vérifier les changements d’appellation.'
    elif re.search('crypte carolingienne',leg,re.I):g='Notre-Dame-sous-Terre';u='État antérieur à la restauration. Distinguer les deux nefs et la double pile.'
    elif re.search('notre[- ]dame[- ]sous',leg,re.I):g='Anciennes attributions';u='Vérifier la localisation. Légende historique associant Notre-Dame-sous-Terre à la roue, au charnier ou à l’ossuaire.'
    elif ident in ['AP07R06950','AP07R06951','APMH00114933','APMH00114934','APMH00114935','APMH00114936','APMH00114937','APMH00114938']:
        g='Logis de l’abbé';u='Comparer les états et niveaux séparément. Conserver la date et la nature du relevé.'
    elif ident in ['APMDP051503','APMDP051504','APMDP051505','APMDP051506','APMDP051509','AP66N00019','AP66N00020','AP76N00341','AP08R00359']:
        g='Plans et coupes';u='Comparer les niveaux, vérifier la localisation et la date du projet.' if ident!='AP76N00341' else 'Notice seule, image non récupérée. Aucun détail déduit de ce document.'
    else:continue
    pistes.append([g,ident,leg,r['AUTP'],r['DATPV'],u,'https://pop.culture.gouv.fr/notice/memoire/'+ident,r['COPY']])
ecrire('Pistes-POP.csv',['Secteur','Numéro','Légende du catalogue','Auteur ou fonds','Date','Piste de lecture','Notice','Droits'],sorted(pistes))
print(comptes,len(pistes),Counter(r[0] for r in pistes))
