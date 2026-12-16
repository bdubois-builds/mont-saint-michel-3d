"""Contrôle des trajets sauvegardés, dans leur scène et dans les mailles communes du master."""
from trajets import *
from mathutils.bvhtree import BVHTree
from section import coupe
ouvre(dst)
from profils import evaluer
total,err=evaluer()
M=ref()
print(len(bpy.data.scenes),len(bpy.data.libraries),sum(o.is_missing for o in bpy.data.objects))
arr={j:piste(j) for j in [24,25,26,27,28]}
for j,d in DEC.items():
    e=np.abs(arr[24][395:1441]-arr[j][d+395:d+1441])
    print('synchro',j,e.max(0))
    assert e.max()<.0002
resultat={'sommets':total,'ecart_blender':err};traces={}
def ray(a,U):
    q=bvh.ray_cast(Vector(a),Vector(U),18.)
    return (q[-1],noms[index[q[2]]]) if q[0]!=None else (99.,'VIDE')
def stat(a):return [round(float(x),4) for x in (np.min(a),np.median(a),np.max(a))]
def txt(obj):return obj.name.removeprefix('V • ')
def groupe(o):
    n=txt(o)
    if o.name.startswith(('VT • Dix','VT • Seuils','V • Neuf','V • Retour ouest','V • Palier du')):return 'greffe'
    if n.startswith(('SM •','CR • SM •')):return 'chapelle'
    if n.startswith('TC •'):return 'chapelle' if o.name.startswith('V •') else 'acces'
    if n.startswith('CR • ') and 'NS •' not in n:return 'acces'
    return 'voisin'
for j,limits,i0,i1 in [(28,(-18,8,69,9,22,81),0,768),(24,(-19,-22,68,16,-5,81),370,1540)]:
    a=arr[j][i0:i1]
    D=np.linalg.norm(np.diff(a[:,:3],axis=0),axis=1);angle=np.degrees(np.arccos(np.clip((a[:-1,3:]*a[1:,3:]).sum(1),-1,1)))
    print('trajet',j,stat(D*24),stat(angle),i0+angle.argmax()+1)
    resultat[j]={'i0':i0+1,'i1':i1,'longueur':round(float(D.sum()),3),'vitesse':stat(D*24),'angle':stat(angle)}
    visibles=set(o for o in scene(j).objects if not o.hide_render and o.type=='MESH')
    meubles=set(o for o in scene(0).objects if not o.hide_render and o.type=='MESH')
    V=[];F=[];index=[];noms=[];n=0
    W=fixe(avant(j)).inverted()
    fil=traces[j]=[]
    for domaine,lot in [('visite',visibles),('master',meubles)]:
        V=[];F=[];index=[];noms=[];n=0
        for o in sorted(lot,key=lambda o:o.name):
            if not len(o.data.vertices):continue
            bb=boite(o,M)
            if np.any(bb.max(0)<limits[:3]) or np.any(bb.min(0)>limits[3:]):continue
            v,t=geometrie(o,M,True)
            q=v[t]
            sel=((q.min(1)<limits[3:])&(q.max(1)>limits[:3])).all(1)
            if not sel.any():continue
            it,ind=np.unique(t[sel].ravel(),return_inverse=True)
            v=v[it];t=ind.reshape((-1,3))
            if domaine=='master' and os.getenv("PLANS") :
                g=groupe(o)
                if g!='voisin' and (j==28)==('TC • ' in o.name or 'VT • Dix' in o.name):
                    if j==28:
                        # Coupe horizontale par morceaux, +1,30 m depuis chaque sol.
                        P=np.array(W@M.inverted());u=v@P[:3,:3].T+P[:3,3]
                        v0=v.copy();v0[:,2]-=rampe(u[:,0])
                    else:v0=v
                    z=71.65 if j==28 else 73.95
                    l=coupe(v0,t,2,z,(0,1),(limits[0],limits[1],limits[3],limits[4]))
                    if l:fil.append([g,o.name,l])
            V.append(v);F.append(t+n);n+=len(v)
            index.extend([len(noms)]*len(t));noms.append(o.name)
        bvh=BVHTree.FromPolygons(np.concatenate(V),np.concatenate(F),all_triangles=True)
        print(domaine,len(noms),len(index))
        donnees=[];infos=[];gabarit=[];visee=[]
        for i,row in enumerate(a):
            P=row[:3];l=np.array([row[4],-row[3],0]);l/=np.linalg.norm(l)
            rr=bvh.find_nearest(Vector(P))
            loin,objet=ray(P,row[3:])
            visee.append([i+i0+1,*row[3:].round(6),round(loin,4),objet])
            X=[]
            for off in (0,-.2,.2):
                B=P+off*l
                d,r=ray(B,(0,0,-1));u,b=ray(B,(0,0,1))
                X.append([d,u,r,b])
            d,u,r,b=X[0]
            for dz in (.48,.72,.96,1.2,1.44,1.65):
                v0=bvh.find_nearest(Vector(P+[0,0,dz-d]))
                gabarit.append((v0[-1],i+i0+1,dz,noms[index[v0[2]]]))
            h=min(Z[0]+Z[1] for Z in X)
            donnees.append([*P,d,u,rr[-1],h,min(min(Q[:2]) for Q in X),max(Q[0] for Q in X)])
            infos.append([noms[index[rr[2]]],r,b])
        d=np.array(donnees);ic=d[:,5].argmin()
        if domaine=='visite':
            with (p/f'Visees-{j}.csv').open('w') as f:
                w=csv.writer(f,lineterminator='\n')
                w.writerow(['image','est','nord','z','distance_m_99_si_vide','premier_objet'])
                w.writerows(visee)
            if j==24:print('Coudes',[(q[0],q[4]) for q in visee if q[0] in (492,508,545,569,598,625)])
        print('gabarit',min(gabarit))
        print('proche',i0+ic+1,round(d[ic,5],3),infos[ic], 'bas/haut/haut.libre',stat(d[:,3]),stat(d[:,4]),stat(d[:,6]))
        err=(d[:,5]<.29)|(d[:,3]<.75)|(d[:,3]>1.95)|(d[:,6]<1.95)|(d[:,7]<.23)|(d[:,8]>2.01)
        print('alertes',err.sum(),collections.Counter(tuple(infos[i]) for i in np.where(err)[0]).most_common(4))
        for i in np.where(err)[0][::max(1,int(err.sum()/5))]:print(i+i0+1,d[i].round(2))
        resultat[j][domaine]=dict(alertes=int(err.sum()),gabarit=min(gabarit),minimage=int(i0+ic+1),proche=infos[ic][0],distance=stat(d[:,5]),plancher=stat(d[:,3]),cle=stat(d[:,4]),libre=stat(d[:,6]))
        with (p/f'Trajet-{j}-{domaine}.csv').open('w') as f:
            z=csv.writer(f,lineterminator='\n')
            z.writerow(['image','est','nord','Z','camera_sol','camera_plafond','surface_proche','hauteur_min_3_sondes','marge_verticale_min','camera_sol_max','objet_proche','objet_bas','objet_haut'])
            for i,x in enumerate(d):z.writerow([i+i0+1,*x.round(5),*infos[i]])
        if j==28:
            m=M@avant(28).matrix_basis
            stair=[]
            for x in np.arange(2.38,6.451,.01):
                P=m@Vector((x,centre(x),rampe(x)+1.33))
                bas,r=ray(P,(0,0,-1));haut,b=ray(P,(0,0,1));stair.append([x,P.z-bas,P.z+haut,bas+haut])
            ar=np.array(stair);print('nez',ar[1:][np.diff(ar[:,1])>.1,0].round(3),stat(ar[:,3]))
            np.savetxt(p/f'Escalier-{domaine}.csv',ar,fmt='%.5f',header='x,sol,plafond,hauteur_libre',comments='',delimiter=',')
            resultat[j][domaine]['echappee']=stat(ar[:,3])
        del bvh
    print('fin',j)
(p/'Controle.json').write_text(json.dumps(resultat,indent=2,ensure_ascii=False))
(p/'Plans.json').write_text(json.dumps(traces,separators=(',',':'),ensure_ascii=False))

from sondes import mesure
mesure()
