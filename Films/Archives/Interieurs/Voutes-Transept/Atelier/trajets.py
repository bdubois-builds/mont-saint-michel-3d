"""Recaler les couloirs sur les nouveaux sols sans déplacer les extrémités."""
from parametres import *
DEC={24:0,25:1584,26:3792,27:5088}
def parcours(j):
    mat=ref()@fixe(avant(j))
    M=np.array(mat.inverted())
    n=768 if j==28 else 1824
    q=piste(j)[:n].copy();t=np.arange(n)
    q[:,:3]=q[:,:3]@M[:3,:3].T+M[:3,3]
    q[:,3:]=q[:,3:]@M[:3,:3].T
    x=q[:,0]
    if j==28:
        lo,hi=205,498
        q[:,2]+=rampe(x)-ancien(x)
        dz=rampe(x+1.25)-rampe(x)
        dy=centre(x+1.25)-centre(x)
        v=np.c_[0*x+1.25,dy,dz+.06]
        w=lisse((x-.65)/1.64)*lisse((7.35-x)/1.63)
        q[:,3:]+=w[:,None]*(v/np.linalg.norm(v,axis=1)[:,None]-q[:,3:])
    else:
        lo,hi=515,1200
        # Compenser l'ancien emmarchement, en lissant sur une demi-foulée.
        deb=1.48+.756+pente(5.333-x,0.,1.74,HAUSSE-.756,.32)
        fin=1.46+HAUSSE-pente(-x,6.84,7.75,HAUSSE-1.225,.36)
        q[:,2]+=(deb-q[:,2])*lisse((t-533)/45)*lisse((743-t)/42)
        q[:,2]+=(fin-q[:,2])*lisse((t-957)/51)*lisse((1190-t)/43)
        q[:,2]+=HAUSSE*lisse((t-701)/42)*lisse((1008-t)/51)
        w1=lisse((t-565)/53)*lisse((724-t)/64)
        w2=lisse((t-942)/66)*lisse((1187-t)/66)
        a=np.arcsin(np.clip(q[:,5],-1,1))
        u=a+(np.deg2rad(7)-a)*w1+(np.deg2rad(-5)-a)*w2
        q[:,3:5]*=(np.cos(u)/np.cos(a))[:,None];q[:,5]=np.sin(u)
    q[:,3:]/=np.linalg.norm(q[:,3:],axis=1)[:,None]
    return q,mat,lo,hi
def mouvement(j,P):
    o=scene(j).camera;c=o.copy();c.name='VT • '+o.name
    ac=c.animation_data.action=o.animation_data.action.copy()
    ac.name='VT • '+o.name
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
        if i<hi:
            e=Euler(tuple(x[k,1] for x in tab[3:]))
            v=A.to_3x3()@Vector(Q[i,3:])
            for u,val in enumerate(v.to_track_quat('-Z','Y').to_euler('XYZ',e)):tab[3+u][k,1]=val
    for f,v in zip(fs,tab):
        f.keyframe_points.foreach_set('co',v.ravel())
        f.update()
    return c
