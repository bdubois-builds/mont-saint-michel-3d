"""Lire les mesures de la fiche, sans enregistrer les noms ni modifier le document."""
from pathlib import Path
import csv, math, argparse, fitz, sys
from dessins import lignes,cp
def lire(f):
    with (fitz.open(f) if isinstance(f,(str,Path)) else fitz.open(stream=f,filetype='pdf')) as doc:
        val={a.field_name:a.field_value or '' for p in doc for a in p.widgets()}
    if len(val)!=37:raise ValueError("Il faut la fiche originale avec ses 37 champs actifs.")
    def nombre(t):
        s=val[t+'_mes'].strip().replace(',','.').replace('−','-')
        if not s:return None
        v=float(s)
        if not math.isfinite(v):raise ValueError(t)
        return v
    return {x[:-4]:nombre(x[:-4]) for x in val if x.endswith('_mes')}
def rapport(v):
    a=cp['C'];b=cp['D']
    def largeur(k):return float(lignes(k)[0]['Largeur_1m'])
    def distance(k):
        u=float(lignes('C')[0][k])
        return math.hypot(b['x']-a['x']+math.sin(a['angle'])*u,b['y']-a['y']-math.cos(a['angle'])*u)
    att=dict(pr5=math.hypot(b['x']+14.3328,b['y']-.6503),porte=largeur('C'),sud=distance('Limite_sud'),nord=distance('Limite_nord'),fut=.458,seuil=largeur('G'),C=0,D=0,G=0,palier=1.86,CH=0)
    for k in att:
        if k in ['pr5','porte','sud','nord','fut','seuil'] and v[k]!=None and v[k]<=0:raise ValueError('Distance invalide pour '+k)
    w,l,r=(v[k] for k in ['porte','sud','nord'])
    if None not in (w,l,r):
        if abs(l-r)>=w or l+r<=w:raise ValueError('Les deux diagonales et la largeur C ne forment pas un triangle.')
        y=(l*l-r*r)/(2*w);x=math.sqrt(max(0,l*l-(y+w/2)**2))
        print('Centre du fût par rapport au milieu des deux tableaux de C, dans les axes de la porte mesurée.',file=sys.stderr)
        print('Vers la salle %.3f m, vers le tableau nord %+.3f m.'%(x,y),file=sys.stderr)
    return [[k,v[k],round(att[k],4),round(v[k]-att[k],4)] for k in att if v[k] is not None]
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('fiche',type=Path)
    res=rapport(lire(parser.parse_args().fiche))
    w=csv.writer(sys.stdout,lineterminator='\n');w.writerow(['Repere','Mesure_m','Modele_m','Mesure_moins_modele_m']);w.writerows(res)
