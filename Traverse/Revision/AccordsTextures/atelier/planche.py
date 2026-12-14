"""Une planche de lecture en PNG. Les six PNG Blender originaux restent intacts."""
from io import BytesIO
import fitz
import livret as l
from livret import R,tx,rect,crop,im,trait,ink,bg,gold,slate,terr
l.W,l.H=1040,945
flux=BytesIO()
l.c=l.canvas.Canvas(flux,pagesize=(l.W,l.H))
rect(0,0,l.W,l.H,bg)
rect(0,0,l.W,87,ink)
tx(30,28,'MONT-SAINT-MICHEL     /     L’ABBAYE',11,'b',gold)
tx(29,66,'Les textures des façades',34,'r',bg)
tx(1010,62,'BLENDER 4.5     /     CYCLES',11,'b',gold,'d')
for n,(x,t)in enumerate([(30,'Avant'),(526,'Après')]):
    tx(x,122,t,22,'r')
    tx(x+484,121,['ARCHES EXTÉRIEURES','TEXTURES HARMONISÉES'][n],10.5,'b',slate,'d')
vues=[
    (13,(0,30,648,291),'Cloître ouest','Les assises du triplet et le grain des moulures','Lumière du projet'),
    (19,(0,0,648,291),'Beffroi','Les nuances du granite et la patine des fûts','Soleil au nord-est'),
    (25,(1,0,518,233),'Réfectoire','Le gris du toit et les reflets des vitrages bas','Lumière du projet')]
for i,(n,zone,titre,leg,soleil)in enumerate(vues):
    y=137+263*i
    for x,d in zip((30,526),('temoin-nord','soleil')if n==19 else ('avant','apres')):
        crop(im(n,d),x,y,484,218,zone)
    tx(30,y+241,'%02d    /    '%n+titre.upper(),11,'b',terr)
    tx(210,y+242,leg,14,'s',ink)
    tx(1010,y+241,soleil,12,'s',slate,'d')
trait(30,922,980)
tx(30,937,'Pour chaque paire, la caméra et l’exposition sont identiques. Les détails sont cadrés sur les rendus de contrôle.',10.5,'s',slate)
l.c.showPage()
l.c.save()
doc=fitz.open(stream=flux.getvalue(),filetype='pdf')
doc[0].get_pixmap(matrix=fitz.Matrix(1.25,1.25)).save(str(R/'Avant-apres.png'))
