"""Intersection des maillages réels. Coupe horizontale en coordonnées (-N, E), verticale (-N, Z)."""
from axes import *
from section import coupe
def groupe(n,k):
    if n==A:return 'Dalle'
    if n.startswith('TC •'):return 'TC'
    if n.startswith(('SM •','CR • SM •')):return 'SM'
    if n.startswith('CR • ') and 'NS •' not in n:return 'Gros'
    if k=='Enveloppe':return 'Peau'
    if k=='Detail':return 'Mobilier'
    return 'Bati'
def main():
 plans={'Bas':(2,73.042),'Haut':(2,82.142),'Axe':(0,0.),'Est':(0,2.55),'Ouest':(0,-2.65),'Baies':(0,-.55),'TC':(1,12.726),'SM':(1,-12.303)}
 r={'Bas':(-23,-9,23,10),'Haut':(-23,-9,23,10),'Axe':(-24,68.4,24,104),'TC':(-11,68.4,10,91)}
 so={p:[] for p in plans}
 for i,n,k,m,c,t in R:
    g=groupe(n,k)
    if g=='Mobilier' or 'banc' in n.lower() or n.startswith(('Atmosphère','TC • Autel','TC • Vierge','SM • Autel','SM • Croix','SM • Garde-corps','Frise ','Colonnette ','Corbeille ')):continue
    v,tri=geo(i)
    for key,(j,val) in plans.items():
        if j==2:rect=r[key];xy=(1,0)
        elif j==0:rect=r['Axe'];xy=(1,2)
        else:rect=r['TC'];xy=(0,2)
        x,y,u,z=rect
        if j!=1:rect=(-u,y,-x,z)
        if v[:,xy[0]].min()>rect[2] or v[:,xy[0]].max()<rect[0]:continue
        pol=coupe(v,tri,j,val,xy,rect)
        if not pol:continue
        if j!=1:pol=[[[-s,t] for s,t in path] for path in pol]
        so[key].append([g,n,pol])
 print([(k,len(o),sum(len(p) for g,n,L in o for p in L)) for k,o in so.items()])
 (p/'Coupes.json').write_text(json.dumps(dict(plans=plans,vers_croisee=U.tolist(),depuis_blender=(U@json.loads((cache/'HT.json').read_text())).tolist(),traces=so),separators=(',',':'),ensure_ascii=False))
if __name__=='__main__': main()
