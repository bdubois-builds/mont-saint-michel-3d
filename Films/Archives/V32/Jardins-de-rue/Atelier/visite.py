"""Générer un carnet autonome. Les seuls liens externes sont les sources et les licences."""
from guide import *
import base64
def data(f,w=896,q=91):
    return 'data:image/jpeg;base64,'+base64.b64encode(jpg(f,w,q)).decode()
def source(n):
    q=photos[n]
    return [n,q['auteur'],q['licence'],q['url'],q['conditions'] or q['url'],data(photo(n),1024,85),q['titre']]
visite=[dict(i=i,t=t,s=s,refs=[source(k) for k in ids.split()],avant=data(png('Avant',i)),apres=data(png('Apres',i)),focale=round(float(poses[i-1]['focale']),1))for i,t,ids,s in stations]
html=(D/'Atelier'/'visite.modele.html').read_text()
(D/'Visite.html').write_text(html.replace('@@VUES@@',json.dumps(visite,ensure_ascii=False).replace('<',r'\u003c')))
