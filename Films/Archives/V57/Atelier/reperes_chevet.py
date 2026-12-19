"""Plans des faces et centres des verrières en coordonnées de l’abbatiale."""
from lieux import *
def baies(j):
    v,t,m=get(j,local)
    u=v[t[m==1]]
    n=np.cross(u[:,1]-u[:,0],u[:,2]-u[:,0]);k=(np.linalg.norm(n[:,:2],axis=1)>abs(n[:,2])*2);u=u[k];n=n[k];a=np.round(np.rad2deg(np.arctan2(n[:,1],n[:,0])))%180
    b=[]
    for alpha,n in Counter(a).most_common(5):
        if n<320:continue
        p=u[a==alpha].reshape(-1,3);p=p[p[:,2]<88.4]
        e=np.linalg.eigh(np.cov(p[:,:2].T))[1][:,0]
        if j in (1498,1499,1500,1505,1506):orient=(0,1 if j<1502 else -1)
        else:orient=p[:,:2].mean(0)-[26.1,6.83] if j==1501 else p[:,:2].mean(0)-[30,0.14]if j==1502 else p[:,:2].mean(0)-[26.18,-6.60]if j==1503 else p[:,:2].mean(0)-[20,-9.82]
        if e@orient<0:e=-e
        ax=np.array([-e[1],e[0]])
        l=p[:,:2]@ax;d=np.median(p[:,:2]@e)
        c=ax*(l.min()+l.max())*.5+e*d
        w=np.ptp(l)
        # Profondeur du revers à l’extérieur de l’encadrement.
        q=v[t[m==6]].reshape(-1,3)
        k=(abs((q[:,:2]-c)@ax)<w*.5+.276)&(q[:,2]>80.02)&(q[:,2]<82.1)
        co=((q[k,:2]-c)@e)
        co=co[abs(co)<.65]
        f=v[t[m==6]]
        f=f[(f[:,:,2].min(1)<81)&(f[:,:,2].max(1)>81)]
        f=f[:,:,:2].reshape(-1,2)
        r=(f-c)@e
        dep=np.median(r[np.abs(r-.329)<.025])
        h=(f[(np.abs(r-dep)<.002)]-c)@ax
        h=h[abs(h)<w*.5+.57]
        assert len(h)>0
        b.append([*c,*e,w,dep,h.min(),h.max()])
    return sorted(b,key=lambda u:np.arctan2(u[3],u[2]))
if __name__=='__main__':
    d={j:baies(j) for j in range(1498,1507)}
    for j,r in d.items():
        for x,y,a,b,w,h,l,u in r:print(j,'%.2f,%.2f / %.1f %.2f %.2f'%(x,y,np.degrees(np.arctan2(b,a)),w,h))
    for j in (584,585):
        v,t,m=get(j,local)
        d[j]=v[abs(v[:,2]-(89.9 if j==584 else 89.8))<.001].reshape(-1,4,3).tolist()
    json.dump(d,open('Mesures/baies.json','w'),indent=1)

