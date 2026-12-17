"""Recouper les tableaux et contrôler la livraison locale après fabrication."""
from guide import *
import math,hashlib
from collections import defaultdict
def point(r,i='xyz'):return tuple(float(r[k]) for k in i)
def somme(path):
    with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
reg=table('Controle-Ensemble')
rapport=table('Controle-Mont-V33')
for m in ('Controle-Terrasses','Controle-Mont-V33'):
    t=table(m)
    assert t['empreinte_maillages']==reg['empreinte_maillages']
    assert t['angles']==len(poses)==len(stations)
    assert not t['absentes'] and t['appuis']['mesures']==len(lire('Racines'))
    assert t['appuis']['ecart_max_m']<.002
    for trajet,b in t['vols'].items():
        assert b['poses']==len(lire('Degagements-'+m[9:]+'-'+trajet))
        assert not b['intersections']
        assert b['minimum_plafonne_5m']>.22
assert len(lire('Maillages'))==rapport['objets']==44
assert len(photos)==28 and len(stations)==14
for i,r in photos.items():
    assert somme(photo(i))==r['sha256_apercu']
assert len(lire('Depose'))*10==rapport['masques']['Murets, terrasses et garde-corps']['selection']
pro=defaultdict(list)
for t in lire('Profils'):
    pro[t['mur']].append(t)
    assert abs(math.dist(point(t,'xy'),point(t,'uv'))-float(t['longueur']))<.0002
    assert float(t['dessus'])>float(t['base']) and float(t['epaisseur'])>.4
for nom,sections in pro.items():
    for p,q in zip(sections,sections[1:]):
        assert math.dist(point(p,'uv'),point(q,'xy'))<.0002,nom
        assert abs(float(p['dessus'])-float(q['dessus']))<.8,nom
print(len(pro),'murs continus contrôlés')
for i in range(1,len(stations)+1):
    assert somme(png('Apres',i))!=somme(png('Avant',i))
    for version in ('Avant','Apres'):
        im=Image.open(png(version,i));assert im.size==(832,468)
        im.verify()
for k in (70,105,132,140):
    im=Image.open(D/'Rendus/Montee'/('Image-%03d.png'%k))
    assert im.size==(832,468);im.verify()
print('Cadrages, assises, contrôles de vol et références vérifiés.')
