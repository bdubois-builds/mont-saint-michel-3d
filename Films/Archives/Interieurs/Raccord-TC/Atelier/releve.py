"""Feuille de terrain au format A4, utilisable au crayon ou dans un lecteur de formulaires."""
from dessins import *
import carnet as ca
from carnet import txt,box,seg,para,rond,trace,geom,mm,Canvas,HexColor,ink,teal,clay,slate,line,w
def faire():
    P=ca.P=Canvas(str(D/'Fiche-de-releve.pdf'),pagesize=(210*mm,297*mm),invariant=True)
    P.setTitle('Relevé du raccord • Promenoir et Trente-Cierges')
    def champ(k,x,y,a,h=7,s=False):
        P.acroForm.textfield(name=k,tooltip=k,x=x*mm,y=(297-y-h)*mm,width=a*mm,height=h*mm,fontName='Helvetica',
           fontSize=10,fillColor=HexColor('#F1F5F2'),borderWidth=0,textColor=HexColor(ink),maxlen=540 if s else 55,
           fieldFlags='multiline' if s else '')
    txt(13,15,'ABBAYE DU MONT-SAINT-MICHEL    /    RELEVÉ DE CONTRÔLE',8,'B',teal)
    txt(197,15,'A4     •     MÈTRES',8,'B',teal,'r')
    txt(13,27,'Du promenoir aux Trente-Cierges',20,'S')
    for i,(k,t,x,a) in enumerate([('date','Date',13,33),('operateur','Opérateur ou équipe',49,75),('instrument','Instrument et précision',127,70)]):
        txt(x,36,t,8,'B',slate);champ(k,x,38,a)
    pt=geom('Plan',13,47,184,58,150,[-16.5,-3.8,9.84,4.9])
    p=(-14.3328,.6503);q=(.16,.11)
    trace([pt(*p),pt(*q)],teal,.33,(1.2,.7))
    seuil=lignes('C')[0];ang=cp['C']['angle']
    def tableau(t):
        u=float(seuil[t])
        return cp['C']['x']-math.sin(ang)*u,cp['C']['y']+math.cos(ang)*u
    a,b=tableau('Limite_sud'),tableau('Limite_nord')
    for v in [a,b]:trace([pt(*v),pt(*q)],clay,.36)
    for v,t,c,i,j in [(p,'PR5',teal,-1,12),(a,'C sud',clay,-9,-8),(b,'C nord',clay,0,8),(q,'D',teal,3,-12),((6.68,.591),'G',teal,-1,10)]:
        X,Y=pt(*v);rond(X,Y,.81,c);seg(X,Y,X+i,Y-j,c,.21)
        txt(X+i,Y-j+(-1 if j>0 else 3),t,8,'B',c,'c')
    txt(13,109,'Plan au 1 / 150 à 100 %    •    Nord en haut    •    Le fût D est exclu du calage sur les piles.',8,'R',slate)
    txt(13,119,'01    /    Distances horizontales',11,'B')
    txt(197,119,'À +1,00 m au seuil C',8,'R',slate,'r')
    def table(y,items):
        for x,t in [(13,'Repères'),(91,'Modèle'),(112,'Mesure'),(140,'Écart¹'),(165,'Photo / croquis')]:
            txt(x,y,t,7.8,'B',slate)
        for i,(k,lib,n) in enumerate(items):
            z=y+3+9*i;seg(13,z-.85,197,z-.85,line,.16)
            txt(13,z+4.8,lib,8.7);txt(91,z+4.8,nb(n,3),8.7,'B',teal)
            for j,x,a in [('mes',112,26),('ecart',140,23),('photo',165,32)]:champ(k+'_'+j,x,z,a)
    table(126,[('pr5','PR5 → D, axe à axe',math.dist(p,q)),('porte','C, largeur entre tableaux',math.dist(a,b)),
       ('sud','Tableau sud de C → axe D',math.dist(a,q)),('nord','Tableau nord de C → axe D',math.dist(b,q)),
       ('fut','D, diamètre du fût hors base',.458),('seuil','G, largeur au-dessus du seuil',1.354)])
    txt(13,192,'02    /    Niveaux relatifs',11,'B');txt(197,192,'Zéro au sol de PR5 côté nord',8,'R',slate,'r')
    table(199,[('C','Sol à la porte C',0.),('D','Sol au nord de D',0.),('G','Sol au seuil G',0.),('palier','Palier haut vers les Chevaliers',1.86),('CH','Sol de la salle des Chevaliers',0.)])
    txt(13,253,'État des lieux, faits observés et incertitudes',8.6,'B');champ('Notes',13,255,184,18,True)
    para(13,279,'¹ Mesure moins modèle. Reporter les niveaux sur un même repère, avec contrôle de fermeture. Niveaux théoriques hors relief du dallage. Les valeurs de maquette servent à la comparaison et ne préjugent pas des mesures.',184,8.2,4.05,slate)
    P.showPage();P.save()
if __name__=='__main__':faire()
