"""Édition V64. Depuis la racine de la livraison, lancer python3 Atelier/edition.py.

Prérequis : ReportLab, Pillow, polices Liberation Sans et Serif ou Noto.
Le comparateur HTML autonome contient les dix JPEG originaux, sans réencodage.
Les coordonnées et le plan des voies sont facultatifs pour l’édition hors ligne.
"""
from base64 import b64encode
from pathlib import Path
import json
import math
import re

from PIL import Image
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
IDS = {'F07','F13','F14','F15','F16'}


def lire(nom):
    return json.loads(Path(nom).read_text(encoding='utf-8-sig'))


def photo(z, dossier):
    return Path(dossier)/(z['id']+'.jpg')


def charger():
    notes = lire('Controle/notes.json')
    zones = notes['zones']
    if len(zones)!=5 or {z['id'] for z in zones}!=IDS:
        raise ValueError('Cinq vues attendues, F07, F13, F14, F15 et F16')
    for z in zones:
        for k in ['titre','plan','temps']+[k for k,_ in CHAMPS]:
            if not str(z[k]).strip():
                raise ValueError((z['id'], k))
        for dossier in (AVANT, APRES):
            chemin = photo(z,dossier)
            with Image.open(chemin) as im:
                if im.size!=(1920,1080) or im.format!='JPEG':
                    raise ValueError(f'Format attendu pour {chemin}  ·  JPEG 1 920 × 1 080')
                im.verify()
    if not isinstance(notes['bilan'], list) or not notes['bilan']:
        raise ValueError('Bilan manquant')
    return notes


def carte(zones):
    """Projection orthogonale des itinéraires et des yeux, nord en haut."""
    if not all(Path('Controle', p+'.json').exists() for p in ['chemins','cameras']):
        return None
    chemins = lire('Controle/chemins.json')['plans']
    cam = lire('Controle/cameras.json')
    poses = {c['id']:c['poses'] for c in cam['plans']}
    points = Path('Atelier/points.json')
    objectifs = {q['id']:q['eye'] for q in lire(points)} if points.exists() else {}
    xy = [a for p in chemins for a in p['xyz']]
    xx,yy = zip(*[q[:2] for q in xy])
    cx,cy = (min(xx)+max(xx))/2, (min(yy)+max(yy))/2
    k = min(488/max(1,max(xx)-min(xx)), 392/max(1,max(yy)-min(yy)))

    def proj(point):
        return (round(280+(point[0]-cx)*k,2), round(226-(point[1]-cy)*k,2))

    def decimer(points):
        pts = [proj(points[0])]
        for q in points[1:-1]:
            v = proj(q)
            if math.dist(pts[-1],v)>=.85:
                pts.append(v)
        return pts+[proj(points[-1])]

    vues = []
    for z in zones:
        f = photo(z,AVANT).with_suffix('.json')
        if z['id'] in objectifs:
            p = objectifs[z['id']]
        elif f.exists() and 'eye' in (t:=lire(f)):
            p = t['eye']
        else:
            temps = str(z['temps']).replace(',','.')
            m = re.fullmatch(r'\s*(\d+)\s*(?:min|:)\s*(\d+(?:\.\d+)?)\s*s?\s*',temps)
            if not m:
                return None
            sec = 60*int(m[1])+float(m[2])
            table = poses[z['plan']]
            p = table[min(round(sec*cam['fps']),len(table)-1)]
        vues.append(proj(p))
    return {'traits':[(p['id'],decimer(p['xyz'])) for p in chemins],
            'yeux':vues,'echelle':k}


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
        self.c = Canvas('Carnet.pdf', pagesize=(W,H),pageCompression=1,lang='fr-FR')
        self.c.setTitle('Mont-Saint-Michel • Les raccords du village')
        self.c.setAuthor('Mont-Saint-Michel 3D')
        self.c.setCreator('Atelier de restitution • V64')
        self.c.setSubject('Les cinq reprises du village vues à hauteur de piéton')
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
        self.c.drawImage(str(photo(z,dossier)),x+(w-iw)*centre,H-y-h+(h-ih)*.5,iw,ih)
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
        for x,texte,lien in ((48,'Sommaire','plan'),(165,'Bilan','bilan')):
            self.texte(x,787,texte,15,GRAS,PIN)
            self.lien(lien,x,763,94,34)
        for i,z in enumerate(self.zones):
            x = 520+55*i
            if z['id']==nom:
                self.disque(x,781,17,ENCRE)
            self.texte(x,786,f'{i+1:02}',14,GRAS,PAPIER if z['id']==nom else PIN,'c')
            self.lien(z['id'],x-21,760,42,42)
        self.texte(W-48,787,f'RESTITUTION  V64          /          {n:02}   —   08',13,GRAS,GRIS,'d')

    def couverture(self):
        self.page('titre','Les raccords du village')
        self.rect(0,0,558,H,ENCRE)
        jardin = next(z for z in self.zones if z['id']=='F07')
        self.image(jardin,APRES,558,0,W-558,H,.42)
        self.lien(jardin['id'],558,0,W-558,H)
        self.texte(50,58,'RESTITUTION   3D       /       V64',15,GRAS,OR)
        self.trait([(50,81),(504,81)],'#568072')
        self.texte(50,256,'Mont-Saint-Michel',47,SERIF,PAPIER,maxi=458)
        self.texte(47,337,'Les raccords',78,ITAL,PAPIER,maxi=458)
        self.texte(47,412,'du village',78,ITAL,PAPIER)
        self.para(50,493,'Cinq interventions à hauteur de piéton, de la grève aux jardins de l’abbaye. Les vues avant et après reprennent les mêmes cadrages.',435,22,SANS,PAPIER,30)
        self.trait([(50,667),(504,667)],'#568072')
        self.texte(50,711,'Sommaire des cinq vues    ›',19,GRAS,OR)
        self.lien('plan',50,675,370,61)
        self.texte(50,778,'BLENDER  CYCLES       /       1 920 × 1 080',13,GRAS,PAPIER)
        self.c.showPage()

    def sommaire(self):
        self.page('plan','Cinq points de vue sur le Mont','Repérage')
        if self.carte:
            self.rect(48,153,560,452,'#eaf0e5')
            self.c.setLineJoin(1)
            self.c.setLineCap(1)
            ids = {z['plan'] for z in self.zones}
            for code,points in sorted(self.carte['traits'],key=lambda a:a[0] in ids):
                actif = code in ids
                self.trait([(48+x,153+y) for x,y in points], PIN if actif else '#a6b7a8', 2.8 if actif else 1.6)
            for i,((x,y),z) in enumerate(zip(self.carte['yeux'],self.zones),1):
                x,y = x+48,y+153
                self.disque(x,y,14,PAPIER)
                self.disque(x,y,11.7,ROUILLE)
                self.texte(x,y+4,i,13,GRAS,PAPIER,'c')
                self.lien(z['id'],x-16,y-16,32,32)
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
        self.para(48,671,'Chaque numéro ouvre une fiche. Le code P désigne le parcours de la visite V63. Le minutage indique la position de la caméra dans le film.',555,16.5,SANS,GRIS,23)
        for i,z in enumerate(self.zones):
            y = 153+i*116
            self.trait([(645,y),(W-48,y)])
            self.texte(646,y+62,f'{i+1:02}',23,SERIF,ROUILLE)
            self.image(z,APRES,694,y+18,141,79.3125)
            self.texte(857,y+47,z['titre'],24,SERIF,maxi=347)
            self.texte(857,y+79,f"{z['id']}    /    {z['plan']}     ·     {z['temps']}",15,GRAS,PIN)
            self.lien(z['id'],640,y,W-688,108)
        self.c.showPage()

    def fiche(self,n,z):
        self.page(z['id'],z['titre'],f"Vue   {n:02} / 05      ·      {z['id']}")
        self.texte(W-48,106,f"{z['plan']}   /   {z['temps']}",16,GRAS,GRIS,'d',175)
        for x,dossier,t,c in [(48,AVANT,'AVANT     /     V63',ROUILLE),(640,APRES,'APRÈS     /     V64',PIN)]:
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
        for i,z in enumerate(self.zones):
            self.image(z,APRES,48,155+i*112,371,107)
            self.lien(z['id'],48,155+i*112,371,107)
        x = 463
        for z in [21,20,19,18,17,16,15,14,13,12]:
            blocs = [len(lignes(s,695,SANS,z))*z*1.23 for s in self.bilan]
            if sum(blocs)+len(blocs)*28<=458:
                break
        if sum(blocs)+len(blocs)*28>458:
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
        self.bilan_page()
        self.c.save()

WEB = r'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light">
<title>Mont-Saint-Michel · Les raccords du village</title>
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
#v63{clip-path:inset(0 calc(100% - var(--cut)) 0 0)}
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
#rail{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:13px;margin-top:20px}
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
 #rail img{aspect-ratio:1.24}
 #legend{font-size:12px;margin-top:8px}
 article{padding:15px 0}
 .tools{padding-top:20px}
 .square{min-width:34px;min-height:35px}
 #mainView{gap:18px}
 #modalButton{padding:0 9px;min-height:35px}
}
@media(max-width:370px){
 #mont{display:none}
 .control .mode{padding:0 4px}
 .control button{min-width:25px;font-size:11px}
}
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
    <div><div class="kicker">Mont-Saint-Michel &nbsp; / &nbsp; V64</div><h1>Les raccords du village</h1></div>
  </div>
  <div class="row right"><span>5 cadrages &nbsp; · &nbsp; 10 tirages Cycles</span><button class="btn" id="modalButton" aria-haspopup="dialog">Bilan</button></div>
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
          <div id="v63"><img id="before" alt="" draggable="false"></div>
          <span id="a" class="mark">Avant · V63</span><span id="b" class="mark">Après · V64</span>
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
        <button class="btn square" id="screenClose" hidden aria-label="Fermer la vue agrandie"><svg class="ic" aria-hidden="true"><use href="#close"/></svg></button>
      </figure>
      <p class="row" id="legend"><svg aria-hidden="true" class="ic"><path d="M2 12h20m-6-5 5 5-5 5M8 7l-5 5 5 5"/></svg><span id="tip"></span></p>
      <nav id="rail" aria-label="Les cinq vues"></nav>
    </section>
    <section id="notes" aria-label="Fiche de restitution">
      <article><h3>État initial</h3><p id="constat"></p></article>
      <article><h3>Intervention</h3><p id="reprise"></p></article>
      <article><h3>Points de vigilance</h3><p id="limite"></p></article>
      <div class="tools">
        <small>Télécharger les originaux</small>
        <div class="row">
          <a id="fileOld" class="btn" download><svg class="ic" aria-hidden="true"><use href="#down"/></svg>Avant · V63</a>
          <a id="fileNew" class="btn" download><svg class="ic" aria-hidden="true"><use href="#down"/></svg>Après · V64</a>
        </div>
        <p>JPEG &nbsp; / &nbsp; 1 920 × 1 080 &nbsp; / &nbsp; Blender Cycles</p>
      </div>
    </section>
  </div>
</main>
<footer>
  <p>Les dix images sont des rendus 3D à hauteur de piéton. Chaque comparaison conserve le cadrage de la visite V63. Le minutage est relatif au début du film indiqué.</p>
  <p>Utilisez les flèches pour changer de vue. Sur le curseur, les flèches déplacent la séparation. Le bouton de pourcentage rétablit la vue entière.</p>
</footer>
<dialog id="modal" aria-labelledby="modalTitle">
  <div class="bar"><h2 id="modalTitle">Bilan des reprises</h2><button id="dismiss" class="btn square" aria-label="Fermer"><svg class="ic" aria-hidden="true"><use href="#close"/></svg></button></div>
  <ol id="summary"></ol>
  <p>Ces contrôles portent sur la maquette du Mont-Saint-Michel. Leur interprétation reste à confronter aux relevés et aux photographies du site.</p>
</dialog>
<script id="payload" type="application/json">__PAYLOAD__</script>
<script>
'use strict';
const $=id=>document.getElementById(id);
const {zones,bilan}=JSON.parse($('payload').textContent);
$('payload').remove();
const rail=$('rail'), view=$('viewport'), slider=$('slider');
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const num=n=>String(n).padStart(2,'0');
let active=0,ratio=50,zoom=1,panX=0,panY=0,grab=null,large=false;

function blob(encoded){
  const s=atob(encoded), buf=new Uint8Array(s.length);
  for(let k=0;k<s.length;k++)buf[k]=s.charCodeAt(k);
  return URL.createObjectURL(new Blob([buf],{type:'image/jpeg'}));
}
for(const [i,z] of zones.entries()){
  z.old=blob(z.old);z.new=blob(z.new);
  const b=document.createElement('button'), im=document.createElement('img');
  im.src=z.new;im.alt='';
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
  for(const [src,img,file,tag,state] of [
      [q.old,'before','fileOld','V63','avant'],[q.new,'after','fileNew','V64','après']]){
    $(img).src=src;
    $(img).alt=q.titre+' · '+state+' la reprise';
    $(file).href=src;
    $(file).download=tag+'-'+q.id+'.jpg';
  }
  $('counter').dataset.number='Vue '+num(active+1)+' / 05';
  $('counter').textContent=q.id+'  ·  '+q.plan+'  /  '+q.temps;
  $('title').textContent=q.titre;
  $('metadata').textContent='Vue '+(active+1)+' sur 5';
  for(const key of ['constat','reprise','limite'])$(key).textContent=q[key];
  [...rail.children].forEach((b,j)=>b.setAttribute('aria-current',String(j===active)));
  // Placer au départ la séparation sur la rive, le rampant ou le feuillage repris.
  magnify(1);cut(({F07:52,F13:44,F14:72,F15:54,F16:27})[q.id]??50);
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
$('prev').onclick=()=>show(active-1);
$('next').onclick=()=>show(active+1);
$('old').onclick=()=>cut(100);
$('split').onclick=()=>cut(50);
$('new').onclick=()=>cut(0);
$('more').onclick=()=>magnify(zoom+.5);
$('less').onclick=()=>magnify(zoom-.5);
$('reset').onclick=()=>magnify(1);
$('full').onclick=()=>expand(!large);
$('screenClose').onclick=()=>expand(false);
$('modalButton').onclick=()=>$('modal').showModal();
$('dismiss').onclick=()=>$('modal').close();
document.addEventListener('keydown',e=>{
  if(e.defaultPrevented||e.metaKey||e.ctrlKey||e.altKey||$('modal').open)return;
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


def comparer(notes):
    zones = [dict(z,old=b64encode(photo(z,AVANT).read_bytes()).decode('ascii'),
                  new=b64encode(photo(z,APRES).read_bytes()).decode('ascii'))
             for z in notes['zones']]
    donnees = json.dumps({'zones':zones,'bilan':notes['bilan']},
                         ensure_ascii=False,separators=(',',':'),allow_nan=False)
    Path('Comparer.html').write_text(WEB.replace('__PAYLOAD__',donnees.replace('<',r'\u003c')),encoding='utf-8')


if __name__=='__main__':
    notes = charger()
    polices()
    Carnet(notes,carte(notes['zones'])).publier()
    comparer(notes)
    print('Carnet.pdf • 8 pages, Comparer.html • 5 vues, 10 images incorporées')

