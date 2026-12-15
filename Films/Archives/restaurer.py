"""Reconstitue les vidéos et maquettes à l’identique. Python 3.9+, sans dépendance externe.

python3 restaurer.py index.json Films
python3 restaurer.py index.json Films --video Sous-les-ogives-4K.mp4
python3 restaurer.py index.json --liste
python3 restaurer.py index.json --verifier
"""
import argparse
import hashlib
import json
import os
import tempfile
from bisect import bisect_right
from pathlib import Path


def chemin(base,nom):
    racine=Path(base).resolve()
    p=(racine/nom).resolve()
    if racine not in p.parents or p==racine:
        raise ValueError('Chemin invalide '+nom)
    return p


def empreinte(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for t in iter(lambda:f.read(1048576),b''):
            h.update(t)
    return h.hexdigest()


def tranches(video,departs):
    for offset,n in video['ranges']:
        if offset<0 or n<=0 or offset+n>departs[-1]:
            raise ValueError('Plage invalide pour '+video['name'])
        while n:
            i=bisect_right(departs,offset)-1
            m=min(n,departs[i+1]-offset)
            yield i,offset-departs[i],m
            offset+=m
            n-=m


def restaurer(index,destination=None,choix=(),liste=False):
    index=Path(index)
    catalogue=json.loads(index.read_text(encoding='utf-8'))
    if catalogue['version']!=1:raise ValueError('Version inconnue')
    videos=catalogue['files']
    blocs=catalogue['blocks']
    inconnus=set(choix)-{x['name'] for x in videos}
    if inconnus:raise ValueError('Titres inconnus '+', '.join(sorted(inconnus)))
    videos=[v for v in videos if not choix or v['name'] in choix]
    if liste:
        for v in videos:
            if v['name'].lower().endswith('.blend'):
                print(f"{v['group']}/{v['name']}  Blender  {v['bytes']:,} octets")
                continue
            print(f"{v['group']}/{v['name']}  {v['width']} × {v['height']}  {v['seconds']:g} s  {v['bytes']:,} octets")
        return
    departs=[0]
    for b in blocs:
        if b['bytes']<=0:raise ValueError('Bloc de taille nulle')
        departs.append(departs[-1]+b['bytes'])
    requis=sorted({i for v in videos for i,_,_ in tranches(v,departs)})
    chemins={}
    for i in requis:
        b=blocs[i]
        p=chemin(index.parent,b['name'])
        if not p.is_file() or p.stat().st_size!=b['bytes'] or empreinte(p)!=b['sha256']:
            raise ValueError('Bloc absent ou endommagé '+b['name'])
        chemins[i]=p
    print(len(requis),'blocs vérifiés',flush=True)
    for v in videos:
        cible=None
        if destination:
            cible=chemin(destination,v['group']+'/'+v['name'])
            if cible.exists():
                if not cible.is_file() or empreinte(cible)!=v['sha256']:
                    raise FileExistsError('Conflit avec un fichier existant '+str(cible))
                print('Déjà vérifié',v['name'])
                continue
            cible.parent.mkdir(parents=True,exist_ok=True)
        tmp=None
        sortie=None
        courant=None
        source=None
        h=hashlib.sha256()
        total=0
        try:
            if cible:
                sortie=tempfile.NamedTemporaryFile(dir=cible.parent,delete=False)
                tmp=Path(sortie.name)
            for i,pos,n in tranches(v,departs):
                if courant!=i:
                    if source:source.close()
                    source=chemins[i].open('rb')
                    courant=i
                source.seek(pos)
                while n:
                    buf=source.read(min(1048576,n))
                    if not buf:raise EOFError('Fin de bloc prématurée')
                    if sortie:sortie.write(buf)
                    h.update(buf)
                    total+=len(buf)
                    n-=len(buf)
            if total!=v['bytes'] or h.hexdigest()!=v['sha256']:
                raise ValueError('Empreinte incorrecte pour '+v['name'])
            if sortie:
                sortie.close()
                if cible.exists():raise FileExistsError(cible)
                os.replace(tmp,cible)
            print('Vérifié',v['name'],flush=True)
        finally:
            if source:source.close()
            if sortie:sortie.close()
            if tmp:tmp.unlink(missing_ok=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('index')
    parser.add_argument('destination',nargs='?')
    parser.add_argument('--video',action='append',default=[])
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--liste',action='store_true')
    mode.add_argument('--verifier',action='store_true',help='Contrôler les blocs et les vidéos sans écrire les vidéos')
    options=parser.parse_args()
    if not options.destination and not (options.liste or options.verifier):
        parser.error('Préciser un dossier de destination, --liste ou --verifier')
    restaurer(options.index,None if options.verifier else options.destination,options.video,options.liste)
