"""Contrôle d'intégrité en lecture seule des rendus Cycles et des mesures de l'abbaye."""
from pathlib import Path
import json, math, hashlib, sys
import numpy as np
from PIL import Image
from galerie360 import VISITES,DETAILS

def lire(p):
    return json.loads(p.read_text(encoding='utf-8'))

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def identiques(a,b):
    if isinstance(a,list):
        return len(a)==len(b) and all(identiques(x,y) for x,y in zip(a,b))
    if isinstance(a,float):
        return math.isclose(a,b,abs_tol=.00001)
    return a==b

def diametre_projete(points, meta):
    """Plus grande arête projetée, en pixels. Pas de test d'occultation."""
    q = np.array(meta['rotation'], dtype=np.float64)
    q /= np.linalg.norm(q)
    # Rotation inverse de la caméra pour ramener les sommets dans son repère local.
    axe = -q[1:]
    v = np.array(points) - np.array(meta['position'])
    t = 2 * np.cross(axe, v)
    x, y, z = (v + q[0]*t + np.cross(axe, t)).T
    w, h = meta['taille']
    if meta['projection'] == 'PERSP':
        if np.all(z >= 0):
            return 0.
        assert np.max(z) < 0 and not any(meta['decalage'])
        # Les caméras de contrôle ont un capteur de 36 mm cadré horizontalement.
        u, v = -w * meta['focale'] / (36*z) * np.array([x, y])
        if np.all(u > w/2) or np.all(u < -w/2) or np.all(v > h/2) or np.all(v < -h/2):
            return 0.
    else:
        u = np.unwrap(np.arctan2(x, -z)) * w / (2*math.pi)
        v = np.arctan2(y, np.hypot(x, z)) * h / math.pi
    return float(np.max(np.hypot(u - np.roll(u, 1), v - np.roll(v, 1))))

def verifier_geometrie(mesures):
    original, corrige = (lire(mesures/(key+'arcchoeur.json')) for key in ('','rev_'))
    assert original['objets'] == corrige['objets'] and original['rayons'] == corrige['rayons']
    assert original['revers'] > 0 and corrige['revers'] == 0
    coupes = lire(mesures/'coupes.json')
    assert coupes['oculus']['rayons'] > 0 and not coupes['oculus']['masques']
    assert not coupes['portail_sud']['contacts']
    ouest = coupes['vitrages_facade_occidentale']
    assert len(ouest) == 2 and all(t['points'] > 0 and not t['contacts'] for t in ouest)
    for contacts in coupes['pinacles'].values():
        assert len(contacts) == 10 and min(contacts) > 0
    for nom, controle in coupes.items():
        if nom.startswith('Chevet •'):
            assert not any(controle.values()), nom
    return dict(rayons_choeur=original['rayons'], revers_avant=original['revers'],
                revers_apres=corrige['revers'], points_ouest=sum(t['points'] for t in ouest),
                masques_ouest=sum(t['contacts'] for t in ouest))

def examiner(d):
    mesures=d/'analyses'
    avant=lire(mesures/'Traverse-initial.json')
    apres=lire(mesures/'Traverse.json')
    for k in ('empreintes_images_incorporees','uv_a_verifier','camera_active'):
        assert avant[k]==apres[k],k
    assert not apres['alertes'] and not apres['bibliotheques']
    trans=lire(mesures/'surfaces.json')
    assert not trans['film_transparent'] and not trans['alertes']
    assert all(k.startswith(('Verre','Grisaille','Réfectoire • grisaille','Vitrage')) for k in trans['doubles_faces_et_transmission'])
    b0,b1=(lire(mesures/(x+'.json'))for x in ('sondage-initial','sondage'))
    assert b1['points']==b0['points'] and b1['ouvertures']==b0['ouvertures'] and not b1['traversees']
    ref=lire(mesures/'refs.json')
    for nom,r in ref.items():
        assert (nom in DETAILS or nom in VISITES) and sha(d/r['path'])==r['sha256'],nom
    assert len(ref)==len({v['sha256'] for v in ref.values()})
    noms=set(DETAILS)|{'Tour%03d'%a for a in range(0,360,15)}
    larges={'Large%03d'%a for a in range(0,360,15)}
    supplement=set(VISITES)|larges
    bilan={'paires':len(noms),'panoramas':len(VISITES),'tour_large':len(larges),'photos':len(ref),
           'panneaux_initialement_touches':len(set().union(*(v.keys()for v in b0['traversees'].values()))),
           'images_blender_identiques':len(apres['empreintes_images_incorporees']),
           'fichiers':{}}
    bilan['geometrie']=verifier_geometrie(mesures)
    uv=lire(mesures/'uv-merveille.json')
    assert uv['cameras']==len(noms|supplement) and len(uv['triangles'])==2
    mesures_uv={str(t['face']):{} for t in uv['triangles']}
    bilan['raccords_spheriques']={}
    for rep,vues in [('avant',noms),('apres',noms|supplement)]:
        dossier=d/rep
        for ext in ['.png','.json']:
            assert {f.stem for f in dossier.glob('*'+ext)}==vues,rep
        for n in sorted(vues):
            f=dossier/(n+'.png')
            meta=lire(f.with_suffix('.json'))
            assert meta['camera']=='Photo • '+n
            if n in VISITES:
                assert meta['projection']=='PANO' and meta['panorama']=='EQUIRECTANGULAR'
                assert meta['taille'][0]==meta['taille'][1]*2
            else:
                assert meta['projection']=='PERSP'
            if n.startswith(('Large','Tour')):
                azimut=math.radians(int(n[-3:]))
                grand=n.startswith('Large')
                rayon=124. if grand else 106.
                position=[-3.+rayon*math.sin(azimut),6.+rayon*math.cos(azimut),111.]
                assert identiques(position,meta['position']),n
                assert meta['focale']==(27. if grand else 29.),n
            if rep=='apres' and n in noms:
                m=lire(d/'avant'/(n+'.json'))
                assert set(m)==set(meta) and all(identiques(m[k],meta[k]) for k in meta),n
            if rep=='apres':
                for t in uv['triangles']:
                    mesures_uv[str(t['face'])][n]=diametre_projete(t['sommets_m'],meta)
            with Image.open(f) as im:
                assert im.format=='PNG' and list(im.size)==meta['taille'] and im.mode=='RGB',f
                im.verify()
            with Image.open(f) as im:
                a=np.array(im,dtype=np.uint8)
            if n in VISITES:
                arr=a.astype(np.int16)
                # Écart moyen en niveaux de 0 à 255, composantes RVB de deux colonnes voisines.
                ecarts=np.abs(arr[:,1:]-arr[:,:-1]).mean(axis=(0,2))
                jointure=np.abs(arr[:,0]-arr[:,-1]).mean()
                bilan['raccords_spheriques'][n]=dict(bords_gauche_droit=round(float(jointure),3),
                    colonnes_medianes=round(float(np.median(ecarts)),3),
                    colonnes_p95=round(float(np.percentile(ecarts,95)),3))
            rouge,vert,bleu=a.transpose(2,0,1)
            rose=(rouge>205)&(bleu>205)&(vert<50)
            blanc=np.all(a>=253,axis=2)
            noir=np.all(a<=2,axis=2)
            assert np.ptp(a)>60 and not noir.all() and not blanc.all(),n
            bilan['fichiers'][rep+'/'+n]={'pixels_magenta':int(rose.sum()),'blanc_pct':round(100*float(blanc.mean()),4),
                 'noir_pct':round(100*float(noir.mean()),4),'sha256':sha(f)}
    assert len({z['sha256'] for k,z in bilan['fichiers'].items() if k.startswith('apres/')})==len(noms|supplement)
    bilan['pixels_magenta_apres']=sum(z['pixels_magenta']for k,z in bilan['fichiers'].items() if k.startswith('apres/'))
    bilan['plus_grande_arete_uv_merveille']={
        face:dict(camera=max(proj,key=proj.get),pixels=max(proj.values())) for face,proj in mesures_uv.items()
    }
    (mesures/'rendus.json').write_text(json.dumps(bilan,ensure_ascii=False,indent=2)+'\n')
    print({k:v for k,v in bilan.items() if k!='fichiers'})
    for metric in ('blanc_pct','noir_pct','pixels_magenta'):
        print(metric,sorted([(z[metric],k)for k,z in bilan['fichiers'].items()if k.startswith('apres/')],reverse=True)[:3])

if __name__=='__main__':examiner(Path(sys.argv[1]).resolve())
