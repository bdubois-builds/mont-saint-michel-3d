"""Relever les appuis, les traversées, les vues corrigées et les marges de caméra après réouverture."""
from commun import *
import controle, reseau, laterales, raccords, constats
from blender import CIBLE

def prises(s):
    observations=constats.relever(s)
    f14=[q for q in observations if q['photo']=='F14' and q['uv'][0] in (.76,.738,.766)]
    assert len(f14)==3
    premier=[q['faces'][0]['objet']for q in f14]
    f16=next(q['faces'][0] for q in observations if q['photo']=='F16')
    return dict(ardoises=premier,lierre=f16)

def rues(s):
    r=reseau.relever(s,'v64')
    raccord=raccords.calculer('v64')
    lat=laterales.relever(s,'v64')
    v62=lire('Controle/reseau-apres.json')['voies']
    v64=lire('Controle/reseau-v64.json')['voies']
    assert [q['id'] for q in v62]==[q['id'] for q in v64]
    assert [r['id']for r,t in zip(v62,v64)if r['xyz']!=t['xyz']]==['w948343156']
    jardin=next(r for r in v64 if r['id']=='w948343156')
    for a,b in zip(jardin['xyz'],lire('Controle/chemins-v64.json')['plans'][22]['xyz'],strict=True):
        assert np.linalg.norm(np.subtract(a,b))<.00005
    changements=[]
    for a,b in zip(v62,v64):
        if a['etat']!=b['etat'] or a['alertes']!=b['alertes']:
            changements.append(dict(id=a['id'],nom=a['nom'],avant=a['alertes'],apres=b['alertes']))
    return dict(vertical=r,raccords=raccord,lateral=lat,ecarts=changements)

def marcher(s):
    rapport=controle.relever(s,lire('Controle/cameras-v64.json'))
    rapport['cameras_sha256']=sha(P('Controle/cameras-v64.json'))
    reseau.enregistrer('marche-v64',rapport)
    print('Caméras',rapport['bilan'],flush=True)
    return rapport['bilan']

if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=str(CIBLE.resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    actif(s)
    s.frame_set(1)
    assert not any(x.is_missing for x in bpy.data.libraries)
    d=dict(scene=sha(CIBLE),vues=prises(s))
    print('Visées',d['vues'],flush=True)
    ecrire('Controle/validation.json',d)
    d.update(rues(s))
    ecrire('Controle/validation.json',d)
    d['camera']=marcher(s)
    ecrire('Controle/validation.json',d)
    assert d['vertical']['voies']==348 and d['vertical']['prioritaires']==0
    assert d['raccords']['etats']=={'continu':355} and d['raccords']['segments_doubles']==0
    assert not d['lateral']['rayons_avec_contact']
    for k in ('traversee','tete','cadre_bouche','centre_proche','sans_appui','oeil_bas','oeil_haut'):
        assert not d['camera']['alertes'][k],k
    assert all('062' in nom and 'Ardoises' in nom for nom in d['vues']['ardoises'])
    assert 'Lierre du passage' in d['vues']['lierre']['objet']
    print('FIN',flush=True)
