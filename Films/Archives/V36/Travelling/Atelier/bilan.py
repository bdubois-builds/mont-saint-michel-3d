"""Mesures du travelling. Les coordonnées 2D partent du coin supérieur gauche des images de 1536 × 864 px."""
import numpy as np
from PIL import Image
from pathlib import Path
import hashlib,json,collections
r=Path(__file__).resolve().parents[1]
d=r/'Mesures'
def donnees(name):return json.loads((d/(name+'.json')).read_text())
def image(name,i):
    return np.array(Image.open(r/'Images'/f'{name}-{i:02d}.jpg')).astype(float)
zones=[
 ('Croupe ouest',1,88,564,92,94),
 ('Arêtier central',1,685,629,108,119),
 ('Petit versant gauche',4,85,60,130,58),
 ('Retour de la tourelle',4,1100,320,145,74)]
def recadrer(a,x,y,w,h):return a[y:y+h,x:x+w]
def derive():
    result=[]
    for titre,i,x,y,w,h in zones:
        a,b=[recadrer(image(n,i),x,y,w,h) for n in ('Matiere','Diffus')]
        record=dict(zone=titre,plan=i,cadre=[x,y,w,h],pixels=w*h)
        for seuil in [10,15,20]:
            record[str(seuil)]=[int((p[:,:,2]-p[:,:,0]>seuil).sum()) for p in [a,b]]
        result.append(record)
    return result
def motifs():
    cadres=[
        ('Tour de croisée',506,72,119,21),('Pignon du transept',365,367,43,33),('Pilier du chevet',753,276,44,95),('Contrefort est',994,282,29,165),
        ('Logis sud',462,775,47,49),('Tourelle',1375,586,36,80),
        ('Logis, pan gauche',319,604,104,65),('Logis, pan central',543,651,140,78),('Logis, pan droit',850,758,103,70)]
    a,b=image('Diffus',1),image('Vue',1)
    return [dict(titre=t,cadre=coords,mediane=[np.rint(np.median(recadrer(m,*coords),axis=(0,1))).astype(int).tolist() for m in (a,b)]) for t,*coords in cadres]
def lecture():
    master=donnees('master')
    poses=donnees('poses')
    assert len(poses)==240
    bilan=dict(couleurs=motifs(),bleus=derive(),plans=[])
    for i in range(1,5):
        q=donnees(f'Plan-{i:02d}')
        conf=q['reglages']
        assert q['reprises']==master['reprises'] and master['origine']==conf['master']
        assert conf['absentes']==[] and conf['echantillons']==24 and conf['arbre']
        assert conf['fps']==24 and conf['resolution']==[1536,864]
        profil={k:v for k,v in conf.items() if k not in ('plage','gpu')}
        if i==1:profil0=profil
        else:assert profil==profil0
        debut=60*(i-1)+1
        assert len(q['chronos'])==60
        for j,(num,secondes,ev,angle,pos)in enumerate(q['chronos']):
            pre=poses[num-1]
            assert num==debut+j==pre['image'] and abs(ev-.2)<.00001
            assert abs(pre['champ']-angle)<.001 and np.max(np.abs(np.subtract(pre['oeil'],pos)))<.0001
        p=np.array(q['paires'])
        assert np.array_equal(p[:,0],np.arange(debut+1,debut+60)) and np.isfinite(p).all()
        bilan['plans'].append(dict(plan=i,detectes=int(p[:,1].sum()),suivis=int(p[:,2].sum()),
             mediane=float(np.median(p[:,4])),p95_median=float(np.median(p[:,5])),
             p95_pic=float(p[:,5].max()),image_pic=int(p[p[:,5].argmax(),0]),mediane_signee_max=float(abs(p[:,3]).max())))
    a=np.array(donnees('Verre')['valeurs'])
    assert np.array_equal(a[:,0],np.arange(121,181))
    lum=a[:,3]
    diff=abs(np.diff(lum))
    bilan['verre']=dict(min=float(lum.min()),max=float(lum.max()),ecart_median=round(float(np.median(diff)),4),
        ecart_max=round(float(diff.max()),4),image_pic=int(a[diff.argmax()+1,0]))
    bilan['pinacles']=sum(x.startswith('Pinacle • ') for x in master['invariants']['maillages'])
    bilan['faces']={k:sum(t[k]for t in master['reprises'].values())for k in ('versant','granit')}
    return bilan
if __name__=='__main__':
    b=lecture()
    (d/'bilan.json').write_text(json.dumps(b,ensure_ascii=False,indent=1)+'\n')
    print(b['plans'],b['verre'])

