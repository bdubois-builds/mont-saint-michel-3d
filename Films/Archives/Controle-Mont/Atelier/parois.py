"""Chercher aussi les grands pans de même orientation, y compris hors des ouvrages nommés."""
from murs import *
M=json.load(open('controle.json'));noms=M['noms']
q=np.load('dessus.npz')['pans'].astype('d')
U,V=q[:,2:4],q[:,4:6]
C=(U+V)*.5;L=np.linalg.norm(V-U,axis=1);D=(V-U)/L[:,None]
res=[]
for low,hi in [(0,2),(2,5),(5,12),(12,40)]:
 # Pour chaque paire partir du pan le plus long.
 sel=np.where((L>low)&(L<=hi))[0]
 tree=cKDTree(C)
 vals=tree.sparse_distance_matrix(cKDTree(C[sel]),hi+.85,output_type='coo_matrix')
 a,b=sel[vals.col],vals.row
 mask=((L[a]>L[b])|((L[a]==L[b])&(a<b)))&(vals.data<(L[a]+L[b])*.5+.85)
 a,b=a[mask],b[mask]
 dot=vec(D[a],D[b])
 a,b=a[dot>.99],b[dot>.99]
 t=vec(C[b]-C[a],D[a]);s=vec(C[b]-C[a],D[a][:,::-1]*[1,-1])
 overlap=np.minimum(L[a]*.5,t+L[b]*.5)-np.maximum(-L[a]*.5,t-L[b]*.5)
 mask=(abs(s)<.72)&(overlap>.55)&(overlap>.65*L[b])
 for i,j,e,o in zip(a[mask],b[mask],s[mask],overlap[mask]):
    mid=C[j]+.5*(C[i]-C[j]-D[i]*((C[i]-C[j])@D[i]))
    def hauteur(k):
        t=np.clip((mid-U[k])@D[k]/L[k],0,1)
        return q[k,[6,8]]*(1-t)+q[k,[7,9]]*t
    h=hauteur(i);g=hauteur(j)
    if abs(g[1]-h[1])>.85 or min(g[1],h[1])-max(g[0],h[0])<.7:continue
    x,y=mid
    res.append(dict(objet1=noms[int(q[i,0])],face1=int(q[i,1]),objet2=noms[int(q[j,0])],face2=int(q[j,1]),x=r(x),y=r(y),z1=r(h[1]),z2=r(g[1]),distance=r(abs(e)),commun=r(o),angle=r(np.degrees(np.arccos(min(1,D[i]@D[j]))))))
res.sort(key=lambda p:-p['commun'])
print(len(q),len(res))
write('parois.csv',res)
print(collections.Counter((r['objet1'],r['objet2'])for r in res).most_common(10))
v=[dict(objet1=noms[i],face1=f,objet2=noms[j],face2=g,surface_m2=r(a),x=r(x),y=r(y),z=r(z),sens=k)for i,f,j,g,a,x,y,z,k in M['faces']]
write('coincidences.csv',v)
