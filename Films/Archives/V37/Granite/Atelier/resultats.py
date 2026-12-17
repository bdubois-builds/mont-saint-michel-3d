"""Mesures issues des passes Cycles linéaires et du contrôle temporel de la séquence."""
from pathlib import Path
import json,numpy as np
d=Path(__file__).resolve().parents[1]
def ouvrir(n):return json.loads((d/'Mesures'/(n+'.json')).read_text())
def ecrire(n,y):(d/'Mesures'/(n+'.json')).write_text(json.dumps(y,ensure_ascii=False,indent=1)+'\n')
def ecart(b,a):return round(100*(b/a-1),2)
def elevation():
    avant,apres=ouvrir("avant"),ouvrir("apres")
    assert avant['camera']==apres['camera']
    assert avant['camera']['taille']==[2160,3840]and avant['camera']['spp']==24
    tableau={}
    for phase,info in [('avant',avant),('apres',apres)]:
        t=info['zones']
        tableau[phase]={}
        assert set(t)=={'Fleuron','Pointe','Couronne','Fut','Appui','Soubassement','Support'}
        for id,a,b in [('pointe_bas','Pointe','Soubassement'),('pointe_fut','Pointe','Fut'),('pointe_support','Pointe','Support'),('au_joint','Fut','Appui'),('fleuron','Pointe','Fleuron')]:
            r={k:ecart(t[b][k],t[a][k]) for k in ['Ydiff','Y','Ysans']}
            r.update(haut=a,bas=b)
            tableau[phase][id]=r
        tableau[phase]['soleil']={nom:round(100*(1-z['Ysans']/z['Y']),2)for nom,z in t.items()}
    for n,z in avant['zones'].items():
        t=apres['zones'][n]
        assert z['altitudes']==t['altitudes']and z['orientation']==t['orientation']and z['largeur']==t['largeur']
        assert abs(t['n']-z['n'])<.015*z['n']and t['n']>1000
    return tableau
def geometrie():
    q=ouvrir('contacts');m=ouvrir('master')
    p=[v for k,v in q.items()if k.startswith('Pinacle • ')]
    assert len(p)==40 and len(q)==51
    assert all(t['intersections_triangles']>0 and t['aretes_non_manifold']==0 and t['aretes_sens_incoherent']==0 for t in p)
    assert q['Escalier de dentelle']['aretes_non_manifold']==0 and q['Escalier de dentelle']['aretes_sens_incoherent']==0
    assert set(q)==set(m['reprises']['pierre'])
    return dict(pinacles=len(p),appuis=len(q)-len(p),sommets_verifies_par_maillage=len(m['invariants']['maillages']),
        faces_ardoise=sum(len(z) for z in m['reprises']['ardoises'].values()),
        appuis_a_aretes_non_manifold=[k for k,v in q.items()if v['aretes_non_manifold']])
def mouvement():
    master=ouvrir('master');poses=ouvrir('poses')
    assert len(poses)==240
    bilan=[]
    for i in range(1,5):
        m=ouvrir(f'Plan-{i:02d}')
        assert master['reprises']==m['reprises']
        conf=m['reglages']
        assert conf['resolution']==[3840,2160]and conf['echantillons']==24 and conf['fps']==24 and conf['arbre']
        assert conf['master']==master['origine']and not conf['absentes']
        profil={k:v for k,v in conf.items()if k not in ['plage','gpu']}
        if i==1:ref=profil
        else:assert profil==ref
        assert len(m['chronos'])==60
        for j,(num,temps,ev,angle,pos)in enumerate(m['chronos']):
            p=poses[num-1]
            assert num==(i-1)*60+j+1==p['image']and abs(ev-.2)<.0001
            assert abs(p['champ']-angle)<.001 and np.max(abs(np.subtract(pos,p['oeil'])))<.0001
        a=np.array(m['paires'])
        assert a.shape==(59,6)and np.array_equal(a[:,0],np.arange(i*60-58,i*60+1)) and np.isfinite(a).all()
        r=dict(plan=i,points=int(a[:,1].sum()),suivis=int(a[:,2].sum()),mediane=float(np.median(a[:,4])),p95_median=float(np.median(a[:,5])),pic_p95=float(a[:,5].max()),image=int(a[a[:,5].argmax(),0]))
        if i==3:
            t=np.array(m['vitre'])
            assert np.array_equal(t[:,0],np.arange(121,181))
            delta=abs(np.diff(t[:,3]))
            r['verre']=dict(min=float(t[:,3].min()),max=float(t[:,3].max()),difference_mediane=round(float(np.median(delta)),5),difference_max=round(float(delta.max()),5),image=int(t[delta.argmax()+1,0]))
        bilan.append(r)
    return bilan
if __name__=='__main__':
    result=dict(elevation=elevation(),geometrie=geometrie(),plans=mouvement())
    ecrire('bilan',result)
    print(result['elevation']['apres']['pointe_bas'],result['plans'][2]['verre'])
