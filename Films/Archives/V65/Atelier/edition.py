"""Édition V65. Depuis la racine de la livraison, lancer python3 Atelier/edition.py.

Prérequis : ReportLab, Pillow, polices Liberation Sans et Serif ou Noto.
Le comparateur est autonome. Les originaux restent intacts dans Avant et Photos.
Les fiches de Controle/notes.json peuvent inclure eye (caméra en mètres) et
coupe (pourcentage d’image initiale). La clé couverture indique la vue à la une.
"""
from base64 import b64encode
from pathlib import Path
import json
import math
import re

from io import BytesIO
from PIL import Image
from reportlab import rl_config
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

PAPIER = '#faf8ef'
ENCRE = '#153e35'
PIN = '#226b58'
GRIS = '#50655e'
CRAIE = '#c7d0c3'
ROUILLE = '#a24124'
OR = '#f4bb85'
SERIF, ITAL, SANS, GRAS = 'Livre', 'Italique', 'Texte', 'Gras'
W, H = 1260, 814
AVANT, APRES = 'Avant', 'Photos'
CHAMPS = (('constat','État initial'), ('reprise','Intervention'), ('limite','Points de vigilance'))
COPYRIGHT = 'Axes adaptés du projet  ·  © contributeurs OpenStreetMap, ODbL 1.0'
DROITS = 'https://www.openstreetmap.org/copyright'
rl_config.useA85 = False
URL = 'https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/V65/'
MILLION = 1_000_000
TAILLES = {(3840,2160):'3 840 × 2 160', (1920,1080):'1 920 × 1 080'}


def lire(nom):
    return json.loads(Path(nom).read_text(encoding='utf-8-sig'))


def photo(z, dossier):
    return Path(dossier)/(z['id']+'.jpg')


def charger():
    notes = lire('Controle/notes.json')
    zones = notes['zones']
    table=Path('Atelier/cadrages.json')
    yeux={q['id']:q['eye'] for q in lire(table) if 'eye' in q} if table.exists() else {}
    codes = {z['id'] for z in zones}
    if not zones or len(zones)!=len(codes) or codes.intersection({'titre','plan','bilan'}):
        raise ValueError('Vérifier les identifiants de vue')
    if notes.get('couverture',zones[0]['id']) not in codes:
        raise ValueError('Vue de couverture inconnue')
    for z in zones:
        if z['id'] in yeux:
            z.setdefault('eye',yeux[z['id']])
        if not re.fullmatch(r'[A-Za-z0-9_-]+', z['id']):
            raise ValueError('Identifiant de vue invalide')
        for k in ['titre','plan','temps']+[k for k,_ in CHAMPS]:
            if not str(z[k]).strip():
                raise ValueError((z['id'],k))
        if not 0 <= z.get('coupe',50) <= 100:
            raise ValueError('Position de curseur invalide')
        tailles = []
        for dossier in (AVANT,APRES):
            chemin = photo(z,dossier)
            with Image.open(chemin) as im:
                if im.format!='JPEG' or im.size not in TAILLES:
                    raise ValueError(f'JPEG 4K UHD ou Full HD attendu pour {chemin}')
                tailles.append(im.size)
                im.verify()
        if tailles[0] != tailles[1]:
            raise ValueError(f'Veiller à la résolution commune des deux images {z["id"]}')
        z['format'] = TAILLES[tailles[0]]
    if not isinstance(notes['bilan'],list) or not notes['bilan']:
        raise ValueError('Bilan manquant')
    return notes


def jpeg(chemin,largeur_max,qualite):
    """Version incorporée aux éditions. Le JPEG original reste intact sur disque."""
    with Image.open(chemin) as im:
        im.draft('RGB',(largeur_max,9*largeur_max//16))
        im.thumbnail((largeur_max,9*largeur_max//16),Image.Resampling.LANCZOS)
        buf = BytesIO()
        im.convert('RGB').save(buf,format='JPEG',quality=qualite,subsampling=0)
        return buf.getvalue()


def tirages(zones,plafond):
    """Respecter le budget de l’édition, en donnant priorité aux sources inchangées."""
    chemins = [photo(z,d) for z in zones for d in (AVANT, APRES)]
    if sum(c.stat().st_size for c in chemins)<=plafond:
        return {}
    for dim,q in [(2560,94),(2560,87),(1920,89),(1920,79),(1440,78)]:
        copies = {}
        for c in chemins:
            data = jpeg(c,dim,q)
            if len(data)<c.stat().st_size:
                copies[c] = data
        if sum(len(copies[c]) if c in copies else c.stat().st_size for c in chemins)<=plafond:
            return copies
    raise ValueError('Budget de poids dépassé')


def etiquettes(vues):
    """Écarter les numéros des caméras voisines. Les points restent géoréférencés."""
    places = []
    for j,(x,y) in enumerate(vues):
        candidats=[]
        for rayon in (0,30,40,52,70,90,120):
            for i in range(16 if rayon else 1):
                u = round(x+rayon*math.cos(i*math.pi/8),1)
                v = round(y+rayon*math.sin(i*math.pi/8),1)
                if not (17<u<543 and 17<v<435):
                    continue
                if u<61 and v<95 or u<115 and v>380:
                    continue
                if any(math.dist((u,v),a)<38 for a in places):
                    continue
                d = min((math.dist((u,v),a) for k,a in enumerate(vues) if k!=j),default=100)
                score = rayon+max(26-d,0)*5
                candidats.append((score,u,v))
        _,u,v=min(candidats)
        places.append([u,v])
    return places


def carte(zones):
    """Projection orthogonale du réseau, nord en haut, à la même échelle en X et Y."""
    fichier=Path('Controle/reseau-apres.json')
    if not fichier.exists() or not all(z.get('eye') for z in zones):
        return None
    routes=lire(fichier)['voies']
    xyz=[q for r in routes for q in r['xyz']]+[z['eye'] for z in zones]
    xx,yy=zip(*[p[:2] for p in xyz])
    cx,cy=(min(xx)+max(xx))/2,(min(yy)+max(yy))/2
    k=min(465/max(1,max(xx)-min(xx)),335/max(1,max(yy)-min(yy)))

    def proj(p):
        return [round(280+(p[0]-cx)*k,1),round(220-(p[1]-cy)*k,1)]

    def trait(pts):
        courbe=[proj(pts[0])]
        for q in pts[1:-1]:
            pt=proj(q)
            if math.dist(courbe[-1],pt)>.6:
                courbe.append(pt)
        return courbe+[proj(pts[-1])]

    vues=[proj(z['eye']) for z in zones]
    return {'traits':[trait(r['xyz']) for r in routes if len(r['xyz'])>=2],
            'yeux':vues,'numeros':etiquettes(vues),'echelle':k}


def polices():
    for nom,famille,style in [(SERIF,'Serif','Regular'),(ITAL,'Serif','Italic'),
                              (SANS,'Sans','Regular'),(GRAS,'Sans','Bold')]:
        noms = [f'Liberation{famille}-{style}.ttf',f'Noto{famille}-{style}.ttf']
        racines = [Path('/usr/share/fonts'), Path('/Library/Fonts'), Path('Polices')]
        chemin = next((p for f in noms for r in racines for p in r.rglob(f)),None)
        if chemin is None:
            raise FileNotFoundError('Installer Liberation Sans et Liberation Serif')
        pdfmetrics.registerFont(TTFont(nom,str(chemin)))


def largeur(s, f, z):
    return pdfmetrics.stringWidth(str(s),f,z)


def lignes(s, w, f, z):
    res = []
    for mot in str(s).split():
        if res and largeur(res[-1]+' '+mot,f,z)<=w:
            res[-1] += ' '+mot
        else:
            res.append(mot)
    return res


class Carnet:
    def __init__(self, notes, plan):
        self.zones, self.bilan, self.carte = notes['zones'], notes['bilan'], plan
        self.n = len(self.zones)
        self.couverture_id=notes.get('couverture',self.zones[0]['id'])
        copies=tirages(self.zones,57*MILLION)
        self.images={c:ImageReader(BytesIO(data)) for c,data in copies.items()}
        self.c = Canvas('Carnet.pdf', pagesize=(W,H),pageCompression=1,lang='fr-FR')
        self.c.setTitle('Mont-Saint-Michel • Marches et murets')
        self.c.setAuthor('Mont-Saint-Michel 3D')
        self.c.setCreator('Atelier de restitution • V65')
        self.c.setSubject('Relevé des cheminements et des raccords du village')
        self.c.setViewerPreference('DisplayDocTitle','true')

    def texte(self,x,y,s,z=16,f=SANS,c=ENCRE,align='g',maxi=0):
        s = str(s)
        if maxi:
            z = min(z,z*maxi/max(.01,largeur(s,f,z)))
        self.c.setFont(f,z)
        self.c.setFillColor(HexColor(c))
        {'g':self.c.drawString,'d':self.c.drawRightString,'c':self.c.drawCentredString}[align](x,H-y,s)

    def para(self,x,y,s,w,z,f=SANS,col=GRIS,pas=0):
        for ligne in lignes(s,w,f,z):
            self.texte(x,y,ligne,z,f,col,maxi=w)
            y += pas or z*1.34
        return y

    def rect(self,x,y,w,h,c):
        self.c.setFillColor(HexColor(c))
        self.c.rect(x,H-y-h,w,h,stroke=0,fill=1)

    def trait(self,pts,c=CRAIE,e=1):
        a = self.c.beginPath()
        a.moveTo(pts[0][0],H-pts[0][1])
        for x,y in pts[1:]:
            a.lineTo(x,H-y)
        self.c.setLineWidth(e)
        self.c.setStrokeColor(HexColor(c))
        self.c.drawPath(a)

    def disque(self,x,y,r,c):
        self.c.setFillColor(HexColor(c))
        self.c.circle(x,H-y,r,stroke=0,fill=1)

    def lien(self,nom,x,y,w,h):
        self.c.linkRect('',nom,(x,H-y-h,x+w,H-y),relative=0,thickness=0)

    def image(self,z,dossier,x,y,w,h,centre=.5):
        """Recadrage de présentation par masque vectoriel. Le JPEG source reste intact."""
        self.c.saveState()
        clip = self.c.beginPath()
        clip.rect(x,H-y-h,w,h)
        self.c.clipPath(clip,stroke=0)
        iw,ih = max(w,h*16/9),max(h,w*9/16)
        chemin=photo(z,dossier)
        self.c.drawImage(self.images.get(chemin,str(chemin)),x+(w-iw)*centre,H-y-h+(h-ih)*.5,iw,ih)
        self.c.restoreState()

    def page(self,nom,titre,section=''):
        self.c.bookmarkPage(nom)
        self.c.addOutlineEntry(titre,nom)
        self.rect(0,0,W,H,PAPIER)
        if not section:
            return
        n = self.c.getPageNumber()
        self.texte(48,37,'MONT-SAINT-MICHEL     /     CARNET DE RESTITUTION',13,GRAS)
        self.lien('titre',48,10,400,34)
        self.texte(W-48,37,section.upper(),13,GRAS,ROUILLE,'d')
        self.trait([(48,55),(W-48,55)])
        self.texte(48,111,titre,42,SERIF,maxi=980)
        self.trait([(48,754),(W-48,754)])
        for x,texte,lien in ((48,'Sommaire','plan'),(153,'Bilan','bilan'),(229,'Mesures','trajet')):
            self.texte(x,787,texte,15,GRAS,PIN)
            self.lien(lien,x,763,74,34)
        for i,z in enumerate(self.zones):
            x = W/2+55*(i-(self.n-1)/2)
            if z['id']==nom:
                self.disque(x,781,17,ENCRE)
            self.texte(x,786,f'{i+1:02}',14,GRAS,PAPIER if z['id']==nom else PIN,'c')
            self.lien(z['id'],x-21,760,42,42)
        self.texte(W-48,787,f'RESTITUTION  V65          /          {n:02}   —   {self.n+5:02}',13,GRAS,GRIS,'d')

    def couverture(self):
        self.page('titre','Marches et murets')
        self.rect(0,0,558,H,ENCRE)
        photo = next(z for z in self.zones if z['id']==self.couverture_id)
        self.image(photo,APRES,558,0,W-558,H)
        self.lien(photo['id'],558,0,W-558,H)
        self.texte(50,58,'RESTITUTION   3D       /       V65',15,GRAS,OR)
        self.trait([(50,81),(504,81)],'#568072')
        self.texte(50,256,'Mont-Saint-Michel',47,SERIF,PAPIER,maxi=458)
        self.texte(47,337,'Marches',83,ITAL,PAPIER,maxi=458)
        self.texte(47,412,'et murets',83,ITAL,PAPIER)
        self.para(50,493,'Le long des rues et des escaliers du Mont, chaque paire de vues montre le même lieu depuis la même position dans la maquette.',435,22,SANS,PAPIER,30)
        self.trait([(50,667),(504,667)],'#568072')
        self.texte(50,711,'Sommaire des vues    ›',19,GRAS,OR)
        self.lien('plan',50,675,370,61)
        self.texte(50,778,f'BLENDER  CYCLES       /       {self.n}  CADRAGES',13,GRAS,PAPIER)
        self.c.showPage()

    def sommaire(self):
        self.page('plan','Les points de vue sur le Mont','Repérage')
        if self.carte:
            self.rect(48,153,560,452,'#eaf0e5')
            self.c.setLineJoin(1)
            self.c.setLineCap(1)
            for points in self.carte['traits']:
                self.trait([(48+x,153+y) for x,y in points], PIN, 1.35)
            for (x,y),(u,v) in zip(self.carte['yeux'],self.carte['numeros']):
                self.trait([(48+x,153+y),(48+u,153+v)],ROUILLE,1.5)
                self.disque(48+x,153+y,3.7,ROUILLE)
            for i,((x,y),z) in enumerate(zip(self.carte['numeros'],self.zones),1):
                x,y = x+48,y+153
                self.disque(x,y,15.5,PAPIER)
                self.disque(x,y,13,ROUILLE)
                self.texte(x,y+4.5,i,14,GRAS,PAPIER,'c')
                self.lien(z['id'],x-17,y-17,34,34)
            self.texte(81,187,'N',12,GRAS,ENCRE,'c')
            self.trait([(75,207),(81,194),(87,207)],ENCRE,2)
            self.trait([(81,194),(81,223)],ENCRE,2)
            d = 25*self.carte['echelle']
            self.trait([(71,571),(71,578),(71+d,578),(71+d,571)],ENCRE,1.2)
            self.texte(71,566,'25 m',13,GRAS)
            self.texte(48,628,COPYRIGHT,12,SANS,GRIS)
            self.c.linkURL(DROITS,(48,H-636,535,H-607),relative=0)
        else:
            self.image(self.zones[0], APRES,48,153,560,452)
            self.lien(self.zones[0]['id'],48,153,560,452)
        aide='Chaque repère situe une caméra. Cliquez sur son numéro pour comparer les deux versions de la maquette.' if self.carte else 'Cliquez sur le nom du lieu pour comparer les deux versions de la maquette.'
        self.para(48,662,aide,555,16.5,SANS,GRIS,23)
        pas=579/self.n
        h=min(88,pas-15)
        w=h*16/9
        for i,z in enumerate(self.zones):
            y=153+i*pas
            self.trait([(645,y),(W-48,y)])
            self.texte(646,y+pas/2+6,f'{i+1:02}',23,SERIF,ROUILLE)
            self.image(z,APRES,694,y+(pas-h)/2,w,h)
            self.texte(713+w,y+pas/2-3,z['titre'],23,SERIF,maxi=492-w)
            self.texte(713+w,y+pas/2+22,f"{z['id']}    /    {z['plan']}     ·     {z['temps']}",14,GRAS,PIN,maxi=492-w)
            self.lien(z['id'],640,y,W-688,pas)
        self.c.showPage()

    def fiche(self,n,z):
        self.page(z['id'],z['titre'],f"Vue   {n:02} / {self.n:02}      ·      {z['id']}       /       {z['format']}")
        self.texte(W-48,106,f"{z['plan']}   /   {z['temps']}",16,GRAS,GRIS,'d',175)
        for x,dossier,t,c in [(48,AVANT,'AVANT     /     V64',ROUILLE),(640,APRES,'APRÈS     /     V65',PIN)]:
            self.texte(x,157,t,14,GRAS,c)
            self.image(z,dossier,x,172,572,321.75)
        self.trait([(48,522),(W-48,522)])
        # Les colonnes s’élargissent au besoin pour les descriptions de reprise.
        longueurs = [len(z[k]) for k,_ in CHAMPS]
        poids = [max(n,80)**.65 for n in longueurs]
        largeurs = [195+511*v/sum(poids) for v in poids]
        x = 48
        for (k,t),w in zip(CHAMPS,largeurs):
            self.texte(x,567,t,25,SERIF,PIN if k=='reprise' else ENCRE,maxi=w)
            nombre = 18.
            while nombre>10 and len(lignes(z[k],w,SANS,nombre))*nombre*1.29>150:
                nombre -= .25
            fin = self.para(x,602,z[k],w,nombre,SANS,GRIS,nombre*1.29)
            if fin>762:
                raise ValueError('Raccourcir la note '+z['id']+' '+k)
            x += w+34
        self.c.showPage()

    def bilan_page(self):
        self.page('bilan','Bilan des reprises','Contrôles et limites')
        self.rect(48,155,371,555,ENCRE)
        pas=560/self.n
        for i,z in enumerate(self.zones):
            self.image(z,APRES,48,155+i*pas,371,pas-5)
            self.lien(z['id'],48,155+i*pas,371,pas-5)
        x = 463
        for z in range(21,10,-1):
            blocs = [len(lignes(s,695,SANS,z))*z*1.23 for s in self.bilan]
            if sum(blocs)+len(blocs)*21<=458:
                break
        if sum(blocs)+len(blocs)*21>458:
            raise ValueError('Raccourcir le bilan pour la dernière page')
        y = 155
        marge = min(50,(463-sum(blocs))/len(blocs))
        for i,s in enumerate(self.bilan,1):
            self.trait([(x,y),(W-48,y)])
            self.texte(x,y+z+10,f'{i:02}',z-1,GRAS,ROUILLE)
            self.para(x+50,y+z+10,s,695,z,SANS,ENCRE,z*1.23)
            y += blocs[i-1]+marge
        self.trait([(x,638),(W-48,638)])
        self.para(x,674,'Les images de ce carnet sont des rendus du modèle 3D. Les comparer permet d’évaluer les modifications apportées à la maquette. Leur fidélité au site reste à confronter aux photographies et aux relevés de terrain.',740,16,SANS,GRIS,22)
        self.c.showPage()

    def publier(self):
        self.couverture()
        self.sommaire()
        for n,z in enumerate(self.zones,1):
            self.fiche(n,z)
        import planches
        planches.ajouter(self)
        self.bilan_page()
        self.c.save()
        if Path("Carnet.pdf").stat().st_size >= 60*MILLION:
            raise ValueError("Carnet trop volumineux")

WEB = r'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light">
<title>Mont-Saint-Michel · Marches et murets</title>
<style>
:root{--ink:#153e35;--soft:#50655e;--green:#226b58;--line:#c7d0c3;--paper:#faf8ef;--card:#fffef9;--rust:#a24124;--warm:#f4bb85;--shade:#e8eee4;--serif:"Iowan Old Style","Palatino Linotype",Palatino,"Liberation Serif",Georgia,serif}
*{box-sizing:border-box}
[hidden]{display:none!important}
body{background:var(--paper);color:var(--ink);max-width:1700px;margin:auto;font:15px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif;font-variant-numeric:tabular-nums;padding:0 clamp(15px,4vw,72px) 48px}
h1,h2,h3,p,figure,ul,ol{margin:0}
h1,h2,h3{font-family:var(--serif);font-weight:normal;line-height:1.06;letter-spacing:-.025em;text-wrap:balance}
h1{font-size:clamp(27px,3vw,44px)}
h2{font-size:clamp(29px,2.6vw,43px)}
h3{font-size:clamp(23px,1.7vw,29px)}
button,a{cursor:pointer;color:inherit;font:inherit;touch-action:manipulation}
button{border:none;background:none;text-align:left;padding:0}
button:focus-visible,a:focus-visible,summary:focus-visible{outline:3px solid #d68a55;outline-offset:3px}
a{color:var(--green);text-decoration-thickness:1px;text-underline-offset:.22em}
button:hover,a:hover,summary:hover{color:var(--rust)}
button:disabled{opacity:.4;cursor:default}
svg{display:block}
.ic{width:20px;height:20px;stroke:currentColor;fill:none;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round;flex:none}
.row,header,nav,button,.lead,.control,.bar{display:flex;align-items:center;gap:12px}
header,.lead,.control,.bar{justify-content:space-between}
header{padding:18px 0;border-bottom:1px solid var(--line)}
#mont{width:94px;height:auto;margin-right:4px;flex:none}
.kicker,small{display:block;font-size:11px;font-weight:600;letter-spacing:.14em;color:var(--rust);text-transform:uppercase}
.kicker{margin-bottom:4px}
header .right{font-size:13px;flex:none}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:39px;font-size:13px;font-weight:600;text-decoration:none;gap:8px;border:1px solid var(--line);border-radius:5px;background:var(--card);padding:8px 13px;color:var(--ink)}
.btn:hover:not(:disabled){background:var(--shade);color:var(--ink)}
.lead{margin:23px 0 16px;align-items:flex-end}
.loc{margin-bottom:1px;color:var(--soft);font-size:13px;flex:none}
.square{padding:0;min-width:39px}
.group{gap:5px}
#mainView{display:grid;grid-template-columns:minmax(0,2.55fr) minmax(280px,1fr);gap:clamp(18px,2.1vw,44px);align-items:start}
section{min-width:0}
#viewer{background:var(--ink);border-radius:7px;overflow:hidden;min-width:0}
#viewport{aspect-ratio:16/9;overflow:hidden;position:relative;--cut:50%;--shift:translate(0px,0px) scale(1);user-select:none;touch-action:pan-y;cursor:ew-resize;isolation:isolate}
#viewport.zoom{touch-action:none;cursor:grab}
#viewport.pan{cursor:grabbing}
#viewport>div,#viewport img,#slider{position:absolute;inset:0;width:100%;height:100%}
#viewport img{display:block;pointer-events:none;transform:var(--shift);transform-origin:center}
#v64{clip-path:inset(0 calc(100% - var(--cut)) 0 0)}
#viewport .mark{position:absolute;top:15px;padding:5px 10px;background:#122921d9;border-radius:3px;color:white;font-size:12px;font-weight:600;pointer-events:none}
#a{left:14px}#b{right:14px}
#slider{appearance:none;-webkit-appearance:none;opacity:0;cursor:ew-resize;margin:0;touch-action:pan-y}
#slider::-webkit-slider-thumb{-webkit-appearance:none;width:1px;height:1px}
#slider::-moz-range-thumb{width:1px;height:1px;border:none}
.zoom #slider{pointer-events:none}
#handle{display:flex;position:absolute;top:0;bottom:0;left:var(--cut);width:2px;transform:translateX(-1px);background:var(--card);justify-content:center;align-items:center;box-shadow:0 0 6px #0009;pointer-events:none}
#handle svg{color:white;background:#143c35e6;border:2px solid white;flex:none;width:43px;height:43px;padding:7px;border-radius:50%;box-shadow:0 2px 12px #0006}
#slider:focus-visible + #handle svg{outline:4px solid #f6af6c}
#slider:focus-visible + #handle,#viewport:hover #handle{opacity:1}
.control{min-height:54px;padding:7px 12px;color:white;gap:8px}
.control button{border-radius:4px;justify-content:center;min-width:35px;min-height:35px;font-size:13px;color:white}
.control button:hover:not(:disabled){background:#ffffff1f;color:var(--warm)}
.control button:focus-visible{outline-color:var(--warm)}
.control .mode{padding:0 12px}
.control .mode[aria-pressed=true]{background:var(--paper);color:var(--ink);font-weight:600}
#reset{min-width:50px;font-variant-numeric:tabular-nums}
#full{padding:0 8px;gap:6px}
#legend{font-size:13px;color:var(--soft);margin:12px 0 0;gap:9px}
#legend .ic{color:var(--green);width:18px}
#rail{display:grid;grid-template-columns:repeat(var(--cols,5),minmax(0,1fr));gap:13px;margin-top:20px}
#rail button{display:block;position:relative;align-self:start}
#rail img{display:block;width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:4px}
#rail span{display:block;font-size:13px;line-height:1.3;padding-top:8px}
#rail b{position:absolute;top:6px;left:6px;background:#122921d9;color:white;padding:2px 7px;font-size:11px;border-radius:3px}
#rail [aria-current=true] img{outline:3px solid var(--green);outline-offset:2px}
#rail [aria-current=true] b{background:var(--green)}
#rail [aria-current=true] span{font-weight:bold;color:var(--green)}
#notes{border-top:2px solid var(--ink)}
article{border-bottom:1px solid var(--line);padding:clamp(12px,1.3vw,24px) 0}
article p{color:var(--soft);margin-top:8px;font-size:clamp(14px,1vw,16px)}
article:nth-of-type(2) h3{color:var(--green)}
.tools{padding-top:17px}
.tools .row{margin:8px 0;gap:8px;flex-wrap:wrap}
.tools small{font-size:10px}
.tools p{font-size:12px;color:var(--soft)}
footer{padding:18px 0 0;margin-top:30px;border-top:1px solid var(--line);font-size:13px;color:var(--soft)}
footer p{margin-top:7px}
dialog{max-width:min(700px,94vw);width:100%;max-height:90dvh;border:none;border-radius:7px;background:var(--paper);padding:clamp(19px,3vw,38px);color:var(--ink)}
dialog::backdrop{background:#102d29b5}
dialog .bar{padding-bottom:15px}
dialog h2{font-size:31px}
dialog ol{padding:0;list-style:none;counter-reset:point}
dialog li{padding:15px 0 15px 40px;border-top:1px solid var(--line);position:relative;font-size:15px}
dialog li:before{counter-increment:point;content:counter(point,decimal-leading-zero);font-weight:bold;color:var(--rust);position:absolute;left:0}
dialog p{font-size:13px;color:var(--soft);margin-top:10px}
body.cinema{overflow:hidden}
.cinema #viewer{position:fixed;inset:0;z-index:30;border-radius:0;background:#102921;display:flex;flex-direction:column;align-items:center;justify-content:center}
.cinema #viewport,.cinema .control{width:min(100vw,calc((100vh - 58px)*16/9));width:min(100vw,calc((100dvh - 58px)*16/9))}
.cinema .control{width:min(100%,max(355px,calc((100dvh - 58px)*16/9)))}
.cinema #screenClose{display:flex;position:absolute;top:10px;right:10px;background:#102921df;color:white;border-color:transparent}
@media(max-width:1080px){
 #mont{width:74px}.right>span,#expand{display:none}
 .control .mode{padding:0 9px}
 .lead{margin-top:18px}
}
@media(max-width:880px){
 body{padding-inline:clamp(13px,3.8vw,30px)}
 #mainView{grid-template-columns:100%;gap:26px}
 #notes{display:grid;grid-template-columns:repeat(3,1fr);gap:13px}
 .tools{grid-column:1/-1;padding-top:4px}
 #rail{gap:10px}
}
@media(max-width:620px){
 #mont{width:52px;margin:0}
 header{padding:13px 0;gap:6px}
 header .row{gap:9px}
 header h1{font-size:23px}
 .kicker,small{letter-spacing:.09em;font-size:10px}
 header .kicker{font-size:9px}
 .lead{margin:16px 0 12px;gap:6px;position:relative;align-items:center}
 .lead h2{font-size:25px}
 .loc{gap:5px}
 #metadata{display:none}
 #counter:before{content:attr(data-number) "  ·  "}
 #viewport .mark{top:9px;font-size:10px;padding:4px 7px}
 #a{left:9px}#b{right:9px}
 .control,.control .row{gap:2px}
 .control{padding:5px;min-height:45px}
 .control button{min-width:29px;min-height:35px;font-size:12px}
 .control .mode{padding:0 6px}
 #reset{min-width:38px}
 #full{padding:0 4px}
 #notes{display:block}
 #rail{margin-top:12px;gap:7px}
 #rail b{top:4px;left:4px;font-size:10px;padding:1px 4px}
 #rail span{display:none}
 #rail img{aspect-ratio:1.44}
 #legend{font-size:12px;margin-top:8px}
 article{padding:15px 0}
 .tools{padding-top:20px}
 .square{min-width:34px;min-height:35px}
 #mainView{gap:18px}
 #modalButton,#planButton{padding:0 8px;min-height:35px}
 .right{gap:5px}
 #rail{grid-template-columns:repeat(var(--colsMobile,4),minmax(0,1fr))}
}
@media(max-width:370px){
 #mont{display:none}header h1{font-size:20px}
 .control .mode{padding:0 4px}
 .control button{min-width:25px;font-size:11px}
}
#locator{padding:clamp(15px,2.4vw,30px);width:min(680px,95vw)}
#locate{position:relative;aspect-ratio:560/452;background:var(--shade);border-radius:4px}
#locate svg{width:100%;height:100%;position:absolute;inset:0}
#locate button{position:absolute;transform:translate(-50%,-50%);width:6.3%;aspect-ratio:1;
 justify-content:center;color:white;background:var(--rust);border-radius:50%;font-size:clamp(12px,3vw,15px);font-weight:bold;box-shadow:0 0 0 2px var(--paper)}
#locate button[aria-current=true],#locate button:hover{background:var(--ink)}
#locationList{display:grid;grid-template-columns:1fr 1fr;gap:6px 15px;margin:14px 0}
#locationList button{font-size:14px;gap:9px;line-height:1.18;min-height:34px;border-bottom:1px solid var(--line);padding-bottom:5px}
#locationList b{color:var(--rust)}
#locationList [aria-current=true]{font-weight:700}
#stepper{display:none}
.cinema #stepper{display:flex;align-items:center;justify-content:center;gap:15px;position:absolute;top:10px;left:10px;background:#102921e6;color:white;padding:5px 9px;border-radius:4px;font-size:14px;max-width:calc(100% - 72px)}
.cinema #stepper button{min-width:30px;min-height:31px;justify-content:center;color:white}
#bigName{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
@media(max-height:610px){.cinema #stepper{top:6px;left:6px}.cinema #screenClose{top:6px;right:6px}.cinema #viewport .mark{top:55px}}
@media(max-width:380px){#locationList{grid-template-columns:1fr}}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important}}
</style>
</head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true" xmlns="http://www.w3.org/2000/svg">
 <symbol id="arr" viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></symbol>
 <symbol id="down" viewBox="0 0 24 24"><path d="M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5"/></symbol>
 <symbol id="close" viewBox="0 0 24 24"><path d="M5 5l14 14M5 19 19 5"/></symbol>
</svg>
<header>
  <div class="row">
    <svg id="mont" viewBox="0 0 115 72" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.25" stroke-linecap="round" stroke-linejoin="round">
      <path d="M1 61h112M5 58l9-4v-4l6-5 5 3 2-5 5-1 4-10 4-1 2-8 3-1v-3l4 5 4-3 1-7 3-14 3 14 2 1v7l4-4 4 5v3l4 1v-6l4 10 6 3 2 6 4 2 4 7 7 1 3 6 7 2M21 63h48m6 0h18M9 67h31m3 0h9m7 0h40m-37 3h14"/>
      <path d="m16 59 6-5 5 1 2-5 8-3v-9l4-5 7-3v-5h4l3-5h5l2 8h7l5 4v7l8 1 4 5M54 20l3-6 3 6M48 34h21m-20 2v6m5-6v6m5-6v6m5-6v6m5-6v6m-30 6 3-8 4 5 25 1 3 3 5-3 10 3 5 6M29 59l3-5h8l4-4 4 2 5-4 6 4 5-2 3 2 8-1 8 4h4l4 4m-43-2h25m-9-5v5m-23-1h4m42 1h5"/>
    </svg>
    <div><div class="kicker">Mont-Saint-Michel &nbsp; / &nbsp; V65</div><h1>Marches et murets</h1></div>
  </div>
  <div class="row right"><span id="counts"></span><button class="btn" id="planButton" aria-haspopup="dialog" hidden>Plan</button><button class="btn" id="modalButton" aria-haspopup="dialog">Bilan</button></div>
</header>
<main>
  <div class="lead">
    <div aria-live="polite" aria-atomic="true"><div class="kicker" id="counter"></div><h2 id="title"></h2></div>
    <div class="row loc">
      <span id="metadata"></span>
      <div class="row group">
      <button class="btn square" id="prev" aria-label="Vue précédente" title="Vue précédente"><svg aria-hidden="true" style="transform:rotate(180deg)" class="ic"><use href="#arr"/></svg></button>
      <button class="btn square" id="next" aria-label="Vue suivante" title="Vue suivante"><svg aria-hidden="true" class="ic"><use href="#arr"/></svg></button>
      </div>
    </div>
  </div>
  <div id="mainView">
    <section aria-label="Comparer les rendus">
      <figure id="viewer">
        <div id="viewport">
          <div><img id="after" alt="" draggable="false"></div>
          <div id="v64"><img id="before" alt="" draggable="false"></div>
          <span id="a" class="mark">Avant · V64</span><span id="b" class="mark">Après · V65</span>
          <input id="slider" aria-label="Part de la vue initiale visible à gauche" type="range" min="0" max="100" step="0.1" value="50">
          <span id="handle"><svg aria-hidden="true" class="ic"><path d="M8 6l-6 6 6 6M16 6l6 6-6 6"/></svg></span>
        </div>
        <div class="control">
          <div class="row group" aria-label="Affichage" role="group">
            <button class="mode" id="old">Avant</button>
            <button class="mode" id="split">Comparer</button>
            <button class="mode" id="new">Après</button>
          </div>
          <div class="row group">
            <button id="less" aria-label="Réduire le zoom" title="Réduire"><svg aria-hidden="true" class="ic"><path d="M5 12h14"/></svg></button>
            <button id="reset" aria-label="Revenir à la vue entière" title="Réinitialiser"></button>
            <button id="more" aria-label="Augmenter le zoom" title="Agrandir"><svg aria-hidden="true" class="ic"><path d="M5 12h14M12 5v14"/></svg></button>
            <button id="full" title="Agrandir la comparaison" aria-label="Agrandir la comparaison"><svg aria-hidden="true" class="ic"><path d="M4 9V4h5m6 0h5v5m0 6v5h-5m-6 0H4v-5"/></svg><span id="expand">Agrandir</span></button>
          </div>
        </div>
        <div id="stepper"><button id="bigPrev" aria-label="Vue précédente"><svg class="ic" style="transform:rotate(180deg)" aria-hidden="true"><use href="#arr"/></svg></button><span id="bigName" aria-live="polite"></span><button id="bigNext" aria-label="Vue suivante"><svg class="ic" aria-hidden="true"><use href="#arr"/></svg></button></div>
        <button class="btn square" id="screenClose" hidden aria-label="Fermer la vue agrandie"><svg class="ic" aria-hidden="true"><use href="#close"/></svg></button>
      </figure>
      <p class="row" id="legend"><svg aria-hidden="true" class="ic"><path d="M2 12h20m-6-5 5 5-5 5M8 7l-5 5 5 5"/></svg><span id="tip"></span><button id="focus" class="btn" style="margin-left:auto;flex-shrink:0" title="Centrer et agrandir la reprise">Voir le détail</button></p>
      <nav id="rail" aria-label="Choisir un cadrage"></nav>
    </section>
    <section id="notes" aria-label="Fiche de restitution">
      <article><h3>État initial</h3><p id="constat"></p></article>
      <article><h3>Intervention</h3><p id="reprise"></p></article>
      <article><h3>Points de vigilance</h3><p id="limite"></p></article>
      <div class="tools">
        <small id="downloadTitle">Télécharger les originaux</small>
        <div class="row">
          <a id="fileOld" class="btn" download><svg class="ic" aria-hidden="true"><use href="#down"/></svg>Avant · V64</a>
          <a id="fileNew" class="btn" download><svg class="ic" aria-hidden="true"><use href="#down"/></svg>Après · V65</a>
        </div>
        <p id="resolution"></p>
      </div>
    </section>
  </div>
</main>
<footer>
  <p>Les images sont des rendus 3D de la maquette. Le point de vue est conservé dans chaque paire.</p>
  <p>Utilisez les flèches pour changer de vue. Sur le curseur, les flèches déplacent la séparation. Le bouton de pourcentage rétablit la vue entière.</p>
</footer>
<dialog id="modal" aria-labelledby="modalTitle">
  <div class="bar"><h2 id="modalTitle">Bilan des reprises</h2><button id="dismiss" class="btn square" aria-label="Fermer"><svg class="ic" aria-hidden="true"><use href="#close"/></svg></button></div>
  <ol id="summary"></ol>
  <p>Ces contrôles portent sur la maquette du Mont-Saint-Michel. Leur interprétation reste à confronter aux relevés et aux photographies du site.</p>
</dialog>
<dialog id="locator" aria-labelledby="mapTitle">
  <div class="bar"><h2 id="mapTitle">Les prises de vue</h2><button id="closeMap" class="btn square" aria-label="Fermer le plan"><svg class="ic" aria-hidden="true"><use href="#close"/></svg></button></div>
  <div id="locate"></div>
  <div id="locationList"></div>
  <p>Axes adaptés du projet · © contributeurs <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener noreferrer">OpenStreetMap</a>, ODbL 1.0</p>
</dialog>
<script id="payload" type="application/json">__PAYLOAD__</script>
<script>
'use strict';
const $=id=>document.getElementById(id);
const {zones,bilan,carte}=JSON.parse($('payload').textContent);
$('payload').remove();
$('counts').textContent=zones.length+' cadrages  ·  '+(2*zones.length)+' tirages Cycles';
const rail=$('rail'), view=$('viewport'), slider=$('slider');
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const num=n=>String(n).padStart(2,'0');
let active=0,ratio=50,zoom=1,panX=0,panY=0,grab=null,large=false;

rail.style.setProperty('--cols',zones.length>6?Math.ceil(zones.length/2):zones.length);
rail.style.setProperty('--colsMobile',zones.length>5?Math.ceil(zones.length/2):zones.length);
function plan(){
  const div=$('locate'), liste=$('locationList');
  const line=carte.traits.map(trait=>'M'+trait.join('L')).join('');
  const echelle=25*carte.echelle;
  let img='<svg aria-hidden="true" viewBox="0 0 560 452"><path d="'+line+'" fill="none" stroke="#226b58" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round"/>';
  img+='<g fill="#153e35" font-family="sans-serif" font-size="16"><text x="27" y="29">N</text><text x="22" y="413">25 m</text><path d="M28 46l5 -10 5 10 M33 36V63M22 420v7h'+echelle+'v-7" fill="none" stroke="#153e35" stroke-width="2"/></g>';
  for(const [i,[x,y]] of carte.yeux.entries()){
    const [u,v]=carte.numeros[i];
    img+='<path d="M'+x+' '+y+'L'+u+' '+v+'" stroke="#a24124" stroke-width="1.6"/><circle cx="'+x+'" cy="'+y+'" r="4" fill="#a24124"/>';
  }
  div.innerHTML=img+'</svg>';
  for(const [i,[u,v]] of carte.numeros.entries()){
    const b=document.createElement('button'), name=document.createElement('button');
    b.style.left=u/560*100+'%';b.style.top=v/452*100+'%';b.textContent=i+1;
    b.title=zones[i].titre;b.setAttribute('aria-label','Vue '+(i+1)+' · '+zones[i].titre);
    name.innerHTML='<b>'+num(i+1)+'</b>';name.append(zones[i].titre);
    name.onclick=b.onclick=()=>{$('locator').close();show(i)};
    div.append(b);liste.append(name);
  }
  $('planButton').hidden=false;
  $('planButton').onclick=()=>$('locator').showModal();
  $('closeMap').onclick=()=>$('locator').close();
}
if(carte)plan();

function blob(encoded){
  const s=atob(encoded), buf=new Uint8Array(s.length);
  for(let k=0;k<s.length;k++)buf[k]=s.charCodeAt(k);
  return URL.createObjectURL(new Blob([buf],{type:'image/jpeg'}));
}
for(const [i,z] of zones.entries()){
  // Les images pleine définition sont décodées à la première consultation.
  const b=document.createElement('button'), im=document.createElement('img');
  im.src=blob(z.thumb);delete z.thumb;im.alt='';
  const txt=document.createElement('span'), id=document.createElement('b');
  txt.textContent=z.titre;id.textContent=num(i+1);
  b.append(im,id,txt);
  b.setAttribute('aria-label','Vue '+(i+1)+' · '+z.titre);
  b.title=z.titre;
  b.onclick=()=>show(i);
  rail.append(b);
}
for(const item of bilan){
  const li=document.createElement('li');
  li.textContent=item;
  $('summary').append(li);
}
function cut(v){
  ratio=clamp(v,0,100);
  slider.value=String(ratio);
  slider.setAttribute('aria-valuetext',Math.round(ratio)+' % avant, '+Math.round(100-ratio)+' % après');
  view.style.setProperty('--cut',ratio+'%');
  $('a').hidden=ratio*view.clientWidth<(view.clientWidth<600?8500:10700);
  $('b').hidden=(100-ratio)*view.clientWidth<(view.clientWidth<600?8500:10700);
  $('handle').style.opacity=(ratio===0||ratio===100)?'0':'1';
  for(const [id,enabled] of [['old',ratio===100],['new',ratio===0],['split',ratio>0&&ratio<100]]){
    $(id).setAttribute('aria-pressed',String(enabled));
  }
}
function move(x=panX,y=panY){
  const max=(zoom-1)/2;
  panX=clamp(x,-max,max);panY=clamp(y,-max,max);
  view.style.setProperty('--shift','translate('+panX*100+'%,'+panY*100+'%) scale('+zoom+')');
}
function magnify(v){
  const factor=clamp(v,1,4)/zoom;
  zoom=clamp(v,1,4);
  move(panX*factor,panY*factor);
  view.classList.toggle('zoom',zoom>1);
  $('reset').textContent=Math.round(zoom*100)+' %';
  $('less').disabled=zoom<=1;
  $('more').disabled=zoom>=4;
  $('tip').textContent=zoom===1?'Faites glisser la séparation pour comparer les deux vues.':'Déplacez l’image agrandie ou faites glisser la poignée centrale.';
}
function show(i){
  active=(i+zones.length)%zones.length;
  const q=zones[active];
  if(!q.loaded){q.old=blob(q.old);q.new=blob(q.new);q.loaded=true}
  for(const [src,img,file,tag,state] of [
      [q.old,'before','fileOld','V64','avant'],[q.new,'after','fileNew','V65','après']]){
    $(img).src=src;
    $(img).alt=q.titre+' · '+state+' la reprise';
    $(file).href=q.links?q.links[state]:src;
    if(q.links){$(file).removeAttribute('download');$(file).target='_blank';$(file).rel='noopener noreferrer'}
    else{$(file).download=tag+'-'+q.id+'.jpg';$(file).removeAttribute('target')}
  }
  $('counter').dataset.number='Vue '+num(active+1)+' / '+num(zones.length);
  $('bigName').textContent=num(active+1)+' · '+q.titre;
  $('downloadTitle').textContent=q.links?'Originaux sur GitHub':'Télécharger les originaux';
  $('resolution').textContent='JPEG  /  '+q.format+'  /  Blender Cycles'+(q.links?' · Aperçus intégrés, accès en ligne aux originaux.':'');
  if(carte)for(const e of document.querySelectorAll('#locate,#locationList')){
    [...e.querySelectorAll('button')].forEach((b,j)=>b.setAttribute('aria-current',String(j===active)));
  }
  $('counter').textContent=q.id+'  ·  '+q.plan+'  /  '+q.temps;
  $('title').textContent=q.titre;
  $('metadata').textContent='Vue '+(active+1)+' sur '+zones.length;
  for(const key of ['constat','reprise','limite'])$(key).textContent=q[key];
  [...rail.children].forEach((b,j)=>b.setAttribute('aria-current',String(j===active)));
  magnify(1);cut(q.coupe??50);
}
function expand(v){
  large=v;
  document.body.classList.toggle('cinema',large);
  $('screenClose').hidden=!large;
  $('expand').textContent=large?'Réduire':'Agrandir';
  $('full').title=large?'Fermer la vue agrandie':'Agrandir la comparaison';
  $('full').setAttribute('aria-label',$('full').title);
  for(const e of document.querySelectorAll('header,.lead,#legend,#notes,#rail,footer'))e.inert=large;
  if(!large)$('full').focus({preventScroll:true});
  cut(ratio);
}
slider.oninput=()=>cut(Number(slider.value));
slider.onkeydown=e=>{
  if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key)){
    e.preventDefault();
    cut(ratio+(e.shiftKey?10:1)*(['ArrowLeft','ArrowDown'].includes(e.key)?-1:1));
  }
};
view.onpointerdown=e=>{
  if(zoom===1||e.button!==0||grab)return;
  const r=view.getBoundingClientRect();
  const handle=ratio>0&&ratio<100&&Math.abs(e.clientX-r.left-r.width*ratio/100)<=25;
  grab={id:e.pointerId,r,handle,x:e.clientX,y:e.clientY,panX,panY};
  view.setPointerCapture(e.pointerId);
  view.classList.toggle('pan',!handle);
};
view.onpointermove=e=>{
  if(!grab||e.pointerId!==grab.id)return;
  let {x,y,r,handle,panX:u,panY:v}=grab;
  if(handle)cut((e.clientX-r.left)*100/r.width);
  else move(u+(e.clientX-x)/r.width,v+(e.clientY-y)/r.height);
};
view.onlostpointercapture=e=>{
  if(grab&&e.pointerId===grab.id){grab=null;view.classList.remove('pan')}
};
$('bigPrev').onclick=$('prev').onclick=()=>show(active-1);
$('bigNext').onclick=$('next').onclick=()=>show(active+1);
$('old').onclick=()=>cut(100);
$('split').onclick=()=>cut(50);
$('new').onclick=()=>cut(0);
$('focus').onclick=()=>{
  const [x,y,k]=zones[active].detail;
  magnify(k);
  move((.5-x)*k,(.5-y)*k);
  cut(50);
};
$('more').onclick=()=>magnify(zoom+.5);
$('less').onclick=()=>magnify(zoom-.5);
$('reset').onclick=()=>magnify(1);
$('full').onclick=()=>expand(!large);
$('screenClose').onclick=()=>expand(false);
$('modalButton').onclick=()=>$('modal').showModal();
$('dismiss').onclick=()=>$('modal').close();
document.addEventListener('keydown',e=>{
  if(e.defaultPrevented||e.metaKey||e.ctrlKey||e.altKey||$('modal').open||$('locator').open)return;
  if(e.key==='Escape'&&large){expand(false);return}
  if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
    e.preventDefault();
    show(active+(e.key==='ArrowRight'?1:-1));
    if(rail.contains(e.target))rail.children[active].focus();
  }
});
window.addEventListener('resize',()=>cut(ratio));
show(Math.max(0,zones.findIndex(z=>z.id===location.hash.slice(1))));
</script>
</body>
</html>
'''


def comparer(notes,plan):
    copies = tirages(notes['zones'],62*MILLION)
    def encode(data):
        return b64encode(data).decode('ascii')
    def incorporer(c):
        return encode(copies[c] if c in copies else c.read_bytes())
    zones=[]
    for z in notes['zones']:
        a,b=photo(z,AVANT),photo(z,APRES)
        item=dict(z,old=incorporer(a),new=incorporer(b),thumb=encode(jpeg(b,304,82)))
        if a in copies or b in copies:
            item['links']={'avant':URL+a.as_posix(),'après':URL+b.as_posix()}
        zones.append(item)
    donnees = json.dumps({'zones':zones,'bilan':notes['bilan'],'carte':plan},
                         ensure_ascii=False,separators=(',',':'),allow_nan=False)
    sortie=Path('Comparer.html')
    sortie.write_text(WEB.replace('__PAYLOAD__',donnees.replace('<',r'\u003c')),encoding='utf-8')
    if sortie.stat().st_size>=85*MILLION:
        raise ValueError('Comparateur trop volumineux')
    print('JPEG en définition réduite dans le comparateur',len(copies))


if __name__=='__main__':
    notes = charger()
    plan = carte(notes['zones'])
    polices()
    Carnet(notes,plan).publier()
    comparer(notes,plan)
    n=len(notes['zones'])
    print(f'Carnet.pdf • {n+5} pages, Comparer.html • {n} vues, {2*n} images incorporées')

