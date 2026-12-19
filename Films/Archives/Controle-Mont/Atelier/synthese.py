"""Données de la feuille de route. Les noms d'îlots sont ceux du carnet du Mont."""
import csv,json,collections
import numpy as np
from scipy.ndimage import gaussian_filter
from pathlib import Path
from PIL import Image
def rows(n):return list(csv.DictReader(open(n+'.csv')))
def save(name,rows):
 with open(name+'.csv','w',newline='')as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def note(g):
 if int(g['collisions']):
    return '01 • Rencontre en volume' if float(g['degagement'])>.65 else '02 • Vérifier le recouvrement partiellement masqué'
 if float(g['cumul_m'])>=5 and float(g['jeu_median'])<=.16 and float(g['dz_median'])<=.4 and float(g['degagement'])>.65:
    return '03 • Examiner la double ligne depuis le chemin'
 if int(g['mixte']):return '04 • Examiner le raccord de générations différentes'
 if float(g['jeu_median'])<0:return '05 • Relire les niveaux au changement de pente'
 return '06 • Conserver en observation'
def synthese():
 axes={p['cle']:p for p in rows('axes-M')}
 def ident(p):
    a=axes[p]
    return sorted([tuple(a[i]for i in k)for k in ['xy','uv']])
 orig=rows('contacts-A');suiv=rows('contacts-M')
 def cle(p):return p['a'],p['b']
 releve={cle(p)for p in suiv}
 avant={cle(p) for p in orig}
 assert not releve-avant and len(avant-releve)==111
 for p in suiv:
    p['meme_axe_xy']=int(ident(p['a'])==ident(p['b']))
 save('axes-confondus',[p for p in suiv if p['meme_axe_xy']])
 save('ecartees-jardin',[p for p in orig if cle(p)not in releve])
 g=rows('bilan-M')
 prior=[]
 for t in g:
    pp=[p for p in suiv if p['id']==t['id']]
    choix=max(pp,key=lambda p:(float(p['collision_m2']or 0),float(p['longueur'])))
    prior.append(dict(priorite=note(t),id=t['id'],point_x=choix['x'],point_y=choix['y'],face_A=choix['a'],face_B=choix['b'],
        recouvrements_3D=t['collisions'],axes_XY_identiques=sum(p['meme_axe_xy']for p in pp),jeu_median_m=t['jeu_median'],exposition=t['degagement']))
 save('priorites',sorted(prior,key=lambda p:(p['priorite'],-int(p['recouvrements_3D']))))
 print(collections.Counter(q['priorite'] for q in prior))
 # Signatures de régression indépendantes des numéros d'îlots.
 alarmes={k:[]for k in ('collision','axe','double')}
 for p in suiv:
    a,b=sorted([p['a'],p['b']])
    if p['collision']=='1':alarmes['collision'].append([a,b])
    if p['meme_axe_xy']:alarmes['axe'].append([a,b])
    if float(p['jeu'])<.16 and float(p['dz'])<.4 and float(p['longueur'])>.5:alarmes['double'].append([a,b])
 for v in alarmes.values():v.sort()
 Path('seuils.json').write_text(json.dumps(alarmes,indent=1)+'\n')
 rep=rows('ecarts')
 ims=np.loadtxt(Path(__file__).parent/'Sources'/'Trajet.csv',delimiter=',',skiprows=1)
 trajet=[]
 for n in ['L01','L02','L03']:
    p=next(r for r in rep if r['id']==n)
    dist=np.hypot(ims[:,4]-float(p['x']),ims[:,5]-float(p['y']))
    j=int(dist.argmin());assert j>0 and j<len(ims)-1
    trajet.append(dict(zone=n,image_V25=int(ims[j,0]),distance_xy_m=round(dist[j],2)))
 save('trajet',trajet)
 meta=json.load(open('controle.json'))
 d=dict(version='V39 et jardin sud de la PR 38',controle=meta['compte'],geometries_repetees=dict(collections.Counter(p[0].split('.')[0] for p in meta['objets'])),coincidences_sens=dict(collections.Counter(p[-1]for p in meta['faces'])),axes=len(axes),zones=len(g),comparaisons=len(suiv),paires_anciennes=sum(p['collision']!=''for p in suiv),memes_axes=len(alarmes['axe']),collisions=len(alarmes['collision']),zones_murs=collections.Counter(s['diagnostic']for s in g),priorites=collections.Counter(q['priorite']for q in prior),groupes_laser=len(rep),sur_deux_bandes=sum(int(p['confirmation'])for p in rep))
 Path('indicateurs.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
 print(d)
def fond():
 z=np.load('jardin.npz')['z'][::-1].astype('f')*.01
 y,x=np.gradient(gaussian_filter(z,1.35))
 light=np.clip((.087-.62*x-.54*y)/np.sqrt(.01+x*x+y*y),-1,1)
 l=193+np.clip(2*(z-10),0,26)+36*light
 c=np.array([l-8,l-3,l-7]).transpose(1,2,0)
 c[z<6]=[225,234,230]
 c[z<4.39]=[213,226,223]
 Image.fromarray(c.clip(0,255).astype('uint8')).resize((1600,1500),Image.Resampling.LANCZOS).save('fond.jpg',quality=94)
if __name__=='__main__':synthese();fond()
