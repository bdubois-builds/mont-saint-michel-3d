"""Extraire les mêmes instants du vol de référence et du nouveau film."""
from pathlib import Path
import base64,subprocess as sp,json,sys

reperes=[
(76,'Le reflet','La caméra suit la pointe inversée dans l’eau. La marée reste calme au premier plan.'),
(288,'Le réveil de la baie','La caméra se relève en continu. Le reflet s’estompe ensuite sur 28 images.'),
(473,'La façade ouest','Le virage dégage les terrasses et le relief. La lumière vient du sud-ouest.'),
(600,'Au-dessus des remparts','L’inclinaison accompagne la courbe du vol.'),
(711,'La Merveille','Les baies restent sombres en contre-jour, avec les reflets du ciel sur le verre.'),
(830,'À hauteur de granit','La caméra se dirige vers les trois arches du cloître.'),
(874,'Le vitrage de protection','Le verre reste en place. Une coupe dans l’axe sépare les images 876 et 877.'),
(908,'Le jardin du cloître','La double file de colonnettes s’efface devant le jardin.'),
(957,'Le transept','Les plombs et les verres restent distincts du parement.'),
(1080,'L’archange','Le mouvement contourne la statue au-dessus de la flèche.'),
(1216,'La plongée','Le vol quitte les couvertures de l’abbatiale pour rejoindre le bourg.'),
(1279,'La rue','La caméra longe les façades au-dessus du pavage.'),
(1368,'Les degrés','Le cadre suit les murets et les volées de marches.'),
(1417,'Le Châtelet','La montée précède le passage de la lumière du jour aux lanternes.'),
(1474,'La salle des Gardes','Une lumière chaude accompagne le virage entre les deux voûtes.'),
(1616,'Le Grand Degré','La caméra remonte vers la terrasse de l’ouest.'),
(1712,'Le portail','Les deux portes latérales ont retrouvé leurs panneaux moulurés vert grisé.'),
(1776,'La nef','Le contre-jour vient des vitraux. Les colonnes proches gardent la pénombre du premier plan.'),
(1848,'Les baies du chœur','La lumière est modulée par les obstacles relevés dans cinq baies hautes.'),
(1922,'Les voûtes','La montée du regard découvre les nervures au-dessus du déambulatoire.'),
(1987,'Sous les ogives','Le travelling est tourné dans la salle des Hôtes de la maquette. Le décor intérieur de la V18 diffère.'),
(2062,'Le large','Le soleil descend dans l’axe du triplet et se reflète dans la baie.')]
def extraire(fichier,dest):
    dest.mkdir(exist_ok=True,parents=True)
    select='+'.join(f'eq(n\\,{i})' for i,_,_ in reperes)
    sp.run(['ffmpeg','-loglevel','error','-y','-i',str(fichier),'-an','-vf',f'select={select},scale=1296:-2:flags=lanczos','-vsync','0','-q:v','2','-start_number','0',str(dest/'%02d.jpg')],check=True)
    assert all((dest/f'{j:02d}.jpg').is_file() for j in range(len(reperes)))
def construire(tmp,fichier):
    def pic(p):return 'data:image/jpeg;base64,'+base64.b64encode(p.read_bytes()).decode()
    a=[]
    for j,(i,t,texte) in enumerate(reperes):
        a.append(dict(i=i,nom=t,note=texte,v18=pic(tmp/'v18'/f'{j:02d}.jpg'),v19=pic(tmp/'v19'/f'{j:02d}.jpg')))
    fichier.write_text(Path(__file__).with_name('comparaison.html.in').read_text().replace('/*DONNEES*/',json.dumps(a,ensure_ascii=False)))
if __name__=='__main__':
    chemin=Path(sys.argv[3])
    for src,d in zip(sys.argv[1:3],('v18','v19')):
        if src!='-':extraire(Path(src),chemin/d)
    if len(sys.argv)>4:construire(chemin,Path(sys.argv[4]))
