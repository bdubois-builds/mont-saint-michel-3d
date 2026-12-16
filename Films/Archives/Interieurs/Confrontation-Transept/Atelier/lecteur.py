"""Lecteur local. Une seule transformation par coupe, sans ajustement local."""
from donnees import *
from base64 import b64encode
data={}
for k in ('T478','G341'):
    g=G[k]
    l,y,r,b=g['cadre']
    c={}
    for z in ['TC','SM']:
        points=[repere(k,z,t) for t in ('haut','cle','bas')]
        c[z]=dict(pts=points,h=g[z]['etage'],m=formatfr(valeur(k,z)['lecture_m']))
    data[k]=dict(w=r-l,h=b-y,p=champs(k),ctrl=c,img=b64encode((D/'Documents'/(k+'.jpg')).read_bytes()).decode())
def chiffre(m):return f"{m:.3f}".rstrip('0').rstrip('.')
def path(pol):
    q=[]
    for ln in pol:
        if len(ln)<2:continue
        pts=[]
        for n,z in ln:
            a=chiffre(-n)+','+chiffre(80.61-z)
            if not pts or pts[-1]!=a:pts.append(a)
        if len(pts)>1:q.append('M'+' '.join(pts))
    return ''.join(q)
paths={k:[path(g['dalle']),path(g['TC']+g['SM']),path(g['reins'])] for k,g in contours().items()}
src=(D/'Atelier/lecteur.html').read_text(encoding='utf-8')
js=json.dumps(dict(sheets=data,paths=paths,mes=tab('Blender')),separators=(',',':'),ensure_ascii=False)
(D/'Comparer.html').write_text(src.replace('/*DATA*/',js),encoding='utf-8')
