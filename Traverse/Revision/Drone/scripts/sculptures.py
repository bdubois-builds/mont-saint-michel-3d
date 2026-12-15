"""Deux reliefs singuliers en pierre de Caen, dérivés des détails 033 et 034."""
from pathlib import Path
import numpy as np
import bpy

DETAILS=(
    ('033','dragon','Dragon ailé et palmettes','Écoinçon • Églantine 8.006',(-24.161,29.478,78.36),3),
    ('034','vendangeur','Vendangeur et sarments','Écoinçon • Églantine 8.003',(-3.288,32.553,78.36),1),
)
MARQUE='msm_relief_photo'
PREFIXE='Écoinçon sculpté • '

def _verifier(co,tri,nb):
    assert np.isfinite(co).all() and tri.min()==0 and tri.max()==len(co)-1
    a,b,c=co[tri].astype('f8').transpose(1,0,2)
    normal=np.cross(b-a,c-a)
    assert np.linalg.norm(normal,axis=1).min()>1.e-8
    volume=float(np.einsum('ij,ij->',normal,a)/6.)
    assert volume>0.
    ar=np.concatenate((tri[:,(0,1)],tri[:,(1,2)],tri[:,(2,0)]),axis=0)
    p=ar[:,0].astype('i8')*len(co)+ar[:,1]
    q=ar[:,1].astype('i8')*len(co)+ar[:,0]
    assert np.array_equal(np.sort(p),np.sort(q)) and len(np.unique(p))==len(p)
    racines=np.arange(len(co))
    while True:
        init=racines.copy()
        np.minimum.at(racines,ar[:,0],racines[ar[:,1]])
        racines=racines[racines]
        if np.array_equal(racines,init):break
    liste=np.unique(racines)
    assert len(liste)==nb
    # Chaque composante est ancrée dans le fond de l'écoinçon à y = -0,070 m.
    attaches=[float(co[racines==i,1].max()+.070)for i in liste]
    assert min(attaches)>.003
    x,y,z=co.T
    r=(.38**2+.612**2)/(.76)
    marge=np.sqrt((.5+r-.38-np.abs(x))**2+(z-2.025)**2)-r-.119
    assert float(marge.min())>.02 and float(z.max())<2.792
    return dict(sommets=len(co),triangles=len(tri),volumes_fermes=nb,volume_m3=volume,
                saillie_m=float(-y.min()-.07),ancrages_m=attaches,
                marge_profil_arc_m=float(marge.min()),marge_frise_m=float(2.795-z.max()))

def appliquer():
    """Remplacer uniquement les deux données liées, sans toucher aux matrices ni à la frise."""
    scene=bpy.context.scene
    bpy.context.view_layer.update()
    sorties={}
    travaux=[]
    with np.load(Path(__file__).with_suffix('.npz'),allow_pickle=False)as archive:
        for ref,motif,nom,objet,centre,nb in DETAILS:
            o=scene.objects[objet]
            assert np.max(np.abs(np.array(o.matrix_world.translation)-centre))<.001
            assert o.type=='MESH' and o.matrix_world.to_3x3().determinant()>0
            assert len(o.material_slots)==1 and o.material_slots[0].material.name.startswith('Caen')
            co,tri=archive[motif+'_xyz'],archive[motif+'_tri']
            sorties[ref]=dict(objet=objet,motif=nom,**_verifier(co,tri,nb))
            if o.get(MARQUE)==ref:
                assert o.data.name==PREFIXE+nom and len(o.data.polygons)==len(tri)
                continue
            assert o.data.name=='Écoinçon • Églantine 8'
            travaux.append((o,ref,nom,co,tri))
    for o,ref,nom,co,tri in travaux:
        mat=o.material_slots[0].material
        mesh=bpy.data.meshes.new(PREFIXE+nom)
        mesh.from_pydata(co.tolist(),[],tri.tolist())
        mesh.materials.append(mat)
        assert not mesh.validate()
        mesh.shade_smooth()
        mesh.update()
        o.data=mesh
        o[MARQUE]=ref
        o['Emplacement']='Interprétation locale selon le cadrage du contrôle. Travée historique incertaine.'
    bpy.context.view_layer.update()
    return sorties
