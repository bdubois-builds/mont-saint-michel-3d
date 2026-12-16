from parametres import *
from section import coupe
from mathutils.bvhtree import BVHTree
def mesure():
    M=ref()
    def mailles(*prefix):
        for o in scene(0).objects:
            if o.type=='MESH' and o.name.removeprefix('VT • ').removeprefix('V • ').startswith(prefix):
                yield geometrie(o,M,True)
    def arbre(*prefix):
        V=[];F=[];n=0
        for v,t in mailles(*prefix):
            V.append(v);F.append(t+n);n+=len(v)
        return BVHTree.FromPolygons(np.concatenate(V),np.concatenate(F),all_triangles=True)
    def lire(arb,x,y,z,s):
        v=arb.ray_cast((x,y,z),(0,0,s),16)[0]
        if v is None:raise ValueError((x,y,z,s))
        return v.z
    dalle=arbre('Croisée et deux bras du transept')
    resultat={};traces={}
    with (p/'Sondages.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['crypte','est','nord','sol','intrados','sommet_maillage','sous_face','dallage','intervalle'])
        for k,N in [('TC',12.726+DN),('SM',-12.303-DS)]:
            ban=['TC • Deux travées','TC • Pénétrations','TC • Arc en plein','TC • Badigeon','TC • Piles et'] if k=='TC' else ['SM • Petit appareil','SM • Claveaux','CR • SM •']
            vout=arbre(*ban)
            sol=arbre('TC • Dallage de pierre') if k=='TC' else arbre('SM • Dallage','SM • Lit de sable')
            P=[]
            for x in np.arange(-72,73)/20:
                for y in np.arange(-50,51)/20+N:
                    vals=[lire(a,x,y,z,s) for a,z,s in [(sol,74.3,-1),(vout,74.3,1),(vout,80.2,-1),(dalle,80,1),(dalle,81,-1)]]
                    r=vals+[vals[3]-vals[2]]
                    P.append(r);w.writerow([k,round(x,5),round(y,5),*np.round(r,5)])
            a=np.array(P)
            resultat[k]={'n':len(P),'min':a.min(0).round(4).tolist(),'mediane':np.median(a,axis=0).round(4).tolist(),'max':a.max(0).round(4).tolist()}
            print('grille',k,resultat[k])
            # Mesurer aussi le contact de chaque volume de raccord et ses deux faces.
            r=arbre('Reins et blocage • '+('Trente-Cierges' if k=='TC' else 'Saint-Martin'))
            marge=[]
            for x in np.arange(-72,73)/20:
                for y in np.arange(-50,51)/20+N:
                    bot=lire(r,x,y,74.3,1);haut=lire(r,x,y,80.51,-1)
                    u=a[len(marge)]
                    marge.append((bot-u[1],bot-u[2],haut-u[3],haut-bot))
            v=np.array(marge)
            resultat[k]['reins']=dict(min=v.min(0).round(5).tolist(),max=v.max(0).round(5).tolist(),mediane=np.median(v,0).round(5).tolist())
            print('reins',k,resultat[k]['reins'])
            for v,t in mailles(*ban,*(['TC • Dallage de pierre'] if k=='TC' else ['SM • Dallage','SM • Lit de sable'])):
                traces.setdefault(k,[]).extend(coupe(v,t,0,.002,(1,2),(-22,69,22,82)))
        for v,t in mailles('Croisée et deux bras du transept'):
            traces.setdefault('dalle',[]).extend(coupe(v,t,0,.002,(1,2),(-22,69,22,82)))
    (p/'Grilles.json').write_text(json.dumps(resultat,indent=1))
    (p/'Section.json').write_text(json.dumps(traces,separators=(',',':')))
if __name__=='__main__':ouvre(dst);mesure()
