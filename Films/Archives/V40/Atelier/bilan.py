"""Contrôle de conservation et de non-régression après la dépose V40."""
from garde import controle
from prepare import *
v40=np.loadtxt(mes/'restants.txt')
K={int(i)for g in table('lots.csv')for i in g['sources'].split()}
preserved=raw[~np.isin(raw[:,0],list(K))]
assert v40.shape==preserved.shape and abs(preserved[:,1:]-v40[:,1:]).max()<.000002
old,_=controle(raw);residu,_=controle(v40)
print('Avant',Counter(k[0]for k in old.elements()),'après',residu.total())
assert not residu
d=table('decisions.csv')
print(Counter(r['reprise']for r in d))
for z in ('M12','M63','M57','M03','M02','M01'):
 print(z,Counter(r['reprise']for r in d if r['id']==z),sum(r['collision']=='1' for r in d if r['id']==z))
assert all(r['reprise']=='réunion' for r in d if r['collision']=='1')
print('diagnostic complet',len({r['id']for r in d}),len(d))
