"""Carnet hors ligne des références du haut de la Grande Rue.

Génération depuis la bibliothèque Traversée
    python carnet.py /chemin/vers/Traverse ./references
Génération à partir de la seule livraison déjà préparée
    python carnet.py --local ./references
Python 3.10+, ReportLab et polices Noto Sans / Noto Serif. Le répertoire des
polices peut être indiqué par la variable NOTO. Le deuxième mode utilise le CSV
et les JPEG de la livraison. Il ne dépend ni de Blender ni du catalogue Git.
"""
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import sys
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader

W,H=648,840
M=36
text='#193A3A'
muted='#48605F'
rust='#94492E'
paper='#FBFAF5'
line='#BCC8BF'
light='#CBDBD7'
gold='#EDC487'
back='#122F32'
def put(x,y,label,font='Sans',sz=10,col=text,right=False):
    w=pdfmetrics.stringWidth(label,font,sz)
    xx=x-w if right else x
    assert xx>=0 and xx+w<W and 0<y<H, (label,x,y,w)
    c.setFillColor(HexColor(col))
    c.setFont(font,sz)
    c.drawString(xx,H-y,label)
    return w
def para(x,y,label,width,sz=10,height=14,font='Sans',col=muted):
    run=''
    for word in label.split():
        if pdfmetrics.stringWidth((run+' '+word).strip(),font,sz)>width:
            put(x,y,run,font,sz,col)
            y+=height
            run=''
        run=(run+' '+word).strip()
    if run: put(x,y,run,font,sz,col)
    return y
def rule(x,y,width,col=line):
    c.setStrokeColor(HexColor(col))
    c.setLineWidth(.55)
    c.line(x,H-y,x+width,H-y)
def link(x,y,w,h,url):
    if url:
        if isinstance(url,int):c.linkRect('', 'p'+str(url), (x,H-y-h,x+w,H-y),relative=0,thickness=0)
        else:c.linkURL(url,(x,H-y-h,x+w,H-y),relative=0,thickness=0)
def openpage(page,heading,title,summary):
    c.bookmarkPage('p'+str(page))
    c.addOutlineEntry(title,'p'+str(page),0,False)
    dark=page==1
    c.setFillColor(HexColor(back if dark else paper));c.rect(0,0,W,H,stroke=0,fill=1)
    put(M,37,'MONT-SAINT-MICHEL      /      CARNET PHOTOGRAPHIQUE', 'Bold',9,gold if dark else rust)
    put(W-M,37,heading,'Bold',9,light if dark else muted,True)
    rule(M,50,W-2*M,'#476365' if dark else line)
    if not dark:
        put(M,91,title,'Serif',26)
        end=para(M,115,summary,W-2*M,10.5,15)
        assert end<=131
    rule(M,H-52,W-2*M,'#476365' if dark else line)
    if not dark:
        put(M,H-29,'Sommaire','Bold',9,rust)
        link(M,H-42,70,18,1)
        if page<11:
            put(M+86,H-29,'Sources et licences','Bold',9,rust)
            link(M+86,H-42,110,18,11)
        put(329,H-29,'La photographie ouvre sa source.','Sans',8.4,muted)
    else:
        put(M,H-29,'Photographies de référence     /     Grande Rue et Châtelet','Sans',9,light)
    put(W-M,H-29,f'{page:02d}    /    11','Bold',9,gold if dark else text,True)
def photo(k,x,y,w,h):
    p=str(root/'photos'/f'{k}.jpg')
    a,b=ImageReader(p).getSize()
    sc=min(w/a,h/b)
    xp=x+(w-a*sc)/2
    c.drawImage(p,xp,H-y-b*sc,width=a*sc,height=b*sc)
    link(xp,y,a*sc,b*sc,rows[k]['url'])
    return b*sc
def lic(k):
    return rows[k]['licence'].replace('Public domain','Domaine public')
def credit(k,x,y,width,dark=False):
    s=rows[k]['auteur'].replace(' (talk)','')
    auth=f'{s}   /   {lic(k)}'
    z=min(8.4,width/pdfmetrics.stringWidth(auth,'Sans',1))
    u=put(x,y,auth,'Sans',z,light if dark else muted)
    link(x,y-12,u,16,rows[k]['licence_url'] or rows[k]['url'])
def head(k,x,y,w):
    lab=rows[k]['repere']
    idt=put(x,y,f'{index[k]:02d}','Bold',9.5,rust)
    sz=min(11.5,(w-24)/pdfmetrics.stringWidth(lab,'Bold',1))
    put(x+22,y,lab,'Bold',sz)
def block(k,x,y,w=277,h=208):
    ih=photo(k,x,y,w,h)
    top=y+ih
    head(k,x,top+18,w)
    bottom=para(x,top+36,rows[k]['lecture'],w,9.55,13)
    assert bottom<top+76,(k,bottom,top)
    credit(k,x,top+83,w)
def four(page,label,title,summary,keys):
    openpage(page,label,title,summary)
    for j,k in enumerate(keys):
        block(k,M+299*(j%2),158+(j//2)*316)
    c.showPage()
def three(page,label,title,summary,keys,extra):
    openpage(page,label,title,summary)
    k=keys[0]
    photo(k,M,154,396,297)
    head(k,448,168,164)
    y=para(448,190,rows[k]['lecture'],164,9.9,14)
    credit(k,448,y+21,164)
    rule(448,y+37,164)
    put(448,y+58,'À observer','Bold',10,rust)
    assert para(448,y+77,extra,164,10,14)<=450
    block(keys[1],M,477)
    block(keys[2],335,477)
    c.showPage()
def pair(page,title,summary,keys,extra):
    openpage(page,'CAPTURE 06     /     CHÂTELET',title,summary)
    for k,x in zip(keys,[M,335]):
        photo(k,x,159,277,418)
        head(k,x,596,277)
        end=para(x,617,rows[k]['lecture'],277,10,14)
        assert end<=661
        credit(k,x,683,277)
    rule(M,703,W-2*M)
    put(M,728,'Repère de lecture','Bold',10.5,rust)
    assert para(M,749,extra,W-2*M,10.4,14.5)<=775
    c.showPage()
def cover():
    openpage(1,'RÉFÉRENCES     /     30 VUES','Les murs de la montée','')
    put(M,114,'Les murs de la montée','Serif',35,paper)
    put(M,146,'De la Grande Rue au Châtelet','Sans',16.5,light)
    k=1461
    photo(k,298,185,314,429)
    put(298,636,'01    Au Pot de Cuivre, vue depuis le bas','Bold',10,paper)
    credit(k,298,653,305,True)
    put(M,198,'SIX CAPTURES DU FILM','Bold',9.3,gold)
    y=para(M,226,'Repérer les murets, comprendre leurs changements de niveau et suivre les passages derrière les parapets.',231,12.2,18,'Serif',paper)
    put(M,324,'Accès direct aux pages','Bold',10.2,light)
    for i,(lab,n) in enumerate([('Le mur de soutènement',2),('Les premiers paliers',3),('Le passage sous les maisons',4),('Les marches du jardin',5),('Le virage de la montée',6),('La porte du Châtelet',9)]):
        y=342+i*36.8
        rule(M,y,237,'#486064')
        put(M,y+23,f'0{i+1}','Bold',10,gold)
        put(M+28,y+23,lab,'Sans',10.2,paper)
        put(M+236,y+23,f'{n:02d}','Bold',9.2,light,True)
        link(M,y,237,35,n)
    rule(M,563,237,'#486064')
    put(M,588,'Sources et licences','Bold',10.4,gold)
    put(M+236,588,'11','Bold',9.2,light,True)
    link(M,566,237,32,11)
    rule(M,679,W-2*M,'#486064')
    put(M,700,'Lecture des photographies','Bold',10,gold)
    para(M,721,'Le carnet regroupe vingt vues Panoramax et dix photographies de Wikimedia Commons. Les repères correspondent aux secteurs du film. Les angles, les dates et la hauteur des prises de vue varient. Le grand angle déforme les lignes au bord de certaines images.',W-2*M,10.6,15,'Sans',light)
    c.showPage()
def angles():
    openpage(7,'CAPTURES 04 ET 05     /     CONTRECHAMPS','Des couronnements en pierre','La pierre de couverture suit le profil du palier. Les changements de pente laissent apparaître des joints, un léger débord et une face latérale plus sombre.')
    for k,x in [(341,M),(344,335)]:
        h=photo(k,x,154,270,360)
        head(k,x,532,270)
        end=para(x,551,rows[k]['lecture'],270,9.5,13)
        assert end<588
        credit(k,x,600,270)
    k=1190
    rule(M,615,W-2*M)
    photo(k,M,629,190,143)
    head(k,246,644,330)
    para(246,666,rows[k]['lecture'],350,10.4,15)
    credit(k,246,745,330)
    c.showPage()
def sources():
    openpage(11,'INDEX     /     30 PHOTOGRAPHIES','Photographies et licences','Chaque titre renvoie à la source du cliché et chaque licence à son texte. Les photographies conservent leurs licences d’origine. L’ordre suit les pages de ce carnet.')
    for x,lab in [(M,'VUE'),(65,'TITRE OU STATION'),(385,'AUTEUR'),(520,'LICENCE')]:
        put(x,159,lab,'Bold',8.4,rust)
    for j,k in enumerate(index):
        f=rows[k]
        y=180+j*17.9
        rule(M,y-12.5,W-2*M)
        put(M,y,f'{j+1:02d}','Bold',8.1,muted)
        if f['source']=='panoramax':
            title='Panoramax   /   '+f['vue']+'   ·   '+f['repere']
        else:
            title=f['titre']
        z=min(8.6,309/pdfmetrics.stringWidth(title,'Sans',1))
        assert z>7.0,(title,z)
        put(65,y,title,'Sans',z,text)
        link(65,y-11,313,15,f['url'])
        put(385,y,f['auteur'].replace(' (talk)',''),'Sans',8.4,text)
        put(520,y,lic(k),'Sans',8.2,rust)
        link(520,y-11,91,15,f['licence_url'] or f['url'])
    rule(M,708,W-2*M)
    end=para(M,728,'Les vues de thosam ont été prises le 14 juillet 2024. Les autres vues portent les dates du catalogue lorsqu’elles sont complètes. Les aperçus du projet ont été redimensionnés et recompressés en JPEG. Le carnet les présente en entier. Les auteurs, les liens et les empreintes des fichiers figurent dans lectures-passage.csv.',W-2*M,9.6,13)
    assert end<=773
    c.showPage()
def build(base,out):
    global root,rows,c,index
    root=out
    if base:
        import preuves
        preuves.main(base,out)
    with (out/'lectures-passage.csv').open(encoding='utf-8') as f:
        rows={int(r['id']):r for r in csv.DictReader(f)}
    (out/'photos').mkdir(parents=True,exist_ok=True)
    for k,f in rows.items():
        p=out/'photos'/f'{k}.jpg'
        if base:
            original=base.parent/f['chemin']
            p.write_bytes(original.read_bytes())
        if hashlib.sha256(p.read_bytes()).hexdigest()!=f['sha256']:
            raise ValueError(f"Empreinte incorrecte pour {p}")
    order=[1461,1545,1546,1533,1548,1550,1534,1551,1552,1553,1554,1555,1536,1556,1537,1557,1885,1463,1896,341,344,1190,1182,1189,1183,1188,1012,1442,1021,1016]
    index={k:i+1 for i,k in enumerate(order)}
    assert len(index)==30 and set(rows)==set(index)
    fonts=Path(os.environ.get('NOTO','/usr/share/fonts/truetype/noto'))
    for name,face in [('Serif','NotoSerif-Regular'),('Bold','NotoSans-Bold'),('Sans','NotoSans-Regular')]:
        pdfmetrics.registerFont(TTFont(name,str(fonts/(face+'.ttf'))))
    c=Canvas(str(out/'Carnet.pdf'),pagesize=(W,H),pageCompression=1,invariant=True)
    c.setTitle('Les murs de la montée · Mont-Saint-Michel')
    c.setAuthor('La Traversée · Étude des passages')
    c.setSubject('Repérage photographique de la Grande Rue au Châtelet')
    cover()
    four(2,'CAPTURES 01 ET 02     /     GRANDE RUE','Le mur de soutènement','La largeur de la rue se lit entre le jardin et les devantures. Depuis le sol, la maçonnerie de gauche masque en grande partie la terrasse supérieure.',[1545,1546,1533,1548])
    three(3,'CAPTURE 02     /     PREMIÈRES MARCHES','Le passage change de niveau','La montée se poursuit à gauche du pignon. Le retrait sur la droite donne accès à la maison à pans de bois en contrebas.',[1550,1534,1551],'Le parapet bas, la ferronnerie et le mur haut se trouvent à des niveaux distincts. La couverture de granit ne traverse pas les accès.')
    four(4,'CAPTURE 03     /     HAUT DE LA RUE','Du surplomb au jardin','Le mur de soutènement descend au niveau des fleurs. Les petits groupes de marches alternent avec des paliers de pavés clairs.',[1552,1553,1554,1555])
    four(5,'CAPTURES 04 ET 05     /     VOLÉES DU JARDIN','La volée et son portillon','La maçonnerie change à la naissance du grand escalier. Les piliers d’angle et les couvre-murs en dalles se distinguent du petit appareil de la ruelle.',[1536,1556,1537,1557])
    three(6,'CAPTURES 04 ET 05     /     CONTRECHAMPS','Le palier vu d’en haut','Les vues plongeantes distinguent le passage principal, le couloir voisin, les accès au jardin et leurs murs respectifs.',[1885,1463,1896],'Deux lignes de pierre parallèles peuvent délimiter un passage étroit. La vue d’en haut montre les ouvertures qu’il faut conserver.')
    angles()
    four(8,'CAPTURES 05 ET 06     /     BIFURCATION','La bifurcation sous les tours','Les vues de la voie basse expliquent la différence de niveau entre les deux chemins. Le film continue par l’escalier supérieur.',[1182,1189,1183,1188])
    pair(9,'Deux voies sous le Châtelet','Les photographies prises à des dates différentes montrent le même principe de séparation des circulations, avec un parapet étroit entre les deux voies.',[1012,1442],'Sur la voie de droite, on distingue les contremarches et les joints transversaux du parapet. À gauche, le chemin pavé rejoint les bâtiments plus bas.')
    pair(10,'L’arc et les tours','Le couronnement du mur et la porte se lisent sur plusieurs plans. La maçonnerie des tours est visible au-delà du premier arc.',[1021,1016],'La présence de lichen varie entre les parties hautes et les zones abritées. Les différences de lumière entre ces clichés limitent la comparaison directe des couleurs.')
    sources()
    c.save()
if __name__=='__main__':
    build(None if sys.argv[1]=='--local' else Path(sys.argv[1]),Path(sys.argv[2]))
