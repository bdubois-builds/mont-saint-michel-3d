"""Remplacement réversible des deux pans de photogrammétrie. Repère métrique de la V46."""
from terrasses import *
from talus import creer
MASQUE='V47 • Dépose des bords ouverts'
KEY='V47 • Raccord au granite'
ROCHE='Versants et grève du Mont'
OUEST='Tribunes et bâtiments monastiques'
EST='Châtelet et logis'
NOMS=('Massif sous les deux arcades','Parement en assises du mur ouest','Glacis en dalles et rive du talus','Parapet et contreforts du palier','Gargouilles de la terrasse','Soubassement sous les logis','Moellons du jardin des logis','Chaperons et exutoires','Plate-bande contre les logis','Allée en sable et dalles de rive','Double volée en granit','Montants et main courante','Rochers sous le Poulain et le parvis','Branches et ramures','Frondaisons des logis et du versant','Buissons dans les failles')
def coords(o,data):
 v=np.empty(len(data)*3,'f');data.foreach_get('co',v)
 m=np.array(o.matrix_world)
 return v.reshape(-1,3)@m[:3,:3].T+m[:3,3]
def caler(s):
    from scipy.spatial import cKDTree
    res={}
    for n in (OUEST,EST):
        ob=s.objects[n];assert not ob.data.library and MASQUE not in ob.modifiers
        x,y,z=coords(ob,ob.data.vertices).T
        if n==OUEST:
            u,d=O.uv(x,y)
            k=(x<-35.08)&(x>-69)&(y<-18)&(z<58.12)&(x<-60.41)
            k|=(u>-.89)&(u<23.04)&(d>-5.42)&(z<63.766)&(z>44)
            k|=(x> -36.34)&(x< -19.9)&(y< -30.37)&(z<59.61)
            k|=(x> -17.37)&(x< -6.53)&(y< -29.64)&(z<67.19)
            k|=(x< -61.83)&(y<-29.24)&(z<60.13)
            k|=(u>-.91)&(u<22.98)&(d>-2.236)&(z<64.101)&(z>62)
            k|=(u>-.32)&(u<22.31)&(d>-9.31)&(d<-.31)&(z<63.94)&(z>61.42)
            # Conserver les façades supérieures et les cours hors emprise.
            k&=y< -17.41
        else:
            u,d=E.uv(x,y)
            k=(x>31.58)&(y<-.61)&(u>-1.32)&(d> -7.65)&(u<23.9)&(z<65.55)
            k|=(x>38)&(x<49.95)&(y<-5.35)&(z<66.05)&(u<19.98)
        ids=np.flatnonzero(k).tolist()
        assert 0<len(ids)<.5*len(k)
        g=ob.vertex_groups.new(name=MASQUE);g.add(ids,1.,'REPLACE')
        mod=ob.modifiers.new(MASQUE,'MASK');mod.vertex_group=MASQUE;mod.invert_vertex_group=True
        res[n]=len(ids)
    ob=s.objects[ROCHE];assert not ob.data.library
    pts=coords(ob,ob.data.vertices)
    d=np.load(D/'socle.npz')['delta']
    err,i=cKDTree(pts[:,:2]).query(d[:,:2])
    ok=err<.075;assert ok.sum()>.95*len(d),[ok.sum(),len(d),err.max()]
    if not ob.data.shape_keys:ob.shape_key_add(name='Basis')
    k=ob.shape_key_add(name=KEY,from_mix=False)
    axis=ob.matrix_world.to_3x3().inverted()@Vector((0,0,1))
    for j,h in zip(i[ok],d[ok,2]):k.data[int(j)].co+=axis*float(h)
    # Abaisser uniquement le terrain qui traversait le sol sous les arcades.
    u,v=O.uv(*pts[:,:2].T)
    dz=63.321-.0295*u-.015*v-.078-pts[:,2]
    ids=np.flatnonzero((v>-11.48)&(v<-.92)&(u>-.55)&(u<22.85)&(dz<0)&(dz> -2.0))
    for j in ids:k.data[int(j)].co+=axis*float(dz[j])
    k.value=1.;res[ROCHE]=int(ok.sum());res['sous les dalles']=len(ids)
    return res
def construire(s):
 col=bpy.data.collections.new(COL);s.collection.children.link(col)
 objs=[Maille('V47 • %02d · %s'%(i+1,n))for i,n in enumerate(NOMS)]
 ouest(*objs[:5]);est(*objs[5:12]);retours(objs[0],objs[1],objs[2],objs[5],objs[10],objs[11]);creer(*objs[12:])
 res=terminer(col,objs);reprises=caler(s);bpy.context.view_layer.update()
 print('Lots',res,'raccords',reprises)
 return res,reprises

