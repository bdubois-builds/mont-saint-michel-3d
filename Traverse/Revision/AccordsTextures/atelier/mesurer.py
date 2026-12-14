"""Comparer des plages fixes sur les deux sorties sRVB de Cycles."""
from album import D,R,lire,enregistrer
from PIL import Image
import numpy as np

# Absolu, origine en haut à gauche, extrémité droite et basse exclues.
ZONES={
    'assises':(14,150,15,430,52),
    'moellons':(14,315,249,382,421),
    'toit du réfectoire':(25,42,5,388,54),
    'front du beffroi':(19,85,1,530,43),
    'culée de gauche':(29,45,40,79,181),
}
def region(f,b):
    x,y,u,v=b
    with Image.open(f)as im:
        assert u<=im.width and v<=im.height
        a=np.asarray(im,dtype=float)[y:v,x:u,:3]
    e=a/255.
    src=np.where(e<=.04045,e/12.92,((e+.055)/1.055)**2.4)
    gris=src@np.array([.2126,.7152,.0722])
    return dict(luminance=round(float(gris.mean()),6),chroma=round(float(np.ptp(a,axis=2).mean()),3),
        bleu_moins_rouge=round(float((a[:,:,2]-a[:,:,0]).mean()),3),moyenne_rgb=np.round(a.mean(axis=(0,1)),3).tolist())
def evaluer():
    report={'plages':{},'methode':'Luminance moyenne après linéarisation sRVB, pondération 0.2126 / 0.7152 / 0.0722. Chroma = moyenne de max(R,V,B) – min(R,V,B), sur 255. Coordonnées x0 y0 x1 y1 depuis le coin supérieur gauche, fin exclue.'}
    for nom,(n,*b) in ZONES.items():
        v=report['plages'][nom]=dict(vue=n,rectangle=b)
        for dr in (['avant','apres','temoin-nord','soleil'] if n==19 else ['avant','apres']):
            if (R/dr).exists():
                v[dr]=region(next((R/dr).glob(f'{n:02d}-*.png')),b)
    for dr in ['avant','apres']:
        m=report['plages']
        report['ecart_ouest_'+dr]=round(abs(m['assises'][dr]['luminance']-m['moellons'][dr]['luminance']),6)
    enregistrer(D/'plages.json',report)
    return report
if __name__=='__main__':
    print(evaluer())
