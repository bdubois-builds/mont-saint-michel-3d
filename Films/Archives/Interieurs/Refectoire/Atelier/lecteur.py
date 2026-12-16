"""Visite annotée portable. Pas de dépendance réseau, les images sont incorporées."""
from points import *
from html import escape
import csv
import base64
catalogue=galerie()
def projeter(k):
    # Même orientation des six volets. L'échelle est recalculée en mètres.
    a,b,c,d=limites(k)
    z=min(480/(c-a),364/(d-b))
    x0=274-z*(a+c)/2
    y0=200+z*(b+d)/2
    def mp(x,y,*_):return round(x*z+x0,2),round(y0-y*z,2)
    def coords(pt):return '%g,%g'%mp(*pt)
    p=plans[k]
    fond=''.join('M'+'L'.join(map(coords,poly))+'Z' for poly in p['section'])
    code=[f'<path fill-rule="evenodd" d="{fond}" fill="#4a605b" stroke="#4a605b" stroke-width=".62"/>']
    def trajet(n):
        debut=p['debut']
        return 'M'+'L'.join(coords(camera[i-1]) for i in (*range(debut,n,5),n))
    vue=trajet(p['fin'])
    code.extend([f'<path d="{vue}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linejoin="round"/>' for c,w in [('#fffdf6',7.6),('#8caca4',3.5)]])
    code.append(f'<path id="parcours{k}" d="{vue}" fill="none" stroke="#a54c24" stroke-width="3.65" stroke-linecap="round" stroke-linejoin="round"/>')
    for n,(t,x) in catalogue.items():
        if zone(n)!=k:continue
        u,v=mp(*camera[n-1])
        code.append(f'<g class="station" data-n="{n}" transform="translate({u} {v})"><title>{temps(n)} · {escape(t)}</title><circle r="4.1" fill="#123e37" stroke="#fffdf7" stroke-width="1.6"/><circle r="8.85" fill="transparent"/></g>')
    echelle=round(10*z,2)
    code.append(f'<g transform="translate(22 407)" fill="#435750"><path d="M0 -7V0H{echelle}V-7M{echelle/2} 0V-4" fill="none" stroke="currentColor" stroke-width="1.5"/><text x="{echelle+10}" y="3" font-size="14">10 m</text></g>')
    return '<g id="plan'+str(k)+'" style="display:none">'+''.join(code)+'</g>',mp,trajet
svgs=[projeter(k) for k in range(6)]
def photo(n,t,texte):
    k=zone(n);svg,mp,trajet=svgs[k];a=camera[n-1]
    src=26 if n in photos else 25 if n<=3793 else 24 if n<=5617 else 23
    return dict(id=n,title=t,note=texte,time=temps(n),act=k,src=src,
                origin=n-{26:0,25:2208,24:3792,23:5616}[src],
                point=mp(*a),altitude=round(a[2]+70.35,2),yaw=round(-math.degrees(a[3]),2),rail=trajet(n),
                image='data:image/jpeg;base64,'+base64.b64encode(image(n).read_bytes()).decode('ascii'))
vues=[photo(n,*r) for n,r in catalogue.items()]
metres=[0.]
for a,b in zip(camera,camera[1:]):metres.append(metres[-1]+math.dist(a[:3],b[:3]))
for v in vues:v["metres"]=round(metres[v["id"]-1],3)
nav=''.join(f'<button data-act="{k}"><span>0{k+1}</span> {escape(t)}</button>' for k,t in enumerate(groupes))
html=(R/'Atelier'/'lecteur.html').read_text()
positions=sorted(set(range(0,len(camera),5))|{n-1 for n in catalogue}|{len(camera)-1})
profil='M'+'L'.join('%.2f %.2f'%(10+720*i/(len(camera)-1),12+(80-70.35-camera[i][2])*3.4) for i in positions)
html=html.replace('%%PROFIL%%',profil)
html=html.replace('%%NAV%%',nav).replace('%%PLANS%%',''.join(r[0] for r in svgs)).replace('%%IMAGES%%',json.dumps(vues,ensure_ascii=False,separators=(',',':'))).replace('%%ETAPES%%',json.dumps(intitules,ensure_ascii=False))
with (R/'References.csv').open(encoding='utf-8-sig') as f:
    ref=next(r for r in csv.DictReader(f) if r['Repère']=='H031')
for tag,path in [('%%REFERENCE%%',R/ref['Extrait']),('%%CALAGE%%',R/'Comparaison-H031.jpg')]:
    html=html.replace(tag,'data:image/jpeg;base64,'+base64.b64encode(path.read_bytes()).decode('ascii'))
html=html.replace('%%NOTICE%%',escape(ref['Notice'],quote=True)).replace('%%LICENCE%%',escape(ref['Licence'],quote=True))
(R/'Parcours.html').write_text(html)
print(len(vues),'photogrammes, six plans')
