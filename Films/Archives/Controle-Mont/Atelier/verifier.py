"""Comparer des contrôles de même version avec des identifiants de faces inchangés."""
import csv,sys,json
from pathlib import Path
def verifier(avant,apres):
 def liste(p):return {g:{tuple(k) for k in a} for g,a in json.loads((p/'seuils.json').read_text()).items()}
 def axes(p):return {r['cle']:r['ouvrage'] for r in csv.DictReader(open(p/'axes-M.csv'))}
 a,b=liste(avant),liste(apres)
 A,B=axes(avant),axes(apres)
 assert a.keys()==b.keys()=={'collision','axe','double'}
 if not A or not B or len(A.keys()&B.keys())<.9*len(A) or any(A[k]!=B[k]for k in A.keys()&B.keys()):
    raise ValueError('Référentiel modifié. Refaire la correspondance des faces avant validation.')
 if A.keys()!=B.keys():print('Inventaire modifié. Relire aussi les faces ajoutées et retirées.')
 for g in a:
    print(g,'retirés',len(a[g]-b[g]),'nouveaux',len(b[g]-a[g]))
    for c in sorted(b[g]-a[g]):print('  +',*c)
 return int(any(b[k]-a[k] for k in a))
if __name__=='__main__':sys.exit(verifier(*map(Path,sys.argv[1:])))
