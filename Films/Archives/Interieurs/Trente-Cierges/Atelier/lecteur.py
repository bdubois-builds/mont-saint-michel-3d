"""Assembler la visite autonome en HTML. Toutes les photographies de cette page sont des rendus Cycles."""
from pathlib import Path
import json,base64,csv
root=Path(__file__).resolve().parents[1]
def photo(p):return 'data:image/jpeg;base64,'+base64.b64encode(p.read_bytes()).decode()
notes={
'09':('Le vantail du promenoir','Le vantail s’ouvre vers le vestibule. Dans l’axe, on aperçoit déjà la fenêtre du sanctuaire. La porte franchie, longer la colonne par la gauche.'),
'02':('La colonne centrale','Au pied du fût, les dalles changent de format. Au-dessus de la corbeille, quatre voûtes d’ogives se partagent un seul appui.'),
'07':('Quatre voûtes sur un appui','La petite salle précède la chapelle. La lumière haute évoque le soupirail que Gout décrit du côté du cloître.'),
'10':('L’arc rampant','Les deux retombées du portail sont décalées. L’arc et la maçonnerie du degré condamné suivent la description de Gout. Le tracé du passage reste une hypothèse.'),
'06':('Le seuil occidental','Le passage se resserre sous un petit cintre. Au-delà de cette porte, les deux travées de la chapelle couvrent une largeur de 6,24 m dans le modèle.'),
'01':('Face au chevet','L’abside se décale vers le sud. Dans l’angle gauche, la Vierge assise et le porte-cierges évoquent la disposition visible sur les photographies de la chapelle.'),
'03':('Les rinceaux du doubleau','Sous l’arc, deux bandes d’ocre rouge suivent la courbure des pierres. Leur dessin reprend le principe de la planche VIII de Gout. Les lacunes sont interprétées.'),
'05':('Le second jour','Les deux baies nord ont été élargies lors des transformations médiévales. Leur lumière indirecte est simulée en retrait des ébrasements.'),
'04':('L’autel et la croix','Une seule marche distingue le sol du sanctuaire. Le mobilier est amovible dans Blender. Les icônes et la sculpture polychrome restent schématiques.'),
'08':('La verrière orientale','Le verre épouse le cintre. Les petits plombs, les barres de fer et le tableau de pierre sont modélisés séparément. La vue au-delà du verre est un ciel simulé.')}
def compiler():
    sec=json.loads((root/'Sections.json').read_text())
    res={'cartes':[],'plans':{},'hist':{}}
    for k,(titre,commentaire) in notes.items():
        name,position,cible,focale=sec['vues'][k]
        res['cartes'].append(dict(id=k,titre=titre,texte=commentaire,p=position,c=cible,f=focale,src=photo(root/'Rendus'/('TC-'+k+'.jpg'))))
    for k in ('C16','D148','G392'):res['hist'][k]=photo(root/'Plans'/(k+'.jpg'))
    for nom,tableau in sec['sections'].items():
        res['plans'][nom]=[sec['axes'][nom],[[k,q] for k,n,q in tableau]]
    with (root/'Trajectoire.csv').open(encoding='utf-8-sig') as f:
        res['points']=[[round(float(r['X']),3),round(float(r['Y']),3)] for r in list(csv.DictReader(f))[::4]]
    pat=Path(__file__).with_name('lecteur.html').read_text()
    (root/'Parcours.html').write_text(pat.replace('%%TC%%',json.dumps(res,ensure_ascii=False,separators=(',',':'))))
if __name__=='__main__':compiler()
