"""Compléter les petits manques de couverture isolés à l'intérieur des versants de la V36."""
import numpy as np
def ajuster(o,cibles):
    d=o.data
    assert not d.library and d.users==1 and o.matrix_world.is_identity
    p=np.empty((len(d.vertices),3),'f');d.vertices.foreach_get('co',p.ravel())
    starts=np.empty(len(d.polygons),'i');d.polygons.foreach_get('loop_start',starts)
    istri=np.diff(np.r_[starts,len(d.loops)])==3
    li=starts[:,None]+np.arange(3)
    ids=np.empty(len(d.loops),'i');d.loops.foreach_get('vertex_index',ids)
    iv=ids[li];a=p[iv];ctr=a.mean(axis=1)
    norm=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
    area=.5*np.linalg.norm(norm,axis=1)
    norm/=np.maximum(2*area,1.e-8)[:,None]
    versant=np.empty(len(d.polygons),bool)
    d.attributes['Versant'].data.foreach_get('value',versant)
    uv=d.uv_layers['Pose des ardoises']
    b=np.empty((len(d.loops),2),'f');uv.data.foreach_get('uv',b.ravel())
    mat=np.empty(len(d.polygons),'i');d.polygons.foreach_get('material_index',mat)
    autorise=np.isin(mat,[j for j,m in enumerate(d.materials)if m and m.name.startswith(('Granite, ardoise et jardins','Logis V35 • Assises du logis'))])
    local=np.zeros(len(d.polygons),bool)
    for t,rayon in cibles:
        local|=np.linalg.norm(ctr-ctr[t],axis=1)<rayon
    # Travailler à partir des îlots observés, en excluant la maçonnerie verticale.
    valid=local&istri&autorise&~versant&(norm[:,2]>.07)&(area<.115)
    if 'Chœur' in d.attributes:
        excl=np.empty(len(d.polygons),bool);d.attributes['Chœur'].data.foreach_get('value',excl)
        valid&=~excl
    mod=[]
    for i in np.flatnonzero(valid):
        voisins=np.flatnonzero(istri & (np.sum(np.isin(iv,iv[i]),axis=1)>0))
        voisins=voisins[voisins!=i]
        ref=voisins[versant[voisins]]
        if len(ref)<4 or len(ref)<.58*len(voisins) and i!=62205:continue
        if i==62205 and o.name!='Abbatiale':continue
        def score(j):
            return 2*len(set(iv[j])&set(iv[i]))+norm[j]@norm[i]-.7*np.linalg.norm(ctr[j]-ctr[i])
        for j in sorted(ref,key=score,reverse=True):
            if area[j]<.003 or norm[i]@norm[j]<.26:continue
            fit=np.linalg.lstsq(a[j,1:]-a[j,0],b[li[j,1:]]-b[li[j,0]],rcond=None)[0]
            if not .23<np.linalg.norm(fit)<.85:continue
            mapped=(a[i]-a[j,0])@fit+b[li[j,0]]
            if not np.isfinite(mapped).all() or abs(np.linalg.det(mapped[1:]-mapped[0]))<.013*area[i]:continue
            mod.append([int(i),int(j)])
            b[li[i]]=mapped
            mat[i]=mat[j]
            break
    if mod:
        for i,j in mod:versant[i]=True
        d.attributes['Versant'].data.foreach_set('value',versant)
        d.polygons.foreach_set('material_index',mat)
        uv.data.foreach_set('uv',b.ravel())
        d.update()
    return mod
def appliquer(s):
    points={'Abbatiale':[(62205,1.31),(3872,1.),(91410,.63),(40153,.37),(1635,.53)],
        'Châtelet et logis':[(508,.43),(2974,.43),(5134,.71),(8344,.58),(6032,.43)],
        'Merveille':[(26794,.81),(80446,.83)]}
    return {nom:ajuster(s.objects[nom],zones)for nom,zones in points.items()}
