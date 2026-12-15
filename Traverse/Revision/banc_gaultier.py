"""Reporter les contacts mesurés sous le banc du Saut-Gaultier dans une copie de degre_nav.py."""
import argparse
from pathlib import Path
from types import ModuleType

import numpy as np


def importer(chemin, texte):
    module = ModuleType("degre_nav")
    module.__file__ = str(chemin)
    # Charger la source sans créer de cache près du fichier d'origine.
    exec(compile(texte, str(chemin), "exec"), vars(module))
    return module


def reperes(d):
    """Mêmes centres que Construction/zones.py pour la zone Montée."""
    for a,b,h,H,_,_ in d.PATCH:
        ax,ay,bx,by = map(np.array, (*a,*b))
        K = max(2,int(max(d.dist(ax,bx),d.dist(ay,by))/.082))
        L = max(2,int(max(d.dist(ax,ay),d.dist(bx,by))/.082))
        for j in np.linspace(.003,.997,K):
            debut, fin = ax*(1-j)+bx*j, ay*(1-j)+by*j
            for i in np.linspace(.018,.982,L):
                x,y,z = d.world(debut*(1-i)+fin*i,h+(H-h)*j)
                sol = d.sol(x,y,z)
                if sol:
                    yield x,y,sol[0]


def corriger(source, sortie, releve):
    if sortie.exists():
        raise FileExistsError(f"Choisir un nouveau fichier de sortie pour {sortie}")
    initial = source.read_text(encoding="utf-8")
    d = importer(source,initial)
    with np.load(releve, allow_pickle=False) as f:
        sel = (f["k"]=="Montée") & np.char.startswith(f["obj"], "banc-granit • abbaye 10 / ")
        points = f["p"][sel]
    if not len(points):
        raise ValueError("Le relevé ne contient aucun point de contact du banc.")
    colonnes = {}
    for x,y,z in points:
        u,v = d.local(x,y)
        if not (0.5<u<2 and -17<v<-14 and abs(z-80.08)<.001 and d.sol(x,y,z)):
            raise ValueError("Position du banc ou sol de départ inattendu.")
        colonnes.setdefault(round(u,5),[]).append(v)
    # Des segments de rayon 57 mm couvrent la demi-diagonale des cellules
    # d'environ 83 x 76 mm. Contrôler qu'aucun autre centre n'est bloqué.
    lignes = [
        "# Banc du mur ouest, terrasse du Saut-Gaultier. Empreinte mesurée par",
        "# Revision/banc_gaultier.py sur l’instance de la scène assemblée.",
        "for u,bas,haut in [",
    ]
    for u,vs in sorted(colonnes.items()):
        lignes.append(f" ({u:.5f},{min(vs):.5f},{max(vs):.5f}),")
    lignes.extend([
        "]:",
        " a,b,r=(u,bas),(u,haut),.057",
        " wall(a,b,r);cover(obs,(a,b,r),[a,b],r+.01)",
        "",
    ])
    balise = "if __name__=='__main__':test()"
    if initial.count(balise)!=1 or "Revision/banc_gaultier.py" in initial:
        raise ValueError("Version de degre_nav.py non reconnue ou déjà corrigée.")
    texte = initial.replace(balise,"\n".join(lignes)+"\n"+balise)
    corrige = importer(sortie,texte)
    contacts = set(map(tuple,np.round(points,6)))
    retraits, total = set(),0
    for x,y,z in reperes(d):
        total += 1
        if not corrige.sol(x,y,z):
            retraits.add((round(x,6),round(y,6),round(z,6)))
    if retraits != contacts:
        raise ValueError(f"Écart entre contacts et retraits de {len(retraits^contacts)} points.")
    corrige.test()
    sortie.parent.mkdir(exist_ok=True,parents=True)
    with sortie.open('x',encoding='utf-8') as f:
        f.write(texte)
    print("Montée",total,"centres avant correction,",len(retraits),"contacts bloqués.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path, help="Fichier degre_nav.py d'origine")
    p.add_argument("sortie", type=Path, help="Nouvelle copie de degre_nav.py")
    p.add_argument("releve", type=Path, help="Fichier impasses-instances.npz")
    args = p.parse_args()
    corriger(args.source,args.sortie,args.releve)
