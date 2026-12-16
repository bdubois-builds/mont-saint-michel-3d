import hashlib,csv,sys
from pathlib import Path
D=Path(__file__).resolve().parents[1]
def table(f):
    with f.open(encoding='utf-8-sig') as fd:return list(csv.reader(fd))[1:]
def sha(k):return hashlib.sha256((D/'Documents'/(k+'.jpg')).read_bytes()).hexdigest()
def creer(a):
    res=[]
    ver={r[0]:r[3] for r in table(a/'Atlas'/'Provenance.csv')}
    for k,t,u,dr,lien,chemin,_ in table(a/'Atlas'/'Bibliographie.csv'):
        if k not in ('B1','D137','D148','G392','C16','C17'):continue
        if k=='B1':t='Plan général des étages supérieurs, 15 novembre 1833. Titre lu sur la feuille. La notice collective Gallica réunit deux feuilles, dont les souterrains. BnF, ark:/12148/btv1b53027695g.'
        assert sha(k)==ver[k];res.append([k,t,u,dr,'',lien,chemin,sha(k)])
    for r in table(a/'Niveaux-Nord'/'Sources.csv'):
        if r[0] in ('T478','G341'):assert sha(r[0])==r[-1];res.append(r)
    for k,f,info in zip(('C18','C19'),(a/'etude'/'sources.txt').read_text().splitlines(),('transversale','longitudinale')):
        res.append([k,'Corroyer 1877, fig. '+k[1:]+', coupe '+info+' du Mont','Édouard Corroyer','Domaine public. Édition de 1877.','','','https://github.com/bdubois-builds/mont-saint-michel-3d/blob/3c507bebe149a87ebbd07fc6e36aaa7b63b90737/'+f,sha(k)])
    assert len(res)==10
    with (D/'Sources.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['Cote','Document','Auteur','Droits déclarés','Licence','Notice','Provenance','SHA-256']);w.writerows(res)
    with (D/'Notices-POP.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['Cote POP','Titre','Photographie','Dessin','Date notice','Notice','Consultation'])
        for r in table(a/'etude'/'records.csv'):
            if r[1] in ['APMDP051504','APMDP051505','AP08R00359','AP66N00019','AP66N00020']:
                w.writerow([r[i] for i in (1,2,4,5,6,8)]+['Tirage, reproduction ou projet. Vérification du contexte, aucune mesure. Ministère de la Culture, Mémoire.'])
if len(sys.argv)>1:creer(Path(sys.argv[1]))
r=table(D/'Sources.csv')
assert len(r)==10 and all(sha(z[0])==z[-1] for z in r)
print('Dix fac-similés contrôlés, cinq notices POP documentées.')
