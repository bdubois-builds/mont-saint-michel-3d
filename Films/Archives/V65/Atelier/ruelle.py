"""P027. Compléter la pointe manquante du dernier giron de la ruelle de l’Église."""
import bpy
import numpy as np

CHAUSSEE='Pavés et marches • réseau public'
NEZ='Marches • pierres et nez adoucis'

def construire(a):
    o=a.obj(CHAUSSEE)
    m=o.data
    xyz=np.empty(len(m.vertices)*3,'f')
    m.vertices.foreach_get('co',xyz)
    tr=np.array(o.matrix_world)
    v=xyz.reshape(-1,3)@tr[:3,:3].T+tr[:3,3]
    def point(x,y,z):
        q=np.linalg.norm(v-[x,y,z],axis=1)
        assert q.min()<.0002,(x,y,z,q.min())
        return v[q.argmin()]
    # Sommet du dernier giron, arête de la marche haute et fuite vers l'aval.
    p=point(108.587,5.4253,19.7432)
    q=point(108.8179,5.3326,19.9064)
    t=point(106.4138,7.6178,19.7432)
    # La nouvelle joue prolonge la diagonale en laissant l’allée basse libre.
    g=(t-p)[:2];g/=np.linalg.norm(g)
    u=(q-p)[:2];u/=np.linalg.norm(u)
    r=p[:2]+g*.496
    ext=np.array([108.731,5.714])
    # Dalle pentagonale adossée au giron, nez taillé de 4 mm.
    forme=np.array([p[:2]+.0015*u,q[:2]-.003*u,ext,[108.495,5.782],r+.002*u])
    cote=p[2]+.0108
    verts=[];faces=[]
    def corniche(retrait,h):
        d=np.roll(forme,-1,axis=0)-forme
        d=d/np.linalg.norm(d,axis=1)[:,None]
        n=np.column_stack((-d[:,1],d[:,0]))
        v=n+np.roll(n,1,axis=0)
        xy=forme+retrait*v/np.sum(v*n,axis=1)[:,None]
        verts.extend([[x,y,h] for x,y in xy])
    corniche(0.,19.589)
    corniche(.0003,cote-.005)
    corniche(.004,cote)
    for j in (0,5):
        for k in range(5):
            b=j+k;c=j+(k+1)%5
            faces.append([b,c,c+5,b+5])
    faces.extend([[4,3,2,1,0],[10,11,12,13,14]])
    m=bpy.data.meshes.new('V65 • Ruelle de l’Église • pierre de retour')
    m.from_pydata(verts,[],faces)
    mat=a.obj(NEZ).material_slots[0].material
    assert mat and 'granit' in mat.name.lower()
    m.materials.append(mat)
    quartz=m.color_attributes.new(name='Quartz',type='FLOAT_COLOR',domain='POINT')
    for couleur in quartz.data:couleur.color=(.713,.77,.921,.926)
    m.update()
    assert not m.validate() and m.polygons[-1].normal.z>.99
    a.coll.objects.link(bpy.data.objects.new(m.name,m))
    return dict(materiau=mat.name,aire_dessus_m2=round(m.polygons[-1].area,5),
                cote_m=round(float(cote),5),longueur_reprise_m=.496,
                principe="Compléter le giron à la pointe où la volée débouche de biais. Respecter le nez de marche et le niveau du sentier inférieur.")

