"""Vérifications communes aux images, au carnet, aux tableaux et au film."""
from pathlib import Path as P
from PIL import Image
import csv,hashlib,json
from collections import Counter
import fitz
from legendes import duos
def lignes(n):return list(csv.DictReader(open(P('Mesures')/(n+'.csv'))))
def lire(n):return json.load(open(P('Mesures')/(n+'.json')))
def h(n):return hashlib.sha256(P(n).read_bytes()).hexdigest()
def controles():
    actifs=lire('comptes-apres')
    assert actifs['objets']==7015 and actifs['types']['MESH']==4934 and actifs['objets_sans_matiere']==0
    for etat,total,nb in [('avant',100473,54),('apres',49222,42)]:
        d=lire('comptes-'+etat)
        assert len(lignes('scene-'+etat))==d['objets']
        assert sum(int(l['pixels_'+etat]) for l in lignes('surfaces-photo'))==d['pixels_releve']==total
        assert len(lignes('ecarts-'+etat))==nb
        assert sum(int(v['deux_bandes'])for v in lignes('ecarts-'+etat))==(37 if etat=='avant' else 25)
    assert len(lignes('paralleles-apres'))==len(lire('murs'))==len(lignes('murs'))==75
    assert len(lire('profils'))==len(lignes('trois-releves'))==54
    assert all(d['id_avant']for d in lignes('correspondance'))
    assert len(lignes('camera-master'))==2304
    assert len(lignes('solins'))==78 and all(abs(float(d['dz_v57']))<1 for d in lignes('solins'))
    assert len(lignes('volumes'))==92 and all(float(d['volume_min_m3'])>0 for d in lignes('volumes'))
    assert sum(int(d['pièces'])for d in lignes('volumes'))==57963
    assert Counter((d['classe'],d['seuil_1m'])for d in lignes('franchissements'))=={('2','entre'):48,('2','sort'):4,('6','entre'):184,('6','sort'):1191}
    for i in range(54):
        with Image.open('Reperes/G%03d.jpg'%(i+1))as im:im.verify()
    for k,*r in duos:
        def lire_image(which):
            with Image.open('Images/'+which+'-'+k+'.jpg')as f:
                f.load()
                return f.width/f.height
        assert abs(lire_image('Avant')-lire_image('Apres'))<.003,k
        assert h('Images/Avant-'+k+'.jpg')!=h('Images/Apres-'+k+'.jpg')
    assert len(lignes('film'))==180 and lire('film')['sha256']==h('Drone-V57.mp4')
    assert not any(t in P('Comparer.html').read_text()for t in ('__PLANS__','__DUOS__','__SITES__','__MURS__'))
    texte=' '.join(p.get_text()for p in fitz.open('Mont-V57.pdf'))
    for s in ('201 627','49 222','1 007','M044','G012','54 → 42'):assert s in texte,s
    assert json.load(open('index.json'))['Mont-V57.blend'][0]==P('Mesures/master.sha256').read_text().split()[0]
    print('Inventaire, mesures, contrôles des images, film et carnet concordants.')
if __name__=='__main__':controles()
