"""Vérifications de cohérence des mesures et des 77 images de contrôle."""
from album import R,D,sha,lire,egal,programme,enregistrer
from pathlib import Path
import numpy as np

def bilan():
    j=lire(D/'operations.json');ancien=lire(D/'matiere/etat1.json')
    assert [k for k in ancien if ancien[k]!=j.get(k)]==['sha256']
    assert set(j)-set(ancien)=={'incidence'}
    assert j['sha256']==sha(R/j['fichier'])
    result={}
    for k in ('avant','apres'):
        inv=lire(D/('inventaire-'+k+'.json'))
        assert not inv['alertes']
        cartes=lire(D/('coupes-'+k+'.json'))['vides']
        assert len(cartes)==22
        assert {a:sum(fin-debut for l in bloc for debut,fin in l)for a,bloc in cartes.items()}==j[k]['detail']
        calc=lire(D/('contours-'+k+'.json'))
        assert calc['max_ecart_au_calcul_px']<.001
        assert abs(calc['moyenne_px']-lire(D/'calage.json')['moyenne_px'][k])<.001
    for k in ['calage','oblique']:
        p=lire(D/(k+'.json'))
        a,b=[np.concatenate([q[i]['ecarts_px']for q in p.get('points',[p])])for i in ('avant','apres')]
        assert len(a)==len(b)==12 and b.mean()<a.mean()
        result[k]=dict(ameliores=int((b<a).sum()),moins_proches=int((a<b).sum()),moyenne_avant=float(a.mean()),moyenne_apres=float(b.mean()))
    assert j['avant']['traversants']==27254 and j['apres']['traversants']==0
    assert j['apres']==lire(D/'naissances.json')
    assert sum(t['sertissage']['pieces']['cames']for t in j['ferrures'].values())==675
    assert sum(t['probes_hors_cadre']for t in lire(D/'refectoire.json')['fenetres'])==143021
    t=lire(D/'transept-apres.json')
    assert len(t)==12 and all(sum(q[k].values())==q['points']and not q[k].get('sans_surface')for q in t for k in ('nef','dehors'))
    result['transept_sondes_par_face']=sum(q['points']for q in t)
    assert not lire(D/'verre-roman.json')['traversees']
    assert j['ogival']['claveaux']==176 and j['galeries']['archivoltes']==137
    assert sum(v['volees']for v in j['boutants']['detail'].values())==26
    assert not lire(D/'surfaces.json')['alertes']
    assert 'PASSAGES VALIDÉS' in (D/'passages.txt').read_text()
    a=lire(D/'rendus.json')
    assert len(a)==33 and sum(len(b)for b in a.values())==77
    for k in ['avant','apres','soleil','details']:
        assert {f.stem for f in (R/k).glob('*.png')}=={n for n,b in a.items()if k in b}
    assert all(c['magenta']==0 for b in a.values()for c in b.values())
    lumiere=lire(D/'lumiere.json')
    s,t=[lumiere['soleil'][k]for k in ('scene','epreuve')]
    assert all(s[k]==t[k]for k in ('energie','angle','couleur'))and s['vers']!=t['vers']
    verres=lumiere['verre']
    for k,q in verres.items():
        assert q['maquette']['sha256']==a[k]['apres']['sha256'] and q['nord_est']['sha256']==a[k]['soleil']['sha256']
    result['verre']=dict(vues=len(verres),pixels_par_eclairage=sum(q['pixels']for q in verres.values()),
                         quasi_blancs={l:sum(q[l]['presque_blancs']for q in verres.values())for l in ('maquette','nord_est')})
    assert len(verres)==6
    assert (D/'branches.txt').read_text()==(D/'branches-fin.txt').read_text()
    print(result)
    enregistrer(D/'resultats.json',result)
if __name__=='__main__':bilan()
