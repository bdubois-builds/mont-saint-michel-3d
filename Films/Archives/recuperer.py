"""Télécharger des originaux depuis GitHub et contrôler chaque octet.

    python3 recuperer.py --liste
    python3 recuperer.py --video La-Veille-4K.mp4
    python3 recuperer.py --triptyque
    python3 recuperer.py --tout
"""
from concurrent.futures import ThreadPoolExecutor
import sys
import time
import urllib.request
import urllib.parse

RACINE = "https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/9d253a8debf101265f0778f25441dd0dbd3f5c4f/Films/Archives/"
NOM_INDEX = 'index.json'
ANNEXES = {
    'index.json': 'a8ebea3744f1a9e01e600d10528e88b5ac133bee31341f903826207e45685ace',
    'Films/Triptyque.otio': '5645b27971206d810419b9697a56f098f3221643c8e7f8bcb805fdf07775b4af',
    'Catalogue.csv': 'e0f25e91a7a658fe81e664397e8b844d80974d3bbfd263f651440744a649ac49',
    'Catalogue.md': 'f61ad507d63bf1c3fca255688302d6616132a2b9a9455de14d2f14b02ab72657',
}
STEMS = {
    "Films/Triptyque-Pistes.otio": [
        "ca203b7d6f95271882fb1de08516a64419640a00495f41b8051967f9664573fc",
        39440
    ],
    "Films/Son/chevaliers-air.wav": [
        "7faa30a2432d4515b130d9792096a88d4926e18cac560d2b448d9529ed9c4204",
        3456044
    ],
    "Films/Son/cloitre-air.wav": [
        "bdcfb5c5ae47e293e355fd92148ea8d4303ced569fe8e2f8121e76218d103192",
        3456044
    ],
    "Films/Son/veille-ressac.wav": [
        "652e7c6524577276f56007e2efddf08261082169ef071b682092f1cce33318f6",
        3456044
    ],
    "Films/Son/chevaliers-archets.wav": [
        "0cde0e85d1a4c7587331ba4e6952d4e47edd2647ee84971c8cd72978ab7800fe",
        3456044
    ],
    "Films/Son/cloitre-archets.wav": [
        "1785674ba9dff0ef05335ee1ff96e8ce40bc64eb07436fe31bdd78fabfb9fa4f",
        3456044
    ],
    "Films/Son/veille-cordes.wav": [
        "b6905a2559bbe8f09b7519ec30b90d77e6c3f8f3450e5cfc1ddbf0033206f1c0",
        3456044
    ],
    "Films/Son/chevaliers-choeur.wav": [
        "c06f3d9f710cba32012d10514479c5d2211c7ef8d2bf688d9497481845359088",
        3456044
    ],
    "Films/Son/cloitre-choeur.wav": [
        "ccfd9a09c5cf459b72161dfa6b8c300d86535fd31fb5a9e3d321f7ed2d036cb3",
        3456044
    ],
    "Films/Son/veille-choeur.wav": [
        "53aca6f6c82abfd5da372450a6f1d881824065838ed9ae36159508094ebfb564",
        3456044
    ],
    "Films/Son/chevaliers-pierre.wav": [
        "d5e4a8c36457ebe76943fc50b9214ce1c4fb7da0dee534bac081b3999ffd80bc",
        3456044
    ],
    "Films/Son/cloitre-pierre.wav": [
        "a220469587ff4e0af7ebb955d39a071af1807c33622e58cd5569dc9cbdfc7382",
        3456044
    ],
    "Films/Son/veille-bronze.wav": [
        "0526d5e51bbec082300c1ec1f0ed928de74f9eb9c3d0d213798db5a99e972a12",
        3456044
    ]
}
PLANS = ['Sous-les-ogives.mp4','Le-Large.mp4','La-Veille.mp4']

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



def recevoir(base, nom, sha, taille=None):
    cible=chemin(base, nom)
    if cible.is_file():
        if empreinte(cible) != sha:
            raise ValueError('Fichier déjà présent avec un contenu différent, conservé sans modification. '+str(cible))
        return cible
    cible.parent.mkdir(parents=True,exist_ok=True)
    url=RACINE+urllib.parse.quote(nom)
    for i in range(4):
        tmp=None
        try:
            with urllib.request.urlopen(url,timeout=75) as inp, tempfile.NamedTemporaryFile(dir=cible.parent, delete=False) as out:
                tmp=Path(out.name)
                while True:
                    buf=inp.read(524288)
                    if not buf:break
                    out.write(buf)
                    if out.tell() > (taille or 2097152):
                        raise ValueError('Réponse trop longue pour '+nom)
            if (taille and tmp.stat().st_size!=taille) or empreinte(tmp)!=sha:
                raise OSError('Téléchargement incomplet de '+nom)
            if cible.exists():raise FileExistsError(str(cible))
            os.replace(tmp,cible)
            return cible
        except OSError:
            if i==3:raise
            time.sleep(2**i)
        finally:
            if tmp is not None:tmp.unlink(missing_ok=True)

def principal():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--dossier',type=Path,default=Path('Mont-Saint-Michel'))
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--liste',action='store_true')
    g.add_argument('--triptyque',action='store_true')
    g.add_argument('--tout',action='store_true')
    g.add_argument('--video',action='append',metavar='NOM')
    args=p.parse_args()
    base=args.dossier.resolve()
    idx=recevoir(base,NOM_INDEX,ANNEXES[NOM_INDEX])
    if args.liste:
        restaurer(idx,liste=True)
        return
    cat=json.loads(idx.read_text(encoding='utf-8'))
    tous={v['name']:v for v in cat['files']}
    noms=PLANS if args.triptyque else list(tous) if args.tout else list(dict.fromkeys(args.video))
    if set(noms)-tous.keys():
        raise ValueError('Nom inconnu. Consulter --liste pour les noms disponibles.')
    offsets=[0]
    for b in cat['blocks']:offsets.append(offsets[-1]+b['bytes'])
    requis=sorted({i for nom in noms for i,_,_ in tranches(tous[nom],offsets)})
    nb=sum(cat['blocks'][i]['bytes'] for i in requis)
    print(f'{len(noms)} vidéo(s) · {len(requis)} blocs · {nb/1e6:.1f} Mo avant reprise',flush=True)
    def charger(i):
        b=cat['blocks'][i]
        return recevoir(base,b['name'],b['sha256'],b['bytes'])
    with ThreadPoolExecutor(max_workers=4) as pool:
        for j,s in enumerate(pool.map(charger,requis),1):
            print(f'{j}/{len(requis)} · {s.name}',flush=True)
    restaurer(idx,base/'Films',noms)
    for nom in ('Catalogue.csv','Catalogue.md'):
        recevoir(base,nom,ANNEXES[nom])
    if set(PLANS)<=set(noms):
        recevoir(base,'Films/Triptyque.otio',ANNEXES['Films/Triptyque.otio'])
        for nom,(somme,octets) in STEMS.items():
            recevoir(base,nom,somme,octets)
        print('Deux timelines et douze pistes WAV vérifiées.')
    print('Originaux vérifiés dans',base/'Films')

if __name__=='__main__':
    try:
        principal()
    except (OSError,ValueError) as exc:
        sys.exit(f'Arrêt du téléchargement. {exc}. Relancer la même commande pour reprendre.')
