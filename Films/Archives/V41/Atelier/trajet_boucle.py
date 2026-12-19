"""Variante de la caméra des remparts V25 au passage de la tour Boucle.

Python 3 + NumPy. Le CSV garde les 2 496 images de V25, son étalonnage et les
abscisses de référence (indice, distance). Seules les coordonnées et les angles
des images 1221 à 1689 changent. Les abscisses servent aux repères du montage,
pas à mesurer la distance parcourue sur la variante.

Sources : Trajet.csv de Remparts-Est/Etudes, bastion et logis de la PR 40
(02c97185b3c3084170800ef0ae1a63acef591a88), IGN LiDAR HD 0367_6847, IGN69.
La vérification Blender est séparée et facultative. Aucun fichier .blend n'est
ouvert, modifié ou enregistré par ce programme.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np

RACINE = Path(__file__).resolve().parents[1]
SORTIE = RACINE / "Mesures" / "trajet_boucle.csv"
ENTETE = "image,secondes,indice,distance,x,y,z,azimut,site,focale,IL"
SHA_TRAJET = "0667a5dd4bfc6f27f7ebbec45b9a33625feca3d9b81211e9bf8143eeae0fba52"
ENTREE, SORTIE_IMAGE = 1220, 1690
SECTION = slice(ENTREE-1, SORTIE_IMAGE)
BASTION = np.array([(134.81,27.10), (142.34,33.53), (143.49,44.90),
                    (132.18,46.11), (123.26,39.63)])
T = np.diff(BASTION, axis=0)
T /= np.linalg.norm(T, axis=1)[:,None]
N = T[:,[1,0]] * [1,-1]


def logis(toit=False):
    """Empreinte du logis et débord du coyau dans le repère du faîtage."""
    d, a, b, e = (5.60,11.,13.95,2.50) if toit else (5.32,10.88,13.67,2.39)
    tw = np.array([(.159-.2052*d,d),(.159+.2052*d,-d),(a,-d),(b,-e),(b,e),(a,d)])
    return np.array([127.67,32.25]) + tw @ np.array([[.7861,.6181],[-.6181,.7861]])


def marge_logis(points, toit=False):
    # Le maximum des distances signées aux plans de façade sous-estime la
    # distance aux angles saillants. Un résultat positif garantit le dégagement.
    q = logis(toit)
    d = np.roll(q,-1,axis=0)-q
    norm = d[:,[1,0]] * [1,-1] / np.linalg.norm(d,axis=1)[:,None]
    return np.max(np.sum((points[:,None,:]-q)*norm,axis=2),axis=1)


def marge_parapet(points):
    # Nu intérieur à 1,84 - 0,65 m derrière le bastion. Les quatre bandes
    # sont prolongées aux onglets, avec les deux abouts du module de Claude.
    a = BASTION[:-1]-1.19*N-T*np.array([.60,.55,.55,.55])[:,None]
    b = BASTION[1:]-1.19*N+T*np.array([.55,.55,.55,.22])[:,None]
    delta = points[:,None,:]-a
    t = np.sum(delta*T,axis=2)
    s = np.sum(delta*N,axis=2)
    longueur = np.linalg.norm(b-a,axis=1)
    # Distance aux bandes pleines, niches et percements volontairement ignorés.
    return np.hypot(t-np.clip(t,0,longueur),s-np.clip(s,0,1.84)).min(axis=1)


def fondu(t):
    x = np.clip(t,0,1)
    return x**3 * (10+x*(-15+6*x))


def filtrer(table, sigma):
    # Noyau gaussien, aucune dépendance à SciPy dans le Python de Blender.
    r = round(4*sigma)
    w = np.exp(-.5*(np.arange(-r,r+1)/sigma)**2)
    def ligne(v):
        return np.convolve(np.pad(v,r,mode="reflect"), w/w.sum(), mode="valid")
    return np.apply_along_axis(ligne,0,table)


def ligne_de_marche(a):
    p = a[:,4:6]
    def bord(i,u):
        return BASTION[i]+u*T[i]-1.94*N[i]
    commandes = np.array([
        p[1219],p[1230],(133.24,25.51),(132.66,27.27),bord(0,0),bord(0,6),
        (140.54,34.33),bord(1,2),bord(1,5.25),(140.09,40.90),(137.95,43.34),
        bord(2,7.1),(132.73,44.28),bord(3,2.1),bord(3,8.35),
        (124.40,37.79),(123.25,37.81),(121.93,38.69),p[1679],p[1689]])
    s = np.r_[0,np.cumsum(np.linalg.norm(np.diff(commandes,axis=0),axis=1))]
    # Raccorder les vitesses de la prise V25 sur une seconde de part et
    # d'autre du passage. La primitive fixe exactement l'abscisse finale.
    duree = SORTIE_IMAGE-ENTREE
    x = np.clip(a[:,0]-ENTREE,0,duree)
    d = np.linalg.norm(np.diff(p,axis=0),axis=1)
    v0,v1 = d[ENTREE-2], d[SORTIE_IMAGE-1]
    tau = 24.
    gain = tau*(1-np.exp(-duree/tau))
    v = (s[-1]-gain*(v0+v1))/(duree-2*gain)
    abscisse = v*x + (v0-v)*tau*(1-np.exp(-x/tau))
    abscisse += (v1-v)*tau*(np.exp((x-duree)/tau)-np.exp(-duree/tau))
    axe = np.stack([np.interp(abscisse,s,coord) for coord in commandes.T],axis=1)
    poids = fondu((a[:,0]-ENTREE)/28)*fondu((SORTIE_IMAGE-a[:,0])/28)
    return p + poids[:,None]*(filtrer(axe,6)-p), poids


def altitudes(nuage, points):
    # Le chemin haut du bastion fait partie des constructions (classe 6).
    a = np.load(nuage,allow_pickle=False)
    q = a[(a[:,3]==6)&(a[:,2]>17.7)&(a[:,2]<18.35),:3].astype(float)
    echos = [q[np.sum((q[:,:2]-p)**2,axis=1)<.70**2,2] for p in points]
    if min(map(len,echos))<5:
        raise ValueError("Échos trop clairsemés sous la caméra")
    return np.array([np.median(x) for x in echos]), list(map(len,echos))


def densifier(x):
    return np.vstack([(x[:-1,None,:]*(1-np.arange(4)[None,:,None]/4)
                      +x[1:,None,:]*np.arange(4)[None,:,None]/4).reshape(-1,x.shape[1]),x[-1]])


def creer(source,nuage,dest):
    if hashlib.sha256(source.read_bytes()).hexdigest()!=SHA_TRAJET:
        raise ValueError("Le CSV fourni diffère de la trajectoire V25 contrôlée")
    if dest.resolve() in (source.resolve(),nuage.resolve()):
        raise ValueError("Conserver les sources")
    a = np.loadtxt(source,delimiter=",",skiprows=1)
    assert np.array_equal(a[:,0],np.arange(1,2497))
    b = a.copy()
    p, poids = ligne_de_marche(a)
    b[:,4:6] = p
    sol, nb = altitudes(nuage,p[SECTION])
    b[SECTION,6] += poids[SECTION]*(filtrer(sol,8)+1.70-a[SECTION,6])
    # La vue suit le virage en anticipant légèrement la marche. Le site et
    # l'azimut retrouvent les deux prises adjacentes sans modifier l'optique.
    vue = filtrer(p,20)
    d = np.roll(vue,-13,axis=0)-vue
    az = np.degrees(np.arctan2(d[:,1],d[:,0]))
    angle = fondu((a[:,0]-ENTREE)/64)*fondu((SORTIE_IMAGE-a[:,0])/68)
    b[:,7] += angle*((az-a[:,7]+180)%360-180)
    b[:,8] += angle*(-2.5-a[:,8])
    b = b.round(6)
    assert np.array_equal(b[:ENTREE],a[:ENTREE])
    assert np.array_equal(b[SORTIE_IMAGE-1:],a[SORTIE_IMAGE-1:])
    assert np.array_equal(b[:,[0,1,2,3,9,10]],a[:,[0,1,2,3,9,10]])
    trajet = densifier(b[SECTION,4:7])
    h = b[SECTION,6]-sol
    coeur = h[28:-28]
    dans = a[SECTION,0][marge_logis(a[SECTION,4:6])<=0].astype(int)
    bilan = {
        "raccords_inchanges":[ENTREE,SORTIE_IMAGE],
        "images_dans_logis_avant":[int(dans.min()),int(dans.max())],
        "nombre_dans_logis_avant":len(dans),
        "nombre_dans_logis_apres":int(sum(marge_logis(trajet[:,:2])<=0)),
        "echos_par_station":[min(nb),max(nb)],
        "hauteur_yeux_sur_lidar_hors_fondus_m":[float(coeur.min()),float(coeur.max())],
        "hauteur_yeux_avec_fondus_m":[float(h.min()),float(h.max())],
        "vitesse_max_m_s":float(24*np.linalg.norm(np.diff(b[SECTION,4:7],axis=0),axis=1).max()),
        "lacet_max_deg_s":float(24*np.abs(np.diff(b[SECTION,7])).max())}
    for nom,x in (("mur",marge_logis(trajet[:,:2])),
                  ("toit",marge_logis(trajet[:,:2],True)),
                  ("parapet",marge_parapet(trajet[:,:2]))):
        bilan["marge_"+nom+"_m"] = round(float(x.min()),4)
        bilan["image_"+nom] = ENTREE+x.argmin().item()/4
        if x.min()<.45:
            raise ValueError("Marge insuffisante au droit de "+nom)
    assert bilan["vitesse_max_m_s"]<2.5
    assert 1.60<coeur.min() and coeur.max()<1.80 and bilan["lacet_max_deg_s"]<40
    dest.parent.mkdir(parents=True,exist_ok=True)
    np.savetxt(dest,b,fmt="%.6f",delimiter=",",header=ENTETE,comments="")
    assert np.array_equal(np.loadtxt(dest,delimiter=",",skiprows=1), b)
    return bilan


def verifier_blender(objets, csv=SORTIE):
    """Contrôle en lecture seule sur les maillages fournis dans la scène ouverte.

    Admet la liste d'objets de construire() ou les mailles de la tour et de ses
    abords. L'appelant choisit les objets de rendu et actualise la vue.
    """
    import bpy
    dg = bpy.context.evaluated_depsgraph_get()
    b = np.loadtxt(csv,delimiter=",",skiprows=1)[SECTION]
    pts = densifier(b[:,4:7])
    v, f, noms, ids = [], [], [], []
    for ob in objets:
        if ob.type!='MESH' or ob.hide_render:
            continue
        o = ob.evaluated_get(dg)
        me = o.data
        m = np.asarray(o.matrix_world)
        q = np.empty(3*len(me.vertices),dtype='f')
        me.vertices.foreach_get("co",q)
        q = q.reshape(-1,3) @ m[:3,:3].T+m[:3,3]
        if len(q)==0 or (q.min(0)>pts.max(0)+3).any() or (q.max(0)<pts.min(0)-3).any():
            continue
        me.calc_loop_triangles()
        t = np.empty(3*len(me.loop_triangles),dtype='i')
        me.loop_triangles.foreach_get("vertices",t)
        t = t.reshape(-1,3)
        ok = ~np.any(np.min(q[t],axis=1)>pts.max(0)+3,axis=1)
        ok &= ~np.any(np.max(q[t],axis=1)<pts.min(0)-3,axis=1)
        if not ok.any():
            continue
        ii,ix = np.unique(t[ok],return_inverse=True)
        f.extend((ix.reshape(-1,3)+len(v)).tolist())
        v.extend(q[ii].tolist())
        ids.extend([len(noms)]*int(ok.sum()))
        noms.append(o.name)
    return _mesurer(v, f, noms, ids, pts)


def verifier_extrait(archive, csv=SORTIE):
    """Lire le NPZ issu de extraire.py avec le Python de bpy. Sans scène ouverte."""
    b = np.loadtxt(csv,delimiter=",",skiprows=1)[SECTION]
    pts = densifier(b[:,4:7])
    v, f, noms, ids = [], [], [], []
    with np.load(archive,allow_pickle=False) as g:
        for i,nom in enumerate(g["noms"]):
            q,t = g[str(i)+"v"],g[str(i)+"f"]
            if len(q)==0 or (q.min(0)>pts.max(0)+3).any() or (q.max(0)<pts.min(0)-3).any():
                continue
            ok = ~np.any(np.min(q[t],axis=1)>pts.max(0)+3,axis=1)
            ok &= ~np.any(np.max(q[t],axis=1)<pts.min(0)-3,axis=1)
            if not ok.any():
                continue
            ii,ix = np.unique(t[ok],return_inverse=True)
            f.extend((ix.reshape(-1,3)+len(v)).tolist())
            v.extend(q[ii].tolist())
            ids.extend([len(noms)]*int(ok.sum()))
            noms.append(str(nom))
    return _mesurer(v, f, noms, ids, pts)


def _mesurer(v, f, noms, ids, pts):
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    if not f:
        raise ValueError("Aucun maillage dans la zone")
    arbre = BVHTree.FromPolygons(v,f,all_triangles=True)
    e = [arbre.find_nearest(Vector(p)) for p in pts]
    mini = min(range(len(e)),key=lambda i:e[i][3])
    garde = float(e[mini][3])
    # La distance à une surface varie au plus du déplacement du point.
    borne = garde-float(np.linalg.norm(np.diff(pts,axis=0),axis=1).max())*.5
    h = [arbre.ray_cast(Vector(p),Vector((0,0,-1)),2.35) for p in pts[::4]]
    sol = [float(r[3])for r in h if r[0] is not None]
    from collections import Counter
    contacts = Counter(noms[ids[r[2]]] for r in h if r[0] is not None)
    objets_proches = {}
    for i,r in enumerate(e):
        nom = noms[ids[r[2]]]
        if r[3] < .60 and (nom not in objets_proches or r[3]<objets_proches[nom][1]):
            objets_proches[nom] = [ENTREE+i/4, float(r[3])]
    return dict(objets=len(noms),triangles=len(f),positions=len(e),
                objets_proches=objets_proches,sols=dict(contacts),
                degagement_min_m=garde,borne_continue_m=borne,
                image=ENTREE+mini/4,objet=noms[ids[e[mini][2]]],
                appuis_sous_camera=len(sol),
                hauteurs_m=[min(sol),max(sol)] if sol else None)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,default=RACINE/"Mesures/Trajet.csv")
    p.add_argument("--nuage",type=Path,default=RACINE/"Mesures/boucle.npy")
    p.add_argument("--sortie",type=Path,default=SORTIE)
    p.add_argument("--verifier-extrait",type=Path,help="Vérifier le CSV existant avec le Python de bpy sur les triangles extraits du master")
    args=p.parse_args()
    if args.verifier_extrait:
        resultat=verifier_extrait(args.verifier_extrait,args.sortie)
    else:
        resultat=creer(args.source,args.nuage,args.sortie)
    print(json.dumps(resultat,ensure_ascii=False,indent=2))
