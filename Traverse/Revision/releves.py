"""Contrôle au LiDAR IGN de l'enveloppe extérieure de la scène Blender assemblée.

1. python releves.py --points dalle.copc.laz premiers.npy      (laspy, lazrs, NumPy)
2. python releves.py --ajuster premiers.npy                    (facultatif, SciPy)
3. blender -b -t 1 --python-exit-code 1 -P releves.py -- Traverse.blend premiers.npy
Les tableaux ne contiennent que les premiers retours du carré local. Aucun .blend n'est enregistré.
"""
from pathlib import Path
import re
import sys
import numpy as np

TRANSEPT = 'Bras du transept • couvertures, balustrades et pignons'
NEF = 'Nef • couverture d’ardoise et faîtage'
TOURELLE = 'Tourelle d’escalier • fût, corniche et cône'
MURS = 'Courtines et mâchicoulis'
TOURS = 'Tours, échauguettes et clochetons'
DEGRE = 'Grand Degré • 156 marches, paliers et terrasse'
PARVIS = 'Parvis de l’Ouest • dallage et belvédère'
SECTIONS = [('Nord haut',7.5,6.2,8.55), ('Nord bas',14.,10.,17.7),
            ('Sud haut',-7.5,-9.,-6.3), ('Sud bas',-15.,-19.1,-10.4)]
PIERRE = ('Saint-Pierre • Nef, bas-côtés et portail',
          'Saint-Pierre • Clocher à bâtière et horloge',
          'Saint-Pierre • Chœur et passage voûté')


def premiers(fichier, sortie):
    import laspy
    blocs = []
    with laspy.open(fichier) as source:
        for p in source.chunk_iterator(300_000):
            x = np.asarray(p.x)-367760.
            y = np.asarray(p.y)-6846810.
            z = np.asarray(p.z)
            sel = (abs(x)<190) & (abs(y)<190) & (z>6) & (np.asarray(p.return_number)==1)
            if sel.any():
                blocs.append(np.column_stack((x[sel],y[sel],z[sel],np.asarray(p.classification)[sel])))
    np.save(sortie,np.vstack(blocs))


def objets(blend):
    import bpy
    noms = {TRANSEPT,NEF,TOURELLE,MURS,TOURS,DEGRE,PARVIS,'Archange',*PIERRE}
    with bpy.data.libraries.load(str(blend.resolve())) as (src,dst):
        dst.objects=[n for n in src.objects if n in noms or re.match(r'^\d{3}   ',n)]
    for ob in dst.objects:
        bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    graphe=bpy.context.evaluated_depsgraph_get()
    resultat={}
    for ob in dst.objects:
        if ob.hide_render:
            continue
        ev=ob.evaluated_get(graphe)
        me=ev.data
        if not me.vertices or not me.polygons:
            continue
        v=np.empty((len(me.vertices),3),dtype=np.float32)
        me.vertices.foreach_get('co',v.ravel())
        mat=np.asarray(ev.matrix_world)
        v=v@mat[:3,:3].T+mat[:3,3]
        me.calc_loop_triangles()
        f=np.empty((len(me.loop_triangles),3),'i')
        me.loop_triangles.foreach_get('vertices',f.ravel())
        j=np.empty(len(f),'i')
        me.loop_triangles.foreach_get('material_index',j)
        resultat[ob.name]=dict(v=v,f=f,j=j,mat=[m.name if m else '' for m in me.materials])
    return resultat


def arbre(mailles, noms, ardoise=False):
    from mathutils.bvhtree import BVHTree
    xyz, triangles = [], []
    for nom in noms:
        m=mailles[nom]
        faces=m['f']
        if ardoise:
            toiture=[i for i,n in enumerate(m['mat']) if n.startswith('Toitures du bourg')]
            faces=faces[np.isin(m['j'],toiture)]
        triangles.extend((faces+len(xyz)).tolist())
        xyz.extend(m['v'].tolist())
    return BVHTree.FromPolygons(xyz,triangles,all_triangles=True)


def ecarts(nom, valeurs, signe=True):
    d=np.array(valeurs)
    if not len(d):
        raise ValueError('Aucun retour sur '+nom)
    med,p90=np.percentile(np.abs(d),[50,90])
    biais=f'{np.median(d):+.3f}' if signe else '—'
    print(f'{nom} | {len(d)} | {med:.3f} | {p90:.3f} | {biais}')


def hauteur(arbre, pts):
    for x,y,z in pts[:,:3]:
        lieu,_,_,_=arbre.ray_cast((x,y,180.),(0.,0.,-1.))
        if lieu is not None:
            yield lieu.z-z


def local(pts):
    # Même repère que bras_transept.repere() sur le beffroi de la version 1.
    x,y=pts[:,:2].T
    a=np.arctan2(2.96524062,11.31600235)
    u=(x-.29)*np.cos(a)+(y-.46)*np.sin(a)
    v=-(x-.29)*np.sin(a)+(y-.46)*np.cos(a)
    return u,v


def ajuster(pts):
    """Deux plans par profil. Axe et hauteur peuvent varier le long du faîte."""
    from scipy.optimize import least_squares
    u,v=local(pts)
    z=pts[:,2]
    print('Secteur | nombre | axe central | dérive | altitude | pente du faîte | pentes O et E')
    for nom,centre,lo,hi in SECTIONS:
        sel=(abs(u)<3.6)&(v>lo)&(v<hi)&(z>89)
        x,y,h=u[sel],v[sel]-centre,z[sel]
        def residus(p):
            axe,derive,altitude,pente,ouest,est=p
            d=x-axe-derive*y
            return h-(altitude+pente*y-np.where(d>0,est*d,-ouest*d))
        sol=least_squares(residus,[0,0,101,0,.8,.8],loss='soft_l1',f_scale=.08)
        if not sol.success:
            raise RuntimeError(sol.message)
        print(nom,len(x),np.round(sol.x,4),sep=' | ')


def sols(m,pts):
    """Mêmes emprises que controle_degre et altitudes, ici sur le maillage évalué."""
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Construction'))
    import degre_nav as D
    import repere
    x,y,z,_=pts.T
    u,v=D.local(x,y)
    sel=(u>0)&(u<63)&(v>-26)&(v<-9)&(z>=63.1)&(z<=80.6)
    zones={D.H:[],D.J:[]}
    cotes={D.H:[],D.J:[]}
    for i in np.flatnonzero(sel):
        p=(u[i],v[i])
        for a,b,lo,hi,nom in D.grid.get(D.key(*p),[]):
            if nom not in zones or not D.inside(p,a,b):
                continue
            if not any(D.block(p,c,d,h+.25) for c,d,h in D.walls):
                zones[nom].append(i)
                cotes[nom].append(D.height(p,a,b,lo,hi))
            break
    t=arbre(m,[DEGRE])
    for nom,indices in zones.items():
        d=np.array(list(hauteur(t,pts[indices])))
        if len(d)!=len(indices):
            raise ValueError('Rayon sans intersection sur '+nom)
        ecarts(nom,d)
        print('Écarts au relevé supérieurs à 1 m',int((abs(d)>1.).sum()))
        ecarts(nom+' (maillage moins plan)',d+z[indices]-cotes[nom])
    u,v=repere.eglise(x,y)
    sel=(u>-44)&(u<-36)&(v>-7)&(v<6)&(z>=76)&(z<82)
    ecarts('Parvis',list(hauteur(arbre(m,[PARVIS]),pts[sel])))


def distances(m,nom,pts):
    """Sur un mur vertical, la distance au triangle le plus proche remplace le biais vertical."""
    v=m[nom]['v']
    sel=np.all((pts[:,:2]>=v[:,:2].min(0))&(pts[:,:2]<=v[:,:2].max(0)),axis=1)
    t=arbre(m,[nom])
    d=[]
    for x,y,z in pts[sel,:3]:
        if t.ray_cast((x,y,180.),(0.,0.,-1.))[0] is not None:
            d.append(t.find_nearest((x,y,z))[3])
    ecarts(nom+' (3D)',d,False)


def gabriel(m,pts):
    """Coupes autour de la caméra ouest-o05-pied-tour, de largeur 54 cm."""
    x,y,z=pts[:,:3].T
    parapet=((x>-110)&(x<-100)&(y>-54)&(y<-50.5)&(z>19.2)&(z<19.55)
             &np.isin(pts[:,3],[2,6,67]))
    t=arbre(m,[TOURS])
    ecarts('Tour Gabriel, parapet (3D)',[t.find_nearest(p)[3] for p in pts[parapet,:3]],False)
    sel=(x>-112)&(x<-97)&(y>-60)&(y<-40)&(z>8)
    x,y,z=x[sel]+96.278,y[sel]+53.009,z[sel]
    print('Tour Gabriel | azimut | X | Y | échos | altitude médiane NGF')
    for angle,stations in [(270,[7.5,8.,11.5]),(279,[7.5,8.,10.]),
                           (290,[7.5]),(300,[6.5])]:
        u,v=np.sin(np.radians(angle)),np.cos(np.radians(angle))
        for s in stations:
            retours=z[(abs(x*u+y*v-s)<.25)&(abs(x*v-y*u)<.27)]
            print(f'Coupe | {angle}° | {s*u-96.278:.2f} | {s*v-53.009:.2f} | '
                  f'{len(retours)} | {np.median(retours):.2f}')


def controler(m, pts):
    print('Secteur | Nombre | médiane absolue | P90 absolu | médiane signée Blender - IGN (m)')
    x,y,z,classe=pts.T
    u,v=local(pts)
    if TRANSEPT in m:
        t=arbre(m,[TRANSEPT])
        for nom,_,lo,hi in SECTIONS:
            sel=(abs(u)<3.6)&(v>lo)&(v<hi)&(z>89)
            d=list(hauteur(t,pts[sel]))
            if len(d)!=int(sel.sum()):
                raise ValueError('Rayon sans intersection sur '+nom)
            ecarts(nom,d)
    if NEF in m:
        sel=(u>-27)&(u<-7.6)&(abs(v+.58-.0415*(u+14.29))<4.7)&(z>91)
        ecarts('Nef',list(hauteur(arbre(m,[NEF]),pts[sel])))
    if TOURELLE in m:
        sel=(np.hypot(u+6,v+12.02)<1.95)&(z>97)
        ecarts('Cône de la tourelle',list(hauteur(arbre(m,[TOURELLE]),pts[sel])))
        print('Pointe de la tourelle, modèle et relevé',m[TOURELLE]['v'][:,2].max(),z[sel].max())
    if DEGRE in m:
        sols(m,pts)
    if 'Archange' not in m:
        return
    ange=arbre(m,['Archange'])
    sommet=pts[z>155,:3]
    ecarts('Archange, distance 3D',[ange.find_nearest(p)[3] for p in sommet],False)
    print('Sommet, modèle et relevé',m['Archange']['v'][:,2].max(),z.max())
    bat=pts[classe==6]
    maisons=[n for n in m if re.match(r'^\d{3}   ',n)]
    print('Emprises de maisons visibles',len(maisons))
    for nom,group in [('Bourg',maisons),('Saint-Pierre',PIERRE)]:
        ecarts(nom,list(hauteur(arbre(m,group,ardoise=True),bat)))
    # L'objet « Tours » comprend aussi des fondations isolées à l'est.
    # La mesure du corps de la tour Gabriel reste cantonnée au secteur ouest.
    bati_sol=np.isin(classe,[2,6,67])
    distances(m,MURS,pts[bati_sol])
    distances(m,TOURS,pts[bati_sol&(x < -100)&(y < -25)])
    gabriel(m,pts)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    if args[0]=='--points':
        premiers(*args[1:])
    elif args[0]=='--ajuster':
        ajuster(np.load(args[1]))
    else:
        blend,pts=map(Path,args)
        controler(objets(blend),np.load(pts))
