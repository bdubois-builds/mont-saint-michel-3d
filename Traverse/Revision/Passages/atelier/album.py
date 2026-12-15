"""Comparaisons sans serveur. L'album embarque les images originales sans retouche."""
from pathlib import Path
import csv,base64,json,sys,hashlib
from couleur import SOURCES
ICI=Path(__file__).resolve().parent
DOSSIER=ICI.parent
# Nom de la caméra, titre court, légende, témoin photographique, image de projection.
VUES=[
('13-AlSepPhoenix','Sous les pinacles','Les pierres entre les grandes baies tiraient vers le jaune. Le fond du granit est maintenant plus gris. Les ocres subsistent sur les replats et les zones exposées.','AlSepPhoenix',0),
('D1-Oculus','Le pignon sud','Le contour de la pièce qui porte l’oculus recevait un second soleil. Son éclairage est désormais celui du reste du pignon. Les rangs de granit suivent une même horizontale.','AlSepPhoenix',0),
('08-Dentelle','L’escalier de Dentelle','Un fragment flou du relevé masquait la base sculptée du pinacle. La reprise suit les cinq pans du support avec un éperon saillant et un gâble en pierre.','Zairon',0),
('05-Sud','Les trois culées sud','Les deux piles fines et la tour de l’escalier ont été reprises séparément. Observer la continuité de la pierre sous les pointes et les ombres des moulures.','AlSepPhoenix',0),
('07-Chevet','Le chevet','La vue dans l’axe de l’église permet de juger ensemble les pans à l’ombre et ceux qui prennent le soleil. La patine des couronnements reste visible.','Zairon',0),
('09-Ogives','Au ras des ogives','Le granit des appuis, des meneaux et des moulures a été accordé aux piles. La forme des baies, les vitraux et les plombs sont conservés.','Zairon',0),
('01-Arrivee','Le haut de la Grande Rue','À gauche, la dernière assise remplace le long bandeau clair. À droite, trois jardinières traversaient le bois. Le bardage est refait en bardeaux individuels.',1546,1279),
('02-Ruelle','Sous le jardin','À hauteur de la lanterne, la tête du soutènement suit les changements de pente. La transition entre le chemin et le talus est adoucie.',1533,1300),
('03-Coude','Le coude du jardin','Le mur haut se termine par un ressaut de pierre. Le muret bas reprend au-delà du ressaut, avec les hortensias derrière son couronnement.',1552,1339),
('04-Jardin','Les deux volées','Les deux lignes parallèles se rejoignent en une seule couvertine. Les pierres sont distinctes et les joints traversent toute la largeur du couronnement.',1536,1368),
('05-Palier','Le palier des jardins','Le ressaut de la rive est raccordé au pilier. La grille sombre s’inscrit sous les dalles. À droite, le soutènement vient mourir dans le mur haut.',1537,1379),
('06-Chatelet','Vers le Châtelet','La séparation entre les voies haute et basse accompagne les marches. À droite, la main courante reste visible. Au sommet, l’avant-porte encadre la vue vers les tours.',1012,1417),
('S1-Pavage','Les pavés de la rue','Le grain et les nuances de la chaussée changent d’un bloc à l’autre. Une grille en fonte est insérée dans le lit des pavés.',1533,0),
('S2-Jardin','La rive fleurie','Les pierres du muret gardent des joints décalés sous la pente. Les touffes d’hortensias sont enracinées dans le terrain. Leur disposition est interprétée.',1553,0),
('S3-Portillon','Le portillon','Au coude, une marche intermédiaire reprend le ressaut. Les battants restent repliés contre les piles pour laisser le passage libre. La photo les montre fermés.',1556,0),
('S4-Volee','La montée des tours','La lisse suit le mur de droite, avec ses retours cintrés et ses fixations. Cette disposition latérale préserve le trajet de visite. Certaines photos montrent une rampe centrale.',1442,0),
('D2-Porte','L’avant-porte','L’arc surbaissé et la voussure arrière sont calés sur le relevé drone. Les petits murs qui barraient en partie les marches ont été repris. Le passage latéral reste ouvert.',1016,0)]
def lire(p):
    return json.loads(p.read_text())
def donnees(root):
    refs=root/'references'
    catalogue={int(l['id']):l for l in csv.DictReader((refs/'lectures-passage.csv').open())}
    for k,t,leg,ph,i in VUES:
        if isinstance(ph,int):
            r=catalogue[ph]
            source=refs/'photos'/(str(ph)+'.jpg')
            credit=[r['auteur'],r['licence'],r['licence_url'],r['url'],r['repere']]
        else:
            r=SOURCES[ph]
            source=refs/('Chevet.jpg' if ph=='AlSepPhoenix' else 'abbatiale-exterieur-fleche_010.jpg')
            credit=[ph,r['licence'],r['url'],r['source'],r['titre']]
        assert hashlib.sha256(source.read_bytes()).hexdigest()==r['sha256'],source
        assert lire(root/'avant'/(k+'.json'))==lire(root/'apres'/(k+'.json')),k
        info=lire(root/'apres'/(k+'.json'))
        yield dict(k=k,titre=t,leg=leg,source=str(source.relative_to(root)),credit=credit,
                   format=info['taille'],frame=i,temps=('%.3f'%(i/24)).replace('.',','),
                   film='references/V18/ref%d.jpg'%i if i else '')
def coder(p):
    return 'data:image/'+('png' if p.suffix=='.png' else 'jpeg')+';base64,'+base64.b64encode(p.read_bytes()).decode('ascii')
def generer(root):
    vues=list(donnees(root))
    assert {x['k'] for x in vues}==set(lire(ICI/'prises.json'))
    fichiers={}
    for v in vues:
        for role in ('avant','apres'):
            v[role]=role+'/'+v['k']+'.png'
        for k in ('avant','apres','source','film'):
            if v[k]:fichiers[v[k]]=coder(root/v[k])
    page=(ICI/'vision.html').read_text()
    def js(a):return json.dumps(a,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    (root/'Passages.html').write_text(page.replace('__VUES__',js(vues)).replace('__FICHIERS__',js(fichiers)))
if __name__=='__main__':generer(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else DOSSIER)
