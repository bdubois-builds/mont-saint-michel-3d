"""Déformation des deux trajets, raccord à distance constante sur le temps existant."""
from parametres import *
DEC={24:0,25:1584,26:3792,27:5088}
def reparti(p,q,lo,hi):
    # Conserver les vitesses et les directions de part et d'autre de la zone.
    def cumul(v):return np.r_[0,np.cumsum(np.linalg.norm(np.diff(v[:,:3],axis=0),axis=1))]
    l=slice(lo,hi+1)
    a,b=cumul(p[l]),cumul(q[l])
    t=lisse(a/a[-1])
    u=a+t*(b[-1]-a[-1])
    return np.interp(u,b,np.arange(lo,hi+1))
def parcours(j):
    n=768 if j==28 else 1824
    r=avant(j)
    mat=ref()@fixe(r)
    M=np.array(mat.inverted())
    p=piste(j)[:n]
    p[:,:3]=p[:,:3]@M[:3,:3].T+M[:3,3]
    p[:,3:]=p[:,3:]@M[:3,:3].T
    q=p.copy();t=np.arange(n,dtype=float)
    if j==28:
        x=p[:,0]
        q[:,1]+=DN*lisse((x-2.38)/4.18)
        q[:,2]+=rampe(x)
        # Le regard devance légèrement le changement de direction.
        w=lisse((x-1.)/1.86)*lisse((7.03-x)/1.18)
        y=centre(x+1.36)-centre(x)
        z=rampe(x+1.36)-rampe(x)
        f=np.stack([x*0+1.36,y,z+.045],1)
        q[:,3:]=p[:,3:]*(1-w[:,None])+w[:,None]*f/np.linalg.norm(f,axis=1)[:,None]
        fenetres=[(204,497)]
    else:
        q[:,1]-=DS*(lisse((t-529)/64)-lisse((t-1210)/82))
        fenetres=[(395,693),(1085,1440)]
    for a,b in fenetres:t[a:b+1]=reparti(p,q,a,b)
    # Lisser la reprise du panoramique dans les deux coudes en conservant les extrémités.
    if j==24:
        w=np.exp(-.5*(np.arange(-18,19)/6.)**2)
        for a,b in [(449,641),(1164,1360)]:
            f=lisse(np.minimum(np.arange(b-a),np.arange(b-a)[::-1])/24.)
            t[a:b]+=f*(np.convolve(t[a-18:b+18],w/w.sum(),"valid")-t[a:b])
    Q=np.array([np.interp(t,np.arange(n),u) for u in q.T]).T
    if j==24:
        # Faire précéder chaque coude par le regard, sans viser le parement intérieur.
        frames=np.arange(1,n+1)
        masque=lisse((frames-438.)/27)*lisse((625.-frames)/23)
        clefs=[427,455,472,492,508,525,545,569,580,594,609,625]
        noyau=np.exp(-.5*(np.arange(-15,16)/5.)**2)
        def angle(v):return np.radians(np.convolve(np.interp(frames,clefs,v),noyau/noyau.sum(),'same'))
        a=angle([0,2,16,53,79,89,83,59,48,27,7,1])
        d=angle([1,0,-2,-4,-4,-5,-6,-7,-7,-8,-9,-10])
        cible=np.stack([-np.cos(a)*np.cos(d),-np.sin(a)*np.cos(d),np.sin(d)],1)
        Q[:,3:]+=masque[:,None]*(cible-Q[:,3:])
    Q[:,3:]/=np.linalg.norm(Q[:,3:],axis=1)[:,None]
    return Q,mat,fenetres[0][0],fenetres[-1][1]
def mouvement(j,P):
    o=scene(j).camera;c=o.copy();c.name='V • '+o.name
    ac=c.animation_data.action=o.animation_data.action.copy()
    ac.name='V • '+o.name
    Q,M,lo,hi=P;off=DEC.get(j,0)
    A=(ref()@fixe(o.parent)@o.matrix_parent_inverse).inverted()@M
    fs=sorted(ac.fcurves,key=lambda f:(f.data_path,f.array_index))
    assert len(fs)==6 and o.rotation_mode=='XYZ'
    tab=[]
    for f in fs:
        co=np.empty((len(f.keyframe_points),2),'f')
        f.keyframe_points.foreach_get('co',co.ravel())
        assert np.array_equal(co[:,0],np.arange(1,scene(j).frame_end+1))
        tab.append(co)
    # Les angles existants peuvent comporter des tours complets.
    for i in range(lo+1,len(Q) if j==28 else hi):
        k=i+off
        for u,val in enumerate(A@Vector(Q[i,:3])):tab[u][k,1]=val
        if (j==28 and i<hi) or any(a<i<b for a,b in [(395,693),(1085,1440)]):
            e=Euler(tuple(x[k,1] for x in tab[3:]))
            v=A.to_3x3()@Vector(Q[i,3:])
            for u,val in enumerate(v.to_track_quat('-Z','Y').to_euler('XYZ',e)):tab[3+u][k,1]=val
    for f,v in zip(fs,tab):
        f.keyframe_points.foreach_set('co',v.ravel())
        f.update()
    return c
