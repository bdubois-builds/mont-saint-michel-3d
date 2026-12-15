"""Carton du film redessiné pour la sortie Scope."""
from PIL import Image, ImageFont, ImageDraw
from pathlib import Path
import sys
file=sys.argv[1] if len(sys.argv)>1 else '/usr/share/fonts/opentype/urw-base35/P052-Roman.otf'
k=3
image=Image.new('RGB',(2560*k,1072*k),(3,5,9))
draw=ImageDraw.Draw(image)
def ligne(texte,t,b,espacement,couleur):
    font=ImageFont.truetype(file,k*t)
    advance=[font.getlength(g)+k*espacement for g in texte]
    x=(image.width-sum(advance)+k*espacement)/2
    for g,w in zip(texte,advance):
        draw.text((x,k*b),g,fill=couleur,font=font,anchor='ls')
        x+=w
ligne('MONT-SAINT-MICHEL',122,508,17,(249,236,213))
ligne('Entre la pierre et la lumière',64,641,4,(229,204,173))
image.resize((2560,1072),Image.Resampling.LANCZOS).save('carton.png')
