"""Depuis la racine V63, lancer python3 Atelier/carnet.py pour écrire Carnet.pdf.

Prérequis locaux : ReportLab, Pillow et polices Liberation Sans et Serif.
Sources : relevés et notes dans Controle/, couples JPG et JSON dans Photos/.
"""
from collections import defaultdict
from math import cos, hypot, radians, sin
from pathlib import Path
import hashlib
import json

from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fonts
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

W,H = 1120,690
PAPIER,ENCRE,PIN,GRIS,CRAIE,ROUILLE,OR = (
    '#faf8ef','#153e35','#226b58','#52695f','#d1d8cd','#a24124','#f4bb85')
COULEURS = ('#973e22','#146254','#6c4d82','#997028','#256189','#933b59','#567323','#344970')
SERIF,SANS,GRAS,ITAL = 'Livre','Texte','Gras','Italique'


def polices():
    for nom,famille,style in [(SERIF,'Serif','Regular'),(ITAL,'Serif','Italic'),
                              (SANS,'Sans','Regular'),(GRAS,'Sans','Bold')]:
        fichiers=[f'Liberation{famille}-{style}.ttf',f'Noto{famille}-{style}.ttf']
        chemin=next((p for f in fichiers for p in Path('/usr/share/fonts').rglob(f)),None)
        if chemin is None:
            raise FileNotFoundError('Installer Liberation Sans et Liberation Serif')
        fonts.registerFont(TTFont(nom,str(chemin)))


def lire(f):
    return json.loads(Path(f).read_text(encoding='utf8'))


def nombre(v,n=0):
    return f'{v:,.{n}f}'.replace(',',' ').replace('.',',')


def temps(s,court=False):
    t=round(s*10)
    if court:
        m,r=divmod(round(s),60)
        return f'{m:02d} min {r:02d} s'
    return f'{t//600:02d} min {t%600//10:02d},{t%10} s'


def largeur(txt,f,z):
    return fonts.stringWidth(str(txt),f,z)


def lignes(txt,w,f,z):
    res=[]
    for mot in txt.split():
        if res and largeur(res[-1]+' '+mot,f,z)<=w:
            res[-1]+=' '+mot
        else:
            res.append(mot)
    return res


def charger():
    donnees={k:lire('Controle/'+k+'.json') for k in
             ('chemins','initial','controle','observations','cameras')}
    tirages=[]
    for i in range(1,17):
        code=f'F{i:02d}'
        img=Path('Photos',code+'.jpg')
        q=lire(img.with_suffix('.json'))
        with Image.open(img) as im:
            assert im.size==tuple(q['taille'])==(1920,1080),img
        if q.get('sha256'):
            assert hashlib.sha256(img.read_bytes()).hexdigest()==q['sha256'],img
        tirages.append(dict(q,id=code,fichier=str(img)))
    return donnees,tirages


class Carnet:
    def __init__(self,sortie,data,photos):
        self.c=canvas.Canvas(sortie,pagesize=(W,H),pageCompression=1,lang='fr-FR')
        self.c.setTitle('Mont-Saint-Michel • À pied dans le bourg')
        self.c.setAuthor('Mont-Saint-Michel 3D')
        self.c.setSubject('Visite des rues et jardins en 3D • Restitution V63')
        self.c.setViewerPreference('DisplayDocTitle','true')
        self.d,self.photos=data,photos
        self.p={q['id']:q for q in data['chemins']['plans']}
        self.cams={q['id']:q for q in data['cameras']['plans']}
        self.fps=data['cameras']['fps']
        self.secteurs=defaultdict(list)
        self.images={q['plan']:q['id'] for q in photos}
        self.obs=sorted(data['observations']['observations'],key=lambda q:(q['id'],q['t']))
        self.notes={}
        self.renvois={}
        self.pages=[]
        y=0
        for q in self.obs:
            assert q['id'] in self.p and 0<=q['t']<=self.duree(q['id'])+.1,q
            if q.get('photo'):
                assert any(v['id']==q['photo'] and v['plan']==q['id'] for v in photos),q
            h=62+len(lignes(q['texte'],789,SANS,16))*21
            assert h<470,q
            if y+h>460 or not self.pages:
                self.pages.append([])
                y=0
            self.notes.setdefault(q['id'],'N'+str(len(self.pages)))
            if q.get('photo'):
                self.renvois.setdefault(q['photo'],'N'+str(len(self.pages)))
            self.pages[-1].append((q,y))
            y+=h
        if not self.pages:
            self.pages=[[]]
        for i,q in self.p.items():
            self.secteurs[q['chapitre']].append(i)
        assert set(self.cams)==set(self.p)
        for t in photos:
            assert 1<=t['image']<=self.cams[t['plan']]['images']
            assert abs((t['image']-1)/self.fps-t['t'])<1/self.fps+.001
        self.nb=4+len(self.secteurs)+len(self.pages)+len(photos)

    def duree(self,i):
        return self.cams[i]['images']/self.fps

    def rect(self,x,y,w,h,color):
        self.c.setFillColor(HexColor(color))
        self.c.rect(x,H-y-h,w,h,stroke=0,fill=1)

    def trait(self,a,b,c=CRAIE,e=.8):
        self.c.setStrokeColor(HexColor(c))
        self.c.setLineWidth(e)
        self.c.line(a[0],H-a[1],b[0],H-b[1])

    def texte(self,x,y,s,z=16,f=SANS,c=ENCRE,align='g',maxi=0):
        s=str(s)
        if maxi:
            z=min(z,z*maxi/max(.01,largeur(s,f,z)))
        self.c.setFont(f,z)
        self.c.setFillColor(HexColor(c))
        {'g':self.c.drawString,'d':self.c.drawRightString,'c':self.c.drawCentredString}[align](x,H-y,s)

    def para(self,x,y,s,w,z=16,f=SANS,c=GRIS,pas=0):
        for ligne in lignes(s,w,f,z):
            self.texte(x,y,ligne,z,f,c,maxi=w)
            y+=pas or z*1.33
        return y

    def lien(self,k,x,y,w,h):
        self.c.linkRect('',k,(x,H-y-h,x+w,H-y),relative=0,thickness=0)

    def page(self,k,titre,section='',couverture=False):
        self.c.bookmarkPage(k)
        self.c.addOutlineEntry(titre,k)
        self.rect(0,0,W,H,PAPIER)
        if couverture:
            return
        self.texte(44,32,'MONT-SAINT-MICHEL     /     CARNET DE VISITE',12,GRAS)
        self.lien('titre',40,12,318,25)
        self.texte(1076,32,section.upper(),12,GRAS,ROUILLE,'d')
        self.trait((44,47),(1076,47))
        self.texte(44,97,titre,38,SERIF,maxi=973)
        self.trait((44,641),(1076,641))
        for x,nom,cle in [(44,'Plan du Mont','carte'),(161,'Contrôle','bilan'),
                         (250,'Repères','N1'),(338,'Tirages','F01')]:
            self.texte(x,667,nom,13,GRAS,PIN)
            self.lien(cle,x,647,92,31)
        self.texte(1076,667,f'RESTITUTION  V63          /          {self.c.getPageNumber():02}   —   {self.nb:02}',12,GRAS,GRIS,'d')

    def poly(self,pts,c,e):
        it=iter(pts)
        x,y=next(it)
        p=self.c.beginPath()
        p.moveTo(x,H-y)
        for x,y in it:
            p.lineTo(x,H-y)
        self.c.setLineWidth(e)
        self.c.setStrokeColor(HexColor(c))
        self.c.drawPath(p)

    def disque(self,x,y,r,c):
        self.c.setFillColor(HexColor(c))
        self.c.circle(x,H-y,r,stroke=0,fill=1)

    def plan(self,ids,x,y,w,h,mode='chapitre',photo=None):
        # Projeter à échelle constante et conserver le nord vers le haut.
        pts=[v for i in ids for v in self.p[i]['xyz']]
        xx,yy=zip(*[v[:2] for v in pts])
        X,Y=(min(xx)+max(xx))*.5,(min(yy)+max(yy))*.5
        bord=24 if photo else 48
        s=min((w-2*bord)/max(1,max(xx)-min(xx)),(h-2*bord)/max(1,max(yy)-min(yy)))
        def proj(q):
            return x+w/2+s*(q[0]-X),y+h/2-s*(q[1]-Y)
        self.rect(x,y,w,h,'#edf0e5')
        self.c.saveState()
        clip=self.c.beginPath()
        clip.rect(x,H-y-h,w,h)
        self.c.clipPath(clip,stroke=0)
        self.c.setLineCap(1)
        self.c.setLineJoin(1)
        # Le réseau entier reste en gris derrière la sélection.
        for i,p in self.p.items():
            if i not in ids:
                self.poly(map(proj,p['xyz']),'#cbd4c8',1.2)
        traces=defaultdict(list)
        departs,arrivees=[],[]
        for i in ids:
            p=self.p[i]
            tr=list(map(proj,p['xyz']))
            c=COULEURS[p['chapitre']-1] if mode=='ensemble' else PIN
            self.poly(tr,c,2.55 if not photo else 2.1)
            cle=str(p['chapitre']) if mode=='ensemble' else i
            traces[cle]+=tr
            if mode=='chapitre':
                departs.append(tr[0])
                arrivees.append(tr[-1])
        for a,b in departs:
            self.disque(a,b,5.4,ENCRE)
            self.disque(a,b,3.4,PAPIER)
        for a,b in arrivees:
            self.rect(a-2.6,b-2.6,5.2,5.2,ROUILLE)
        if photo:
            q=self.cams[photo['plan']]['poses'][photo['image']-1]
            a,b=proj(q)
            t=radians(q[3])
            champ=radians(self.d['cameras']['champ_horizontal'])/2
            for u in (-champ,champ):
                self.trait((a,b),(a+22*cos(t+u),b-22*sin(t+u)),ROUILLE,1.4)
            self.disque(a,b,6,PAPIER)
            self.disque(a,b,4.6,ROUILLE)
        self.c.restoreState()
        if photo:
            return
        # Séparer les étiquettes sur les petites traverses par traits de rappel.
        occ=[]
        rues={(round(a/5),round(b/5)) for tr in traces.values() for a,b in tr}
        for cle,tr in sorted(traces.items(),key=lambda kv:len(kv[1])):
            large=mode=='ensemble'
            lw=22 if large else 40
            c=COULEURS[int(cle)-1] if large else ENCRE
            def candidats():
                for f in (.5,.28,.72,.15,.87):
                    a,b=tr[round(f*(len(tr)-1))]
                    for r in (21,33,54,76,98,124):
                        for n in range(8):
                            u,v=a+r*cos(n*.7854),b-r*sin(n*.7854)
                            if not (x+lw*.5+5<u<x+w-lw*.5-5 and y+16<v<y+h-30):
                                continue
                            if v<y+53 and u>x+w-51:
                                continue
                            if any(abs(u-o)<lw+5 and abs(v-p)<26 for o,p in occ):
                                continue
                            # Dégager les tracés sous les cartouches en favorisant
                            # une zone sans voie dans une grille de 5 points.
                            du,dv=round(u/5),round(v/5)
                            m=3 if large else 5
                            cache=sum((ix,iy) in rues for ix in range(du-m,du+m+1)
                                      for iy in range(dv-3,dv+4))
                            yield r+abs(f-.5)*30+cache*17,(a,b,u,v)
            _,(a,b,u,v)=min(candidats(),key=lambda q:q[0])
            occ.append((u,v))
            self.trait((a,b),(u,v),c,1)
            self.disque(a,b,2.3,c)
            self.rect(u-lw/2,v-10,lw,20,c)
            self.texte(u,v+4,cle,12,GRAS,PAPIER,'c')
            if large:
                self.lien('C'+cle,u-14,v-13,28,26)
        a,b=x+w-23,y+36
        self.texte(a,y+20,'N',11,GRAS,ENCRE,'c')
        self.trait((a,b+8),(a,b-10),ENCRE,1)
        for i in (-1,1):
            self.trait((a,b-10),(a+4*i,b-1),ENCRE,1)
        d=max(m for m in (1,2,5,10,20,25,50,100) if m*s<=.32*w)
        self.trait((x+16,y+h-16),(x+16+s*d,y+h-16),ENCRE,2)
        self.texte(x+24+s*d,y+h-12,f'{d} m',11,GRAS)

    def couverture(self):
        self.page('titre','À pied dans le bourg',couverture=True)
        p=self.photos[1]
        self.rect(0,0,W,H,ENCRE)
        self.c.saveState()
        decoupe=self.c.beginPath()
        decoupe.rect(457,0,W-457,H)
        self.c.clipPath(decoupe,stroke=0)
        self.c.drawImage(p['fichier'],457+(W-457-H*16/9)/2,0,H*16/9,H)
        self.c.restoreState()
        self.texte(45,61,'RESTITUTION  3D      /      V63',14,GRAS,OR)
        self.trait((45,87),(404,87),'#568174')
        self.texte(45,179,'Mont-Saint-Michel',47,SERIF,PAPIER,maxi=368)
        self.texte(45,252,'À pied dans',62,ITAL,PAPIER)
        self.texte(45,316,'le bourg',62,ITAL,PAPIER)
        b=self.d['chemins']['bilan']
        self.para(47,392,f"Des portes du village aux jardins de l’abbaye, la caméra suit les {b['axes']} axes de la maquette. Les distances du carnet se lisent en plan. Avec le relief, le parcours atteint {nombre(b['developpe_m']/1000,2)} km.",351,18,SANS,'#dbe7dc',25)
        self.texte(47,547,f"{b['plans']} plans     /     {nombre(b['longueur_m']/1000,2)} km en plan     /     16 tirages",16,GRAS,OR)
        self.trait((45,577),(404,577),'#568174')
        for x,t,k in [(46,'Plan du Mont','carte'),(190,'Repères','N1'),(296,'Tirages','F01')]:
            self.texte(x,618,t,16,GRAS,PAPIER)
            self.lien(k,x,595,115,33)
        self.rect(457,642,218,48,ENCRE)
        self.texte(475,671,f"{p['id']}   /   {p['plan']}   /   {temps(p['t'])}",13,GRAS,PAPIER)
        self.lien(p['id'],457,642,218,48)
        self.c.showPage()

    def carte(self):
        self.page('carte','Huit chapitres pour parcourir le Mont','Carte des parcours')
        self.plan(list(self.p),44,125,598,458,'ensemble')
        self.texte(44,605,'Tracés V62. Des passages à des niveaux différents peuvent se superposer sur la carte.',13,SANS,GRIS,maxi=597)
        self.texte(44,626,'© contributeurs OpenStreetMap • Tracés adaptés sous licence ODbL 1.0',12,SANS,GRIS)
        self.c.linkURL('https://www.openstreetmap.org/copyright',(44,H-631,570,H-611),relative=0)
        self.texte(673,144,'CHAPITRES',12,GRAS,ROUILLE)
        self.texte(1076,144,temps(sum(map(self.duree,self.p)),True),14,GRAS,ENCRE,'d')
        for n,ids in self.secteurs.items():
            y=159+(n-1)*50
            self.trait((673,y),(1076,y))
            self.rect(673,y+11,26,26,COULEURS[n-1])
            self.texte(686,y+29,n,15,GRAS,PAPIER,'c')
            self.texte(712,y+21,self.p[ids[0]]['secteur'],17,GRAS,ENCRE,maxi=359)
            self.texte(712,y+40,f"{ids[0]} – {ids[-1]}     /     {nombre(sum(self.p[i]['longueur_m'] for i in ids),1)} m",13,SANS,GRIS)
            self.texte(1076,y+40,temps(sum(map(self.duree,ids)),True),13,SANS,GRIS,'d')
            self.lien('C'+str(n),673,y,403,50)
        self.para(673,585,'Choisissez un chapitre pour ouvrir sa carte. Chaque plan correspond à un film distinct. Les minutages repartent de zéro au début de chaque film.',400,14)
        self.c.showPage()

    def controle(self):
        a,b=[self.d[k]['bilan'] for k in ('initial','controle')]
        self.page('bilan','Ce que mesurent les contrôles','Trajectoires de la caméra')
        self.texte(44,137,f"{nombre(b['images'])} images dans {b['plans']} films à {self.fps} images par seconde",17,GRAS)
        self.texte(1076,137,f"{nombre(b['intervalles'])} déplacements entre images",14,SANS,GRIS,'d')
        self.rect(44,162,559,35,ENCRE)
        for x,t,align in [(57,'Images par motif','g'),(492,'Avant','d'),(585,'Après','d')]:
            self.texte(x,185,t,14,GRAS,PAPIER,align)
        motifs=[('traversee','Surface traversée entre deux positions'),
                ('tete','Contact à hauteur de tête'),('cadre_bouche','Champ visuel obstrué'),
                ('centre_proche','Objet proche au centre'),('bord_proche','Objet proche en bord de cadre'),
                ('sans_appui','Aucun appui sous la caméra'),('oeil_bas','Œil sous 1,30 m'),
                ('oeil_haut','Œil au-dessus de 1,90 m'),('pente_forte','Face fortement inclinée sous l’œil')]
        for i,(k,t) in enumerate(motifs):
            y=197+i*34
            self.trait((44,y+34),(603,y+34))
            self.texte(57,y+22,t,15)
            self.texte(492,y+22,nombre(a['alertes'][k]),15,SANS,GRIS,'d')
            self.texte(585,y+22,nombre(b['alertes'][k]),15,GRAS,ENCRE,'d')
        self.rect(44,503,559,37,'#e2ede3')
        self.texte(57,527,'Images distinctes à examiner',15,GRAS)
        for x,t in [(492,a),(585,b)]:
            self.texte(x,527,nombre(t['signalees']),15,GRAS,ENCRE,'d')
        self.para(44,569,'Une même image peut présenter plusieurs motifs. Les deux colonnes comparent les positions initiales et finales de la caméra. Les variations de pente peuvent provenir des arêtes de marches ou de pavés.',556,15)
        y=184
        for titre,t in [
            ('Le déplacement',"Trois diamètres de 24 cm sondent l’espace près de la tête. Neuf rayons testent le cadre jusqu’à 50 cm de profondeur. Cinq contacts ou plus signalent un champ obstrué."),
            ('Le relief',"Une verticale de 3 m sous l’œil relève le premier appui. La pente est signalée lorsque la composante verticale de la normale, en valeur absolue, est inférieure à 0,60."),
            ('Les matériaux',"Les films de contrôle sont des rendus rapides Mitsuba avec textures et matériaux simplifiés. Les seize tirages Cycles utilisent les matériaux de la scène Blender complète."),
            ('Les limites',"Les essais portent sur la maquette numérique. Ils ne couvrent pas le volume complet d’un corps et ne certifient ni l’état réel du site ni son accessibilité.")]:
            self.texte(653,y,titre,22,SERIF,ROUILLE)
            y=self.para(653,y+24,t,420,15.5)+28
        self.texte(44,627,'Passages à revoir dans les films   ›',13,GRAS,PIN)
        self.lien('rappels',44,611,275,26)
        self.c.showPage()

    def rappels(self):
        self.page('rappels','Où regarder dans les films','Contrôle des trajectoires')
        self.para(44,133,'Les minutages indiquent où commence la séquence à examiner. Cliquez sur le numéro du film pour ouvrir sa carte.',1030,16)
        init,fin=self.d['initial'],self.d['controle']
        corr=[m for m in init['groupes'] if m['type'] in ('oeil_bas','tete','cadre_bouche')]
        bords=defaultdict(list)
        for m in fin['groupes']:
            if m['type']=='bord_proche':
                bords[m['id']].append(m)
        # Mise en page du relevé V63. En cas de nouvelle passe, vérifier le texte
        # de la conclusion et l'emprise des listes avant de publier le livret.
        assert len(corr)<=5 and len(bords)<=8, 'Revoir la pagination des minutages'
        assert not any(fin['bilan']['alertes'][k] for k in ('oeil_bas','tete','cadre_bouche'))
        self.texte(44,187,'Avant les ajustements de la caméra',23,SERIF,ROUILLE)
        self.texte(576,187,'Proximité en bord de cadre après ajustement',23,SERIF,ROUILLE,maxi=497)
        def ligne(i,x,y,nom,desc):
            self.trait((x,y),(x+497,y))
            self.texte(x,y+21,i+' ›',14,GRAS,PIN)
            self.lien('C'+str(self.p[i]['chapitre']),x,y,50,36)
            self.texte(x+58,y+21,nom,15,GRAS,maxi=435)
            self.texte(x+58,y+39,desc,14,SANS,GRIS,maxi=435)
        for j,m in enumerate(sorted(corr,key=lambda q:(q['id'],q['debut']))):
            i=m['id']
            motif={'oeil_bas':'Œil sous 1,30 m','tete':'Contact à hauteur de tête',
                   'cadre_bouche':'Champ visuel obstrué'}[m['type']]
            ligne(i,44,204+j*53,self.p[i]['titre'],temps((m['debut']-1)/self.fps)+'   /   '+motif)
        self.rect(44,484,497,126,'#e2ede3')
        self.texte(62,512,'Lecture des résultats',17,GRAS)
        self.para(62,539,'Les trois motifs de gauche disparaissent au second contrôle. À droite, le minutage correspond à la plus longue séquence du plan. Le nombre indiqué additionne toutes les images signalées en périphérie dans ce film.',461,15,SANS,ENCRE,19)
        for j,(i,groupes) in enumerate(sorted(bords.items())):
            m=max(groupes,key=lambda q:q['fin']-q['debut'])
            nb=sum(q['fin']-q['debut']+1 for q in groupes)
            ligne(i,576,204+j*52,self.p[i]['titre'],temps((m['debut']-1)/self.fps)
                  +'   /   '+str(nb)+' image'+('s' if nb>1 else '')+' au total')
        self.c.showPage()

    def chapitre(self,n,ids):
        self.page('C'+str(n),self.p[ids[0]]['secteur'],f'Chapitre {n:02}   /   08')
        self.plan(ids,44,125,435,448)
        self.disque(51,600,4.4,ENCRE)
        self.disque(51,600,2.5,PAPIER)
        self.texte(63,605,'Départ',13)
        self.rect(128,597,7,7,ROUILLE)
        self.texte(143,605,'Arrivée',13)
        self.trait((218,600),(242,600),'#bbc6bd',2)
        self.texte(250,605,'Autres voies',13)
        self.texte(44,626,'Le plan indique les axes au sol, sans la hauteur des bâtiments.',13,SANS,GRIS)
        x=507
        self.texte(x,141,'FILM ET SENS DE MARCHE',12,GRAS,GRIS)
        self.texte(1000,141,'PARCOURS',12,GRAS,GRIS,'d')
        self.texte(1076,141,'PROFIL',12,GRAS,GRIS,'d')
        h=min(89,444/len(ids))
        for j,i in enumerate(ids):
            p=self.p[i]
            y=154+j*h
            self.trait((x,y),(1076,y))
            self.texte(x,y+22,i,14,GRAS,ROUILLE)
            self.texte(x+54,y+22,p['titre'],17,GRAS,ENCRE,maxi=343)
            self.texte(x+54,y+43,p['depart']+'  ›  '+p['arrivee'],14,SANS,GRIS,maxi=349)
            self.texte(1000,y+22,temps(self.duree(i)),13,GRAS,ENCRE,'d')
            self.texte(1000,y+43,nombre(p['longueur_m'],1)+' m',13,SANS,GRIS,'d')
            if i in self.images:
                self.texte(x,y+43,self.images[i]+' ›',13,GRAS,PIN)
                self.lien(self.images[i],x,y+26,49,25)
            elif i in self.notes:
                self.texte(x,y+43,'Note ›',13,GRAS,PIN)
                self.lien(self.notes[i],x,y+26,49,25)
            # Une même échelle verticale à l'intérieur de chaque profil.
            p0=p['xyz'][0]
            alt=[q[2] for q in p['xyz']]
            a,span=min(alt),max(3,max(alt)-min(alt))
            ds=0
            profil=[]
            for q in p['xyz']:
                ds+=hypot(q[0]-p0[0],q[1]-p0[1])
                p0=q
                profil.append((1018+58*ds/p['longueur_m'],y+38-24*(q[2]-a)/span))
            self.trait((1018,y+39),(1076,y+39))
            self.poly(profil,PIN,1.6)
        self.texte(x,620,'Échelle propre à chaque profil. Les renvois en vert ouvrent les notes ou les tirages.',13,SANS,GRIS)
        self.c.showPage()

    def observations(self,n,notes):
        self.page('N'+str(n),'Repères de visionnage',f'Observations   /   {n:02} sur {len(self.pages):02}')
        self.texte(44,132,'Chaque minutage se lit depuis le début du film indiqué. Le numéro de plan renvoie à sa carte.',16,SANS,GRIS)
        for q,v in notes:
            y=157+v
            p=self.p[q['id']]
            self.trait((44,y),(1076,y))
            self.texte(44,y+29,q['id']+'   /   '+temps(q['t']),15,GRAS,ROUILLE)
            self.lien('C'+str(p['chapitre']),44,y+6,210,32)
            self.texte(44,y+52,p['titre'],14,SANS,GRIS,maxi=207)
            if q.get('photo'):
                self.texte(44,y+73,'Tirage '+q['photo']+'  ›',13,GRAS,PIN)
                self.lien(q['photo'],44,y+56,114,24)
            self.texte(283,y+29,q['titre'],21,SERIF,maxi=785)
            self.para(283,y+54,q['texte'],789,16,SANS,GRIS,21)
        if n<len(self.pages):
            self.texte(1076,627,'Suite des observations   ›',13,GRAS,PIN,'d')
            self.lien('N'+str(n+1),890,606,186,30)
        self.c.showPage()

    def tirage(self,q):
        i,k=q['plan'],q['id']
        p=self.p[i]
        self.page(k,p['titre'],f"Tirage  {k}     /     Blender Cycles")
        self.c.drawImage(q['fichier'],44,H-125-450,800,450)
        self.texte(44,604,i+'     /     '+temps(q['t'])+'     /     Image '+nombre(q['image']),16,GRAS)
        self.texte(844,604,'1 920 × 1 080  ·  '+{'matin':'Matin','levant':'Soleil levant','ouest':'Lumière d’ouest'}.get(q['light'],q['light']),15,SANS,GRIS,'d')
        self.texte(44,625,p['depart']+'   ›   '+p['arrivee'],14,SANS,GRIS,maxi=797)
        x=868
        self.plan([i],x,125,208,164,mode='photo',photo=q)
        self.texte(x,310,'Position et sens du regard',13,SANS,GRIS)
        self.texte(x,352,'CHAPITRE  '+f"{p['chapitre']:02d}"+'    ›',12,GRAS,ROUILLE)
        self.lien('C'+str(p['chapitre']),x,327,207,34)
        y=self.para(x,381,p['secteur'],208,20,SERIF,ENCRE,23)+13
        notes=[v for v in self.obs if v.get('photo')==k]
        if notes:
            note=notes[0]
            for z in (15,14,13,12):
                if y+(len(lignes(note['titre'],208,GRAS,z+1))+len(lignes(note['texte'],208,SANS,z)))*(z+4)<588:
                    break
            y=self.para(x,y,note['titre'],208,z+1,GRAS,ENCRE,z+4)+4
            if y+len(lignes(note['texte'],208,SANS,z))*(z+4)<607:
                self.para(x,y,note['texte'],208,z,SANS,GRIS,z+4)
        else:
            self.para(x,y,'Ce tirage reprend la position et le cadrage de la caméra du film. Les ombres et les matériaux sont calculés dans la scène Blender.',208,15,SANS,GRIS)
        if i in self.notes:
            self.texte(x,620,'Voir les observations   ›',14,GRAS,PIN)
            self.lien(self.renvois.get(k,self.notes[i]),x,597,207,33)
        self.c.showPage()

    def produire(self):
        self.couverture()
        self.carte()
        self.controle()
        self.rappels()
        for n,ids in self.secteurs.items():
            self.chapitre(n,ids)
        for n,notes in enumerate(self.pages,1):
            self.observations(n,notes)
        for q in self.photos:
            self.tirage(q)
        assert self.c.getPageNumber()==self.nb+1
        self.c.save()


if __name__=='__main__':
    polices()
    d,photos=charger()
    pdf=Carnet('Carnet.pdf',d,photos)
    pdf.produire()
    print('Carnet.pdf',pdf.nb,'pages,',len(pdf.obs),'observations et',len(photos),'tirages')
