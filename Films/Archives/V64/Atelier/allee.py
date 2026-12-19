"""Passage du pré. Ne pas modifier les caméras fixes qui servent au comparatif V63."""
from commun import *
from pre import R, O, INVERSE, SOL, positions
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import PchipInterpolator
from mathutils.bvhtree import BVHTree

AXE='w948343156'

def adapter(a):
    film=lire('Controle/cameras.json')
    chemins=lire('Controle/chemins.json')
    cp=film['plans'][22]
    plan=chemins['plans'][22]
    assert cp['id']==plan['id']=='P023' and plan['troncons']==[dict(id=AXE,debut=0,fin=125)]
    objet=a.obj(SOL)
    grille=positions(objet)
    colonnes=np.rint((grille[:,0]+8.7)*480/35.9).astype(int)
    ids=np.lexsort((grille[:,1],colonnes)).reshape(481,138)
    sable=grille[ids][:,121]
    sol=BVHTree.FromPolygons(grille.tolist(),[tuple(f.vertices)for f in objet.data.polygons])
    q=(np.array(plan['xyz'])-O)@INVERSE
    # Laisser le portillon, les points de départ et d'arrivée et les voies adjacentes fixes.
    cle=np.array([[q[0,0],q[0,1]],[-7.,16.68],[-5.,16.53],[-3.8,16.56],[-2.,16.64],
        [0.,16.49],[2.5,16.68],[5.2,17.10],[7.9,17.06],[11.5,16.73],[15.,16.24],
        [16.7,16.04],[17.5,15.75],[19.,14.72],[20.25,14.16],[q[-1,0],q[-1,1]]])
    courbe=PchipInterpolator(*cle.T)
    def ligne(p):
        x,y,z=p.T
        u=courbe(np.clip(x,cle[0,0],cle[-1,0]))
        h=z.copy()
        for i,(xi,yi) in enumerate(zip(x,u)):
            pt=sol.ray_cast((xi,yi,38.),(0.,0.,-1.),4.)[0]
            if pt:
                t=np.clip(min((xi+6)/3.,(q[-1,0]-xi)/1.45),0.,1.)
                h[i]+=t*t*(3.-2.*t)*(pt.z-h[i])
        return np.column_stack((x,u,h))
    modifie=ligne(q)
    xyz=modifie@R+O
    xyz[[0,-1]]=np.array(plan['xyz'])[[0,-1]]
    src=next(o for o in a.s.objects if o.type=='CURVE' and o.get('source')==AXE)
    assert len(src.data.splines[0].points)==len(xyz)
    ob=a.local(src.name)
    inv=ob.matrix_world.inverted()
    for p,t in zip(ob.data.splines[0].points,xyz):p.co=(*(inv@Vector(t)),1)
    a.appliquer()
    # Répartition à vitesse régulière sur les 350 images originales.
    c=np.array(cp['poses'])
    d=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(xyz[:,:2],axis=0),axis=1))]
    ad=np.linspace(0,d[-1],len(c))
    def pos(t):return np.column_stack([np.interp(t,d,v)for v in xyz.T])
    nouvelle=pos(ad)
    nouvelle[:,:2]=gaussian_filter1d(nouvelle[:,:2],3.,axis=0,mode='nearest')
    nouvelle[[0,-1],:2]=xyz[[0,-1],:2]
    def stats(coords):
        p=(coords-O)@INVERSE
        dedans=p[:,0]>=sable[0,0]
        ecart=p[:,1]-np.interp(p[:,0],sable[:,0],sable[:,1])
        return dict(poses_sur_pre=int(np.sum(dedans&(ecart<0))),marge_min_m=round(float(ecart[dedans].min()),3))
    avant,apres=stats(c[:,:3]),stats(nouvelle)
    assert apres['marge_min_m']>.15,apres
    z=gaussian_filter1d(nouvelle[:,2],4.2,mode='nearest')+film['hauteur_cible']
    mix=np.clip((ad-2.70)/3.4,0.,1.)
    nouvelle[:,2]=c[:,2]+mix*mix*(3.-2.*mix)*(z-c[:,2])
    v=pos(ad+1.75)-pos(ad-.65)
    angle=np.degrees(gaussian_filter1d(np.unwrap(np.arctan2(v[:,1],v[:,0])),4.5,mode='nearest'))
    remplacement=np.column_stack((nouvelle,angle,c[:,4]))
    cp.update(poses=remplacement.round(5).tolist(),vitesse_max=round(float(np.max(np.linalg.norm(np.diff(nouvelle,axis=0),axis=1))*15),3),
              rotation_max=round(float(np.max(np.abs(np.diff(angle)))*15),2))
    ancien=plan['longueur_m']
    plan.update(xyz=xyz.round(5).tolist(),longueur_m=round(float(d[-1]),6),
                developpe_m=round(float(np.linalg.norm(np.diff(xyz,axis=0),axis=1).sum()),6))
    for k in ('longueur_m','developpe_m'):
        chemins['bilan'][k]=round(sum(p[k] for p in chemins['plans']),4)
    chemins['methode']+=' V64 : la ligne du pré suit le bord stabilisé sur P023. Les deux extrémités et la durée sont conservées.'
    for nom,data in (('cameras',film),('chemins',chemins)):
        P('Controle/'+nom+'-v64.json').write_text(json.dumps(data,separators=(',',':'),ensure_ascii=False)+'\n')
    ecrire('Controle/allee.json',dict(avant=avant,apres=apres,axe=AXE,longueur_avant=ancien,
          longueur_apres=plan['longueur_m'],poses=len(c),portee_max_m=round(float(abs(q[:,1]-modifie[:,1]).max()),3)))
    print('Allée',avant,apres,flush=True)

