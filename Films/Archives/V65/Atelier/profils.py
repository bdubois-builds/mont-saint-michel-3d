"""Deux coupes de la même maquette aux mêmes points, V64 puis V65."""
from commun import *
from scene import BASE,CIBLE
import reseau

def relever():
    dossier=lire('Controle/validation.json')
    donnees=dict(coupes=[],passage={},unite='m')
    pts=[]
    for fiche in dossier['cibles'][1:]:
        a,b=np.array(fiche['sondes'])
        # 41 sondes d'approche, les deux témoins et 41 sondes de sortie.
        u=(b-a)[:2]
        L=np.linalg.norm(u)
        t=np.r_[np.arange(-41,0)*.01,np.linspace(0,L,11),L+np.arange(1,42)*.01]
        p=np.repeat(a[None],len(t),axis=0)
        p[:,:2]+=t[:,None]*(u/L)
        p[:,2]=max(a[2],b[2])+.18
        pts.extend(p)
        donnees['coupes'].append(dict(axe=fiche['voie'],bande=fiche['avant']['bande'],temoins=[41,51],
            origine=a[:2],direction=u/L,abscisses=t.round(6)))
    k=dossier['cibles'][0]['voie']
    for suffixe,etat in [('v64','avant'),('apres','apres')]:
        r=next(q for q in lire('Controle/reseau-'+suffixe+'.json')['voies'] if q['id']==k)
        q=reseau.axe(r)
        donnees['passage'][etat]=dict(axe=q[:,0,:2].round(5),droite=q[:,2,:2].round(5))
    for scene,etat in [(BASE,'avant'),(CIBLE,'apres')]:
        bpy.ops.wm.open_mainfile(filepath=str(scene.resolve()),load_ui=False,use_scripts=False)
        s=bpy.context.scene
        actif(s)
        s.frame_set(1)
        assert not any(b.is_missing for b in bpy.data.libraries)
        if etat=='avant':
            from calvaire import SOCLE
            o=s.objects[SOCLE].evaluated_get(bpy.context.evaluated_depsgraph_get())
            # Contours réels des gradins au pied de la croix.
            plans=[]
            for f in o.data.polygons:
                h=(o.matrix_world@f.center).z
                if f.normal.z>.995 and 27.60<h<28.8 and f.area>.05:
                    q=np.array([o.matrix_world@o.data.vertices[v].co for v in f.vertices])
                    plans.append(dict(z=round(h,5),contour=q[:,:2].round(5)))
            donnees['socle']=sorted(plans,key=lambda q:q['z'])
        z,_,ind,noms=reseau.sonder(s,np.array(pts))
        for i,c in enumerate(donnees['coupes']):
            sl=slice(i*93,(i+1)*93)
            h=z[sl]
            c[etat]=[round(float(a),5)if np.isfinite(a) else None for a in h]
            c['objets_'+etat]=sorted({noms[j] for j in ind[sl] if j>=0})
            a,b=c['temoins']
            f=dossier['cibles'][i+1]
            ecart=f['avant']['ecart'] if etat=='avant' else f['saut_m']
            print(c['axe'],etat,h[b]-h[a],ecart,int(np.isfinite(h).sum()),flush=True)
            assert abs(h[b]-h[a]-ecart)<.001
    ecrire('Controle/profils.json',donnees)
    print('FIN',flush=True)

if __name__=='__main__':relever()
