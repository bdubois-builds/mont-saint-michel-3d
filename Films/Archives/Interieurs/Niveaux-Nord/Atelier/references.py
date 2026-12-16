"""Compilateur de références, avec les registres Atlas, Hôtes et Raccord-TC comme entrées optionnelles."""
import hashlib,csv,sys
from pathlib import Path
d=Path(__file__).resolve().parents[1]
def table(f):
    with f.open(encoding='utf-8-sig') as fd:return list(csv.reader(fd))[1:]
def sha(k):return hashlib.sha256((d/'Sources'/(k+'.jpg')).read_bytes()).hexdigest()
def creer(a):
    res=[]
    ver={r[0]:r[3] for r in table(a/'Atlas'/'Provenance.csv')}
    for k,t,u,dr,lien,chemin,_ in table(a/'Atlas'/'Bibliographie.csv'):
        if k in ('C58','C59','G134'):
            assert sha(k)==ver[k];res.append([k,t,u,dr,'',lien,chemin,sha(k)])
    for k,t,u,dr,lic,lien,role,chemin,h,x in table(a/'Raccord-TC'/'Sources.csv'):
        if k in ('T478','G341','C31'):
            assert sha(k)==h;res.append([k,t,u,dr,lic,lien,chemin,sha(k)])
    for r in table(a/'Hotes'/'References.csv'):
        if r[1] in ('H017','H031'):
            k=r[1];res.append([k,r[2],r[3],r[4],r[7],r[6],'Original Wikimedia Commons. Cadrage au carnet uniquement.',sha(k)])
    assert len(res)==8
    with (d/'Sources.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['Cote','Document','Auteur','Droits déclarés','Licence','Notice','Provenance','SHA-256']);w.writerows(res)
if len(sys.argv)>1:creer(Path(sys.argv[1]))
r=table(d/'Sources.csv');assert len(r)==8 and all(sha(i[0])==i[-1] for i in r)
print('Sources vérifiées',len(r))

