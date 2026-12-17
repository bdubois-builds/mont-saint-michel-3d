from papier import *
frames=sorted((R/'Parcours').glob('Vue-*.jpg'))
assert len(frames)==12
noms=['Départ côté Saint-Pierre','Les maisons du haut','Après la Vieille Auberge','Le Mouton Blanc','La rue étroite','L’auberge','Les clés et la Sirène','Le coude des Lutins','Sous la passerelle','Face à la Poste','Le châtelet','Vers la cour du Boulevard']
d=Livre('Deroule','La caméra de la Grande Rue • 40 s',(1120,1064),1);d.n=1;t=d.texte
d.box(0,0,d.w,d.h,foret)
d.leg(40,37,'GRANDE RUE    /    V31     •     CAMÉRA DE DESCENTE',sauge)
t(40,81,'Quarante secondes vers la porte du Roy',33,'titre',blanc)
t(1080,77,'960 IMAGES   /   24 I/S',11.7,'fort',sauge,'d')
for i,(p,n)in enumerate(zip(frames,noms)):
    j=int(p.stem.split('-')[-1]);x=40+(i%3)*352;y=113+int(i/3)*222
    d.image(p,x,y,336,189)
    t(x,y+209,n,14,'titre',blanc)
    t(x+336,y+208,f'{(j-1)//24:02d} s + {(j-1)%24:02d} i',10.8,'fort',sauge,'d')
    d.box(x+8,y+8,47,21,foret if not 505<=j<=612 else argile)
    t(x+31,y+22,str(j).zfill(3),10,'fort',blanc,'c')
d.ligne(40,1006,1080,1006,'#537276')
t(40,1036,'Images directement calculées dans Descente.blend. Les repères rouille signalent les vues incluses dans le court extrait.',12.4,'texte',blanc)
d.fin()
