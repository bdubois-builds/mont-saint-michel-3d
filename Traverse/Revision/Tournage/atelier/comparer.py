"""Comparateur autonome des épreuves Cycles, sans rééchantillonnage des fichiers."""
from pathlib import Path
import json,base64
D=Path(__file__).resolve().parents[1]
GROUPES=['Détails','Vol sacré','Sous le chœur','La Traversée','Montée · V18']
TEXTES={
'Palier':('Le palier du Grand Degré','À côté du retour du mur, vérifier les deux assises en pierre et le passage au droit de la corbeille.'),
'Appui':('Pose des dalles','Les dalles suivent la pente. La hauteur côté chemin varie de 45,7 à 49,4 cm sur le relief de base.'),
'cadre':('Le cadre de la boutique','Témoin isolé en studio. Le filet imprimé sur le chanfrein cède la place au matériau du cadre.'),
'TR-0840':('Le triforium','La lumière directe du verre a été réduite. Les plombs et les variations de teinte restent visibles en contre-jour.'),
'VM01':'L’orbite se ferme dans l’axe du zoom. Le mouvement ralentit à la fin du tour.',
'VM02':'Le reflet sur la baie doit conserver du détail pendant la descente vers les remparts.',
'VM03':'La remontée progressive de l’exposition aide à lire les pierres et les boiseries dans le passage sombre.',
'VM04':'La focale et l’axe rejoignent ceux de la rue. À l’intérieur, surveiller les reflets des cuivres et la flamme.',
'VM05':'Le blanc des faïences reste distinct des lampes. La lumière remonte en rejoignant la Grande Rue.',
'VM06':'La lumière du seuil accompagne le passage entre la pierre du parvis et la nef.',
'VM07':'L’élévation commence sur le mouvement de la nef. Les baies restent lumineuses devant les arcs.',
'SC01':'Garder la séparation des plans entre la baie, la silhouette du Mont et le ciel.',
'SC02':'Le déplacement commence au ras des pavés et se relève vers les façades à l’ombre.',
'SC03':'Vérifier la patine au pied du pont, le joint des marches et la voussure au-dessus du passage.',
'SC04':'Les vantaux sombres encadrent la perspective de la nef.',
'SC05':'Suivre la transition du pavement aux baies du chœur.',
'SC06':'Le jour de la crypte a été atténué en vue directe et en reflet. La lumière indirecte est conservée.'}
TR=['Depuis la baie','Le parvis','La façade ouest','Le seuil','Les bancs','La croisée','Vers le sanctuaire','Le triforium','Le transept','Demi-tour','Le retour','La porte ouest','La terrasse','Le parapet','Retour à la baie']
V18=['Haut de la Grande Rue','Sous le jardin','Le coude du muret','Les deux volées','Le palier','Vers le Châtelet']
def uri(p):
    return 'data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode()
def vues():
    filtres=['VM03-580','VM04-769','VM05-949','VM05-1030','Palier','Appui','TR-0840','cadre']
    for groupe,cles in enumerate([filtres,*[sorted(f.stem for f in (D/'avant').glob(k+'*.png'))for k in ('VM','SC','TR','V18')]]):
        for i,cle in enumerate(cles):
            if cle=='cadre':
                f=D/'details/cadre-avant.png'
                g=D/'details/cadre-apres.png'
                meta='640 × 430  ·  8 échantillons'
            else:
                prefixe='details-' if not groupe else ''
                f=D/(prefixe+'avant')/(cle+'.png')
                g=D/(prefixe+'apres')/(cle+'.png')
                p,q=[json.loads(t.with_suffix('.json').read_text())for t in [f,g]]
                meta=' × '.join(str(t)for t in p['taille'])+f"  ·  {p['echantillons']} éch.  ·  {p['expo']:+.2f} → {q['expo']:+.2f} IL"
                if 'image' in p:meta+=f"  ·  Image {p['image']}"
                meta=meta.replace('.',',').replace('éch,','éch.')
            if groupe==3:
                titre=TR[i];leg='Plan-séquence à 20 images par seconde. La caméra, la focale et la courbe d’exposition restent celles du projet.'
            elif groupe==4:
                titre=V18[i];leg='Cadrage reconstitué d’après la vidéo V18. La marée et le ciel sont ceux de la scène de contrôle.'
            elif cle in TEXTES:titre,leg=TEXTES[cle]
            else:
                titre=p['photo'].split(' • ')[-1]
                leg=TEXTES[cle[:4]]
            yield dict(k=cle,g=groupe,t=titre,l=leg,m=meta,a=uri(f),b=uri(g))
if __name__=='__main__':
    x=list(vues())
    assert len(x)==68
    texte=(D/'atelier/vision.html').read_text().replace('DONNEES_ICI',json.dumps(x,ensure_ascii=False)).replace('GROUPES_ICI',json.dumps(GROUPES,ensure_ascii=False))
    (D/'Comparer.html').write_text(texte)
