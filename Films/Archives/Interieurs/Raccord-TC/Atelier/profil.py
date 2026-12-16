"""Profils en coordonnées TC, cotes de passage et scénario de déplacement du seul fût."""
from outils import *
import shapely as sh
# Axes verticaux dans le repère TC. L'abscisse transversale croît vers le nord.
axes=[
    ('A','Promenoir',-14.332,.655,0),
    ('B','Arc du promenoir',-9.04,2.301,0),
    ('C','Porte du vestibule',-2.262,1.736,-.162),
    ('D','Colonne',.16,.11,0),
    ('E','Arc rampant',2.267,1.27,0),
    ('F','Berceau',4.385,.9893,-math.atan(.14)),
    ('G','Seuil de la chapelle',6.68,.591,0),
    ('H','Première travée',8.95,-.90,0)]
# La brisée est distincte de la courbe de caméra. Elle relie les axes de franchissement.
ligne=np.array([(-16.5,2.32),(-9.04,2.301),(-5.026,2.239),(-2.262,1.736),(.16,1.332),(2.267,1.27),(4.385,.9893),(6.68,.591),(9.84,-.697)])
s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ligne,axis=0),axis=1))]
def section(v,f,z,lim,amt=.002):
    h=v[:,2]-z
    if not h.min()<0<=h.max():return []
    t=h[f]; ff=f[(t.min(1)<0)&(t.max(1)>=0)]
    if not ff.size:return []
    a=ff.ravel();b=np.roll(ff,-1,axis=1).ravel()
    m=(h[a]<0)!=(h[b]<0);a=a[m];b=b[m]
    q=(v[a,:2]+(h[a]/(h[a]-h[b]))[:,None]*(v[b,:2]-v[a,:2])).reshape(-1,2,2).round(5)
    q=q[(q[:,0]!=q[:,1]).any(1)]
    if not q.size:return []
    g=sh.line_merge(sh.multilinestrings(sh.linestrings(q)))
    g=sh.clip_by_rect(g,*lim);g=sh.simplify(g,amt,preserve_topology=False)
    return [sh.get_coordinates(t).round(4).tolist() for t in sh.get_parts(g) if t.geom_type=='LineString' and t.length>.0025]
def analyser():
    plan=[-16.5,-4.6,9.84,4.95]
    dessins={'Plan':{'rect':plan,'blocs':[]},'Profil':{'rect':[0,-.54,float(s[-1]),6.79],'blocs':[]}}
    for a,t,x,y,ang in axes:
        r=[-5.6,-.54,5.6,6.79]
        dessins[a]=dict(titre=t,rect=r,x=x,y=y,angle=ang,blocs=[])
    def ajout(n,id,q):
        if q:dessins[n]['blocs'].append([id,q])
    for k,(nom,v,f) in objets.items():
        ajout('Plan',k,section(v,f,1.161,plan))
        box=v.min(0),v.max(0)
        for a,t,x,y,ang in axes:
            c,h=math.cos(ang),math.sin(ang)
            if box[0][0]>x+abs(h)*6 or box[1][0]<x-abs(h)*6:continue
            z=(v-[x,y,0])@np.array([[-h,0,c],[c,0,h],[0,1,0]])
            ajout(a,k,section(z,f,0,dessins[a]['rect']))
        for i,(p,q) in enumerate(zip(ligne,ligne[1:])):
            if box[0][0]>q[0]+1 or box[1][0]<p[0]-1:continue
            c,h=(q-p)/(s[i+1]-s[i])
            z=(v-[*p,0])@np.array([[c,0,-h],[h,0,c],[0,1,0]])+[s[i],0,0]
            ajout('Profil',k,section(z,f,0,[s[i],-.54,s[i+1],6.79]))
    data=dict(source=meta['master'],monde=meta['vers_monde'],ligne=ligne.tolist(),distances=s.tolist(),coupes=dessins,
        noms={k:o[0] for k,o in objets.items()},camera=trace().round(5).tolist())
    (D/'Intersections.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
    print('Traits',[(k,sum(len(bl[1]) for bl in v['blocs'])) for k,v in dessins.items()])
def relever():
    ray=arbre()
    def largeur(x,y,a,z):
        dx,dy=-math.sin(a),math.cos(a)
        res=[ray((x,y,z),(q*dx,q*dy,0),9) for q in (-1,1)]
        return [v[1] for v in res]
    lignes=[]
    for a,t,x,y,ang in axes:
        if a not in ['A','D']:
            base,haut,g,h=sol_ciel(ray,x,y)
            sud,nord=largeur(x,y,ang,1.)
            w=sum(largeur(x,y,ang,1.9))
            lignes.append([a,t,x,y,*np.round([sud+nord,w,base,haut-base,-sud,nord],4),g,h])
        else:
            for face,m in [('sud',-1),('nord',1)]:
                yc=y+1.4*m
                sud,nord=largeur(x,yc,ang,1.)
                l,r=yc-sud,yc+nord
                if a=='D':assert abs((l if m>0 else r)-y-.229*m)<.003
                else:assert abs((l if m>0 else r)-y-.20*m)<.065
                yc=(l+r)/2
                base,haut,g,h=sol_ciel(ray,x,yc)
                w=sum(largeur(x,yc,ang,1.90))
                lignes.append([a,t+' · '+face,x,round(yc,4),*np.round([r-l,w,base,haut-base,l-y,r-y],4),g,h])
    for row in lignes:print(*row)
    ecrire(D/'Stations.csv','Coupe,Station,X,Y,Largeur_1m,Largeur_1m90,Sol,Hauteur_sur_sol,Limite_sud,Limite_nord,Appui,Intrados'.split(','),lignes)
    pose=trace()
    x=np.linspace(-16.5,pose[0,0],1150,endpoint=False)
    # Raccord en plan de la dernière travée à la caméra publiée.
    y=np.interp(x,[-16.5,-9.04,-6.10,pose[0,0]],[2.32,2.301,2.395,pose[0,1]])
    route=np.vstack((np.c_[x,y],pose[:,:2]))
    route=route[route[:,0]<=9.84]
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(route,axis=0),axis=1))]
    dm=np.linspace(0,d[-1],math.ceil(d[-1]*100)+1)
    pos=np.c_[np.interp(dm,d,route[:,0]),np.interp(dm,d,route[:,1])]
    tang=np.gradient(pos,axis=0);tang=tang/np.linalg.norm(tang,axis=1)[:,None]
    aud=[];rad=.30
    for l,p,t in zip(dm,pos,tang):
        norm=np.array([-t[1],t[0]])
        tests=[sol_ciel(ray,*(p+r*norm)) for r in np.linspace(-rad,rad,13)]
        assert all(v[0] is not None and v[1] is not None for v in tests),(p,tests)
        zlo=min(u[0] for u in tests);zhi=max(u[0] for u in tests)
        v=min(tests,key=lambda u:u[1])
        sid=min((ray((*p,z),(*norm*i,0),10) for i in [-1,1] for z in (.1,.45,1.,1.6,1.95)),key=lambda u:u[1] if u[1]!=None else 11)
        aud.append([*np.round([l,*p,zlo,zhi,v[1],v[1]-zhi,sid[1]],5),v[3],sid[0]])
    ecrire(D/'Parcours.csv','Chaine_m,X,Y,Sol_bas,Sol_haut,Sous_face,Libre,Recul_lateral,Objet_haut,Objet_lateral'.split(','),aud)
    arr=np.array([row[:8] for row in aud]);jmin=arr.argmin(0);jmax=arr.argmax(0)
    ctrl=dict(profils=len(aud),portee=dm[-1],largeur=rad*2,hauteur=1.95,pas=dm[1],bas=float(arr[:,3].min()),haut=float(arr[:,4].max()),libre=aud[jmin[6]],cote=aud[jmin[7]])
    print('Trajet',ctrl)
    assert ctrl['bas']>-.04 and ctrl['haut']<.04 and ctrl['libre'][6]>1.95 and ctrl['cote'][7]>rad
    # Impact du fût seul, sans les ressauts de la base. Caméra d'origine uniquement.
    scen=json.loads((D/'Calage.json').read_text())
    ctrl['deplacements']={}
    for k,p in [('Modele',[.16,.11])]+[(k,o['corrige']) for k,o in scen.items()]:
        dist=np.linalg.norm(pose[:,:2]-p,axis=1);j=int(dist.argmin());i=np.flatnonzero(dist<.229);film=np.flatnonzero(dist<.229+rad)
        print(k,dist[j],j+1,len(i),len(film))
        ctrl['deplacements'][k]=dict(axe=p,distance=round(float(dist[j]),5),image=j+1,intersections=(i+1).tolist(),large=(film+1).tolist())
    (D/'Verification.json').write_text(json.dumps(ctrl,indent=2,ensure_ascii=False))
if __name__=='__main__':
    analyser();relever()
