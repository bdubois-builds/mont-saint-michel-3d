"""Contrôles V65 dans la scène sauvegardée. Mesures de circulation et des cinq points de la V64."""
from commun import *
from scene import CIBLE
import reseau,raccords,laterales,controle

AXES=['w948635360','w949028513','w949681037','w949712892','w949713956']

def lecture(avant,apres):
    # Conserver la bande et la station d'origine pour les quatre sauts.
    groupes=[]
    controles=[]
    for k in AXES:
        a,b=avant[k],apres[k]
        prec,=a['alertes']
        groupes.append(dict(voie=k,avant=prec,apres=b['alertes']))
        if k!=AXES[0]:
            q=reseau.axe(b)
            r=prec['station']
            j=reseau.BANDES.index(prec['bande'])
            controles.extend(q[r-1:r+1,j])
    return groupes,np.asarray(controles)

def verifier():
    bpy.ops.wm.open_mainfile(filepath=str(CIBLE.resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    actif(s)
    s.frame_set(1)
    assert not any(x.is_missing for x in bpy.data.libraries)
    d=dict(scene=sha(CIBLE))
    d['vertical']=reseau.relever(s,'apres')
    d['raccords']=raccords.calculer('apres')
    avant={r['id']:r for r in lire('Controle/reseau-v64.json')['voies']}
    apres={r['id']:r for r in lire('Controle/reseau-apres.json')['voies']}
    assert list(avant)==list(apres)
    assert [k for k in avant if avant[k]['xyz']!=apres[k]['xyz']]==AXES[:1]
    assert [avant[AXES[0]]['xyz'][j] for j in [0,-1]]==[apres[AXES[0]]['xyz'][j] for j in [0,-1]]
    d['cibles'],pts=lecture(avant,apres)
    d['changements']=[dict(voie=k,avant=avant[k]['alertes'],apres=apres[k]['alertes'])for k in avant if avant[k]['alertes']!=apres[k]['alertes']]
    ecrire('Controle/validation.json',d)
    # Évaluer les hauteurs aux deux stations de chaque ressaut d'origine.
    z,nz,idx,noms=reseau.sonder(s,pts)
    for i,g in enumerate(d['cibles'][1:]):
        sl=slice(2*i,2*i+2)
        g.update(sondes=pts[sl].round(5).tolist(),altitudes=z[sl].round(5).tolist(),objets=[noms[j] for j in idx[sl]],saut_m=round(float(z[2*i+1]-z[2*i]),5))
    d['lateral']=laterales.relever(s,'apres')
    ecrire('Controle/validation.json',d)
    film=lire('Controle/cameras-v65.json')
    ancien=lire('Controle/cameras-v64.json')
    assert [a['id']for a,b in zip(ancien['plans'],film['plans'],strict=True) if a!=b]==['P034']
    rapport=controle.relever(s,film)
    rapport['cameras_sha256']=sha(P('Controle/cameras-v65.json'))
    reseau.enregistrer('marche-v65',rapport)
    d['camera']=rapport['bilan']
    print('Caméras',d['camera'],flush=True)
    ecrire('Controle/validation.json',d)
    assert d['vertical']['voies']==348 and d['vertical']['prioritaires']==0
    assert d['raccords']['etats']=={'continu':355} and d['raccords']['segments_doubles']==0
    assert not d['lateral']['rayons_avec_contact']
    for k in ('traversee','tete','cadre_bouche','centre_proche','sans_appui','oeil_bas','oeil_haut'):
        assert not d['camera']['alertes'][k],k
    assert all(not t['apres'] for t in d['cibles']),d['cibles']
    assert max(abs(t['saut_m']) for t in d['cibles'][1:])<.24
    print('FIN',flush=True)

if __name__=='__main__':verifier()
