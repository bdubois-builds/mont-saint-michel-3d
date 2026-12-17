"""Synchroniser les mesures et les nuances de Comparer.html sans requêtes réseau."""
from resultats import *
p=d/'Comparer.html'
stat=elevation()
m={}
for vue,lin,canal in [('Mont','Y','mont'),('Ciel','Ysans','ciel'),('Pierre','Ydiff','diffus')]:
    a=m[vue]=[]
    for k in ['pointe_bas','au_joint','fleuron','pointe_bas','pointe_fut']:
        z=stat['avant'][k]
        a.append(dict(v=[stat[t][k][lin]for t in stat],c=[[int(n) for n in ouvrir(t)['zones'][z[l]][canal]] for t in stat for l in ['haut','bas']]))
assert all(len(x)==5 for x in m.values())
s=p.read_text().splitlines()
line=next(i for i,l in enumerate(s) if l.startswith('const mesures='))
s[line]='const mesures='+json.dumps(m,separators=(',',':'))
p.write_text(chr(10).join(s)+chr(10))
