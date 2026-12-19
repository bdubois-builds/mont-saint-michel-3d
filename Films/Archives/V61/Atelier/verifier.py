"""Vérifications sur la scène enregistrée puis rouverte, dans les coordonnées finales."""
from commun import *
from sonde import Secteur
from collections import Counter

def evaluer(s,r):
    points=np.array(r['points'],dtype=float)
    b=Secteur(s,points.min(0)-[.95,.95,1.3],points.max(0)+[.95,.95,3.5])
    w=r['largeur']/2
    h=r['hauteur']
    arc=np.r_[0,np.linalg.norm(np.diff(points,axis=0),axis=1).cumsum()]
    longueur=float(arc[-1])
    def pos(u):return np.array([np.interp(u,arc,p)for p in points.T])
    lignes=[]
    # 9 bandes de largeur totale w*2, pas longitudinal au plus 4 cm
    for u in np.linspace(0,longueur,int(np.ceil(longueur/.04))+1):
        a=pos(u)
        x,y=(pos(u+.13)-pos(u-.13))[:2]
        d=np.array([-y,x,0])/max(np.hypot(x,y),1e-8)
        lignes.append([a+v*d for v in np.linspace(-w,w,9)])
    appuis=[];defauts=[];sols=Counter();ancien=None
    def erreur(i,j,msg,point,nom):
        defauts.append([i,j,msg,[round(float(x),4)for x in point],nom])
    for i,ligne in enumerate(lignes):
        etage=[]
        for j,p in enumerate(ligne):
            sol,nom,prof=b.rayon(p+[0,0,.255],(0,0,-1),1.35)
            if sol is None:
                erreur(i,j,'vide',p,None)
                etage.append(None);continue
            z=sol.z
            sols[nom]+=1
            etage.append(z)
            if abs(z-p[2])>.226:
                erreur(i,j,'écart sol',sol,nom)
            if ancien and ancien[j]!=None and abs(z-ancien[j])>.229:
                erreur(i,j,'ressaut',sol,nom)
            base=Vector(sol);base.z+=.023
            haut,obj,t=b.rayon(base,(0,0,1),h-.023)
            if haut:erreur(i,j,'gabarit',haut,obj)
            if ancien and ancien[j]!=None:
                debut=lignes[i-1][j].copy()
                debut[2]=max(z,ancien[j])+.044
                v=p-debut;v[2]=0
                n=np.linalg.norm(v)
                if n<1e-6:continue
                for dz in (0,.22,.46,.78,1.13,1.44,min(h-.05,1.83)):
                    q,ob,t=b.rayon(debut+[0,0,dz],v/n,n)
                    if q:erreur(i,j,'obstacle',q,ob)
        if ancien:
            for j in range(1,len(ligne)):
                if etage[j] is None or etage[j-1] is None:continue
                v=ligne[j]-ligne[j-1]
                n=np.linalg.norm(v)
                if n<1e-6:continue
                for dz in (.04,.32,.64,.92,1.23,1.57,h-.03):
                    a=ligne[j-1].copy()
                    a[2]=max(etage[j],etage[j-1])+dz
                    q,ob,t=b.rayon(a,v/n,n)
                    if q:erreur(i,j,'latéral',q,ob)
        appuis.append(etage);ancien=etage
    valeurs=np.array(appuis,dtype=float)
    m=dict(id=r['id'],longueur=round(longueur,3),largeur=r['largeur'],hauteur=h,appuis=valeurs.size,
           couverture=int(np.isfinite(valeurs).sum()),pas_max_m=.04,bandes=9,
           ressaut_max=round(float(np.nanmax(np.abs(np.diff(valeurs,axis=0)))),4),
           ressaut_axe=round(float(np.nanmax(np.abs(np.diff(valeurs[:,4])))),4),
           depart=round(float(valeurs[0,4]),3),arrivee=round(float(valeurs[-1,4]),3),
           anomalies=len(defauts),sols=dict(sols))
    rapport=dict(bilan=m,anomalies=defauts,profil=[[round(u,3),*(round(z,4) if z is not None else None for z in (n[0],n[4],n[8]))] for u,n in zip(np.linspace(0,longueur,len(lignes)),appuis)])
    print('Test',m['id'],longueur,m['ressaut_max'],len(defauts),Counter((e[2],e[4])for e in defauts).most_common(6),flush=True)
    ecrire('Controle/route-'+r['id']+'.json',rapport)
    return m

def verifier(p):
    bpy.ops.wm.open_mainfile(filepath=str(P(p).resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    assert not s.library and not any(l.is_missing for l in bpy.data.libraries)
    assert not [x.name for x in bpy.data.images if x.source=='FILE' and not x.packed_file and not P(bpy.path.abspath(x.filepath,library=x.library)).is_file()]
    assert not [o.name for o in s.objects if o.is_missing or (o.data and o.data.is_missing)]
    assert len(s.objects)==lire('Controle/etude.json')['bilan']['objets'],len(s.objects)
    actifs=json.loads(s['Trajets']);vues=json.loads(s['Vues'])
    assert actifs==lire('Controle/trajets.json')
    assert len(s.timeline_markers)==len(actifs)+len(vues)
    for p1 in lire('Controle/plans.json'):
        for k in [p1['debut'],p1['fin']]:
            s.frame_set(k)
            assert s.camera.name==p1['camera'],(k,s.camera.name,p1)
    s.frame_set(1);actif(s)
    print('Test fichier',len(s.objects),len(vues),flush=True)
    detail=[evaluer(s,r)for r in actifs]
    from reouverture import controler
    ecrire('Controle/reouverture-baies.json',controler(s))
    bilan=dict(scene=sha(p),blender=bpy.app.version_string,objets=len(s.objects),cameras=len(vues),parcours=detail)
    ecrire('Controle/verification.json',bilan)
    print('FIN',flush=True)
if __name__=='__main__':verifier(sys.argv[1])

