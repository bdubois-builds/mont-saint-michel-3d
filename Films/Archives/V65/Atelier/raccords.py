"""Relier les voies partageant un sommet de même niveau.
Conserve les branches en T et les retours de boucle, mais pas les ponts superposés.
Utilisation après le relevé Blender : python Atelier/raccords.py avant apres
"""
import sys
import json
import math
from pathlib import Path
from collections import Counter, defaultdict

CATALOGUE=Path(__file__).resolve().with_name('voies-axes.json')

def graphe(voies):
    noeuds=defaultdict(list)
    for r in voies:
        p=r['xyz']
        s=[0.]
        for a,b in zip(p,p[1:]):
            s.append(s[-1]+math.dist(a[:2],b[:2]))
        assert s[-1]>0,r['id']
        # Un sommet répété consécutivement sur une même branche n'est pas un carrefour.
        for i,v in enumerate(p):
            if i<len(p)-1 and math.dist(v,p[i+1])<.0001:continue
            extremite='debut' if s[i]<.0001 else 'fin' if s[-1]-s[i]<.0001 else 'interieur'
            noeuds[tuple(round(c,3) for c in v)].append((r['id'],extremite,s[i]/s[-1]))
    return noeuds

def repere(v):
    return tuple(sorted((k,e)for k,e,_ in v))

def identifier(G):
    return Counter(repere(v)for v in G.values()if len(v)>1)

def voisin(xyz,code,voies):
    """Projection en plan. Exclure les voies situées à un autre étage."""
    x,y,z=xyz
    min_d=math.inf
    meilleur=None
    for voisin,r in voies.items():
        if voisin==code:continue
        p=r['xyz']
        for a,b in zip(p,p[1:]):
            dx,dy=b[0]-a[0],b[1]-a[1]
            t=min(1.,max(0.,((x-a[0])*dx+(y-a[1])*dy)/max(dx*dx+dy*dy,1e-12)))
            u,v,w=a[0]+t*dx,a[1]+t*dy,a[2]+t*(b[2]-a[2])
            d=math.hypot(u-x,v-y)
            if d<min_d and abs(w-z)<=.24:
                meilleur=dict(id=voisin,xy_m=round(d,4),dz_m=round(w-z,4))
                min_d=d
    return meilleur


def connexite(routes):
    # Contrôle indépendant sur les 348 polylignes, au millimètre en XYZ.
    voisins=defaultdict(set)
    segments=defaultdict(list)
    for k,r in routes.items():
        points=[tuple(round(c,3) for c in v) for v in r['xyz']]
        for a,b in zip(points,points[1:]):
            if a==b:continue
            voisins[a].add(b)
            voisins[b].add(a)
            segments[tuple(sorted((a,b)))].append(k)
    libres=set(voisins)
    composantes=[]
    while libres:
        pile=[min(libres)]
        groupe=set()
        while pile:
            a=pile.pop()
            if a in groupe:continue
            groupe.add(a)
            pile.extend(voisins[a]-groupe)
        libres-=groupe
        voies=sorted(k for k,r in routes.items() if tuple(round(c,3)for c in r['xyz'][0]) in groupe)
        composantes.append(dict(sommets=len(groupe),voies=voies))
    doublons=[dict(a=a,b=b,voies=v) for (a,b),v in segments.items() if len(v)>1]
    return dict(composantes=composantes,sommets=len(voisins),segments=len(segments),doublons=doublons)

def analyser(releve):
    refs=json.loads(CATALOGUE.read_text(encoding='utf8'))
    routes={q['id']:q for q in releve['voies']}
    assert len(routes)==len(refs['voies']) and routes.keys()=={q['id']for q in refs['voies']}
    topo=connexite(routes)
    source=identifier(graphe(refs['voies']))
    g=graphe(routes.values())
    actuels=identifier(g)
    raccords=[]
    bouts=[]
    for xyz,valeurs in sorted(g.items()):
        if len(valeurs)==1:
            k,e,_=valeurs[0]
            if e!='interieur':
                bouts.append(dict(xyz=xyz,id=k,extremite=e,voisin=voisin(xyz,k,routes)))
            continue
        n=sum(e!='interieur'for _,e,_ in valeurs)
        nature='bout_a_bout' if n==len(valeurs) else 'embranchement' if n else 'croisement'
        postes=[]
        contacts=[]
        manquants=False
        altitudes=[]
        sauts=[]
        for k,e,t in valeurs:
            r=routes[k]
            h=r['profil']
            i=round(t*(len(h)-1))
            posts=list(range(max(0,i-1),min(len(h),i+2)))
            points=[h[j] for j in posts]
            for alerte in r['alertes']:
                if alerte['fin']<posts[0] or alerte['debut']>posts[-1]:continue
                contacts.append(dict(id=k,classe=alerte['classe'],bande=alerte['bande'],
                                     premiere=max(alerte['debut'],posts[0]),derniere=min(alerte['fin'],posts[-1])))
            manquants|=None in points
            if h[i] is not None:altitudes.append(h[i])
            sauts.extend(abs(p-q) for p,q in zip(points,points[1:])if p!=None and q!=None)
            postes.append(dict(id=k,position=e,station=i,premiere=posts[0],altitudes=points))
        ecart=max(altitudes)-min(altitudes) if len(altitudes)>1 else None
        maximum=max(sauts,default=None)
        etat='a_verifier' if manquants else 'continu'
        if max(maximum or 0,ecart or 0)>.24:etat='ressaut'
        if any(a['classe'] in ('haut','bas','vide','ressaut') for a in contacts):
            bandes='a_verifier'
        elif contacts:bandes='pente_ou_vegetation'
        else:bandes='libre'
        raccords.append(dict(xyz=xyz,type=nature,etat=etat,branches=postes,contacts=contacts,bandes=bandes,
           ecart_au_noeud_m=None if ecart is None else round(ecart,4),
           ressaut_voisin_m=None if maximum is None else round(maximum,4)))
    pertes=list((source-actuels).elements())
    creations=list((actuels-source).elements())
    n=sum(b['position']!='interieur'for r in raccords for b in r['branches'])
    assert n+len(bouts)==2*len(routes)
    return dict(bilan=dict(voies=len(routes),raccords=len(raccords),
        composantes=len(topo['composantes']),segments_doubles=len(topo['doublons']),
        bandes=dict(Counter(r['bandes']for r in raccords)),
        etats=dict(Counter(r['etat']for r in raccords)),types=dict(Counter(r['type']for r in raccords)),
        extremites_liees=n,terminaisons=len(bouts),raccords_absents=len(pertes),nouveaux_raccords=len(creations)),
        graphe=topo,raccords=raccords,terminaisons=bouts,raccords_absents=pertes,nouveaux_raccords=creations,
        licence=refs['licence'],
        methode='Sommets communs identifiés en XYZ au millimètre, comparés à la topologie du catalogue. Cotes mesurées sur la station axiale la plus proche et ses voisines immédiates. État axial : écart de plus de 24 cm ou mesure absente signalés séparément. Le bilan des bandes recense les alertes sur axe et à ±30 cm des stations du nœud et de leurs voisines. Les bandes de rive extérieures sont exclues. Les extrémités sans jonction sont inventoriées, sans présumer une rupture. Le voisin le plus proche est recherché parmi les autres axes dont la cote interpolée à la projection diffère de 24 cm au plus. Le graphe contrôle les composantes connexes des axes et les segments identiques dans les deux sens. Ce contrôle de polylignes ne démontre ni la praticabilité complète des voies ni l’absence de recouvrement de leurs surfaces.')

def calculer(etape):
    p=Path('Controle','reseau-'+etape+'.json')
    r=analyser(json.loads(p.read_text(encoding='utf8')))
    cible=p.with_name('raccords-'+etape+'.json')
    cible.write_text(json.dumps(r,ensure_ascii=False,allow_nan=False,separators=(',',':')),encoding='utf8')
    print(etape,r['bilan'],flush=True)
    return r['bilan']

if __name__=='__main__':
    for nom in sys.argv[1:] or ['avant','apres']:calculer(nom)
