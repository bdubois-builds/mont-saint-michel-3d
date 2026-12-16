"""Une traversée continue de l'ancien vestibule vers l'autel. Coordonnées locales en mètres."""
from metier import *
from pathlib import Path
import csv
repères=[(0,'Vestibule'),(4,'Seuil ouest'),(8,'Colonne'),(13,'Arc rampant'),(19,'Entrée de la chapelle'),(26,'Doubleau'),(31,'Sanctuaire')]
def animer(s,x,rep,camera):
    chemin=[(-5.026,2.239,1.457),(-3.852,2.008,1.48),(-2.456,1.743,1.54),(-1.305,1.532,1.538),(-.132,1.358,1.513),(1.199,1.284,1.526),(2.38,1.259,1.527),(3.824,1.028,1.507),(5.385,.778,1.52),(6.665,.618,1.512),(7.369,.004,1.562),(8.666,-.567,1.612),(10.07,-.727,1.663),(11.421,-.907,1.675),(12.442,-1.206,1.634),(13.148,-1.391,1.605),(13.59,-1.518,1.585)]
    directions=[(1,-.21,.047),(1,-.23,.033),(1,-.31,.074),(1,-.584,.31),(1,-.559,.453),(1,-.284,.227),(1,-.124,.047),(1,-.15,.011),(1,-.207,.027),(1,-.358,.117),(1,-.302,.194),(1,-.185,.268),(1,-.122,.206),(1,-.173,.119),(1,-.16,.097),(1,-.181,.081),(1,-.197,.071)]
    def interpole(seq,r):
        j=min(len(seq)-2,int(r));q=r-j
        a,b,c,d=(V(seq[max(0,min(j+k,len(seq)-1))]) for k in (-1,0,1,2))
        return b+(c-a)*(.5*q)+(2*a-5*b+4*c-d)*(.5*q*q)+(-a+3*b-3*c+d)*(.5*q**3)
    g=camera(x,rep,'Parcours • Du vestibule à l’autel',chemin[0],chemin[1],22)
    s.frame_start=1;s.frame_end=32*24;s.camera=g
    for j,label in repères:s.timeline_markers.new(label,frame=1+24*j)
    with (Path(__file__).resolve().parents[1]/'Trajectoire.csv').open('w',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['Image','Temps_s','X','Y','Z','Dx','Dy','Dz'])
        for k in range(1,769):
            r=16*(k-1)/767
            p=interpole(chemin,r);d=interpole(directions,r).normalized()
            g.location=p;g.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
            for key in ['location','rotation_euler']:g.keyframe_insert(data_path=key,frame=k)
            w.writerow([k,*[round(a,6) for a in ((k-1)/24,*p,*d)]])
    s.frame_set(1)
