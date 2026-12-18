"""Comparer le modèle issu de la PR 40 et le master V41 sur les mêmes rayons."""
from mesurer import *
from tour_boucle import zone
from collections import Counter
if __name__=='__main__':
    data={name:arbre(name,(119,149,22,51))[1] for name in ['claude','apres']}
    familles={'parapet':('Bastion • parapet','Bastion • chape','Bastion • couvertine'),'guérite':('Guérite',),'toit du logis':('Logis • couverture',)}
    M={k:[]for k in familles}
    # La distance à la surface 3D de la guérite permet de distinguer les retours sur le flanc.
    def local(nom,part):
        V=[];F=[]
        for i,k,w,f,p,m in geometrie(nom):
            if any(a in k for a in familles[part]) and k.startswith(('V40','V41')):
                F.extend((f+len(V)).tolist());V.extend(w.tolist())
        return BVHTree.FromPolygons(V,F,all_triangles=True)
    surfaces={k:[local(n,k)for n in data]for k in familles}
    distances={k:[]for k in familles}
    result={}
    with (D/'Mesures/rayons-PR40.csv').open('w')as f:
        out=csv.writer(f,lineterminator='\n');out.writerow(['famille','x','y','laser','PR40','V41','distance3D_PR40','distance3D_V41'])
        for a,b,g,c0,rn,nr in np.load(D/'Mesures/boucle.npy'):
            if g<19 or not zone(float(a),float(b),.3):continue
            u,n=data['claude'](a,b);v,m=data['apres'](a,b)
            for k,sub in familles.items():
                if any(s in n for s in sub) and any(s in m for s in sub):
                    M[k].append([u-g,v-g,v-u])
                    dist=[t.find_nearest((a,b,g))[-1]for t in surfaces[k]]
                    distances[k].append([*dist,v-g])
                    out.writerow([k,r(a),r(b),r(g),r(u),r(v),*[r(x) for x in dist]])
    for k,t in M.items():
        a,b,d=np.array(t).T
        result[k]={'PR40':stats(a),'V41':stats(b),'modification_verticale_mediane':r(np.median(d))}
    def bilan(v):
        return dict(n=len(v),mediane=r(np.median(v)),p90=r(np.percentile(v,90)),moins20=int((v<.2).sum()))
    for part,t in distances.items():
        a,b,d=np.array(t).T
        k=abs(d)>1
        result[part+'_3D']=dict(PR40=bilan(a),V41=bilan(b),V41_sur_ecarts_verticaux_sup_1m=bilan(b[k]))
        print(part,result[part+'_3D'])
    (D/'Mesures/comparaison-PR40.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
