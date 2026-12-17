"""Reprises V33 réversibles. Aucun fichier source n'est enregistré en place."""
from site33 import *
cle='V33 • Appareils remplacés'
def reserver(obj,face_ids):
    """Réserver seulement les anciennes faces, sans renuméroter les masques antérieurs."""
    if obj.data.library:obj.data=obj.data.copy()
    me=obj.data
    key=cle
    assert me.attributes.get(key) is None
    selection=np.zeros(len(me.polygons),dtype=bool)
    selection[list(face_ids)]=True
    me.attributes.new(key,'BOOLEAN','FACE').data.foreach_set('value',selection)
    mod=obj.modifiers.new(key,'NODES')
    g=bpy.data.node_groups.new(key,'GeometryNodeTree')
    mod.node_group=g
    for sens in ('INPUT','OUTPUT'):
        g.interface.new_socket(name='Géométrie',in_out=sens,socket_type='NodeSocketGeometry')
    a=g.nodes.new('NodeGroupInput')
    d=g.nodes.new('GeometryNodeDeleteGeometry')
    d.domain='FACE'
    t=g.nodes.new('GeometryNodeInputNamedAttribute')
    t.data_type='BOOLEAN'
    t.inputs['Name'].default_value=key
    b=g.nodes.new('NodeGroupOutput')
    a.location=(-465,100)
    t.location=(-475,-68)
    b.location=(230,100)
    g.links.new(a.outputs[0],d.inputs['Geometry'])
    g.links.new(t.outputs['Attribute'],d.inputs['Selection'])
    g.links.new(d.outputs[0],b.inputs[0])
    return int(selection.sum())

def blocs(o,paires):
    # Les blocs sont triangulés dans le secteur exporté. On suit les connexions,
    # pour retirer chaque bloc complet et conserver ses voisins.
    me=o.data;xyz=sommets(o)
    edges=np.empty(2*len(me.edges),'i');me.edges.foreach_get('vertices',edges)
    parent=list(range(len(xyz)))
    def rac(i):
        while i!=parent[i]:
            parent[i]=parent[parent[i]];i=parent[i]
        return i
    for i,j in edges.reshape(-1,2).tolist():parent[rac(j)]=rac(i)
    _,ind,taille=np.unique([rac(i)for i in range(len(xyz))],return_inverse=True,return_counts=True)
    ind=ind.ravel()
    mil=np.array([np.bincount(ind,a)/taille for a in xyz.T]).T
    m=np.zeros(len(mil),bool)
    for a,b in paires:
        d=(b-a)[:2];l=np.linalg.norm(d);d/=l
        q=mil-a
        t=q[:,:2]@d
        m|=(abs(q[:,0]*d[1]-q[:,1]*d[0])<.263)&(t>-.045)&(t<l+.045)&(q[:,2]<(b[2]-a[2])*t/l+.17)
    ids=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',ids)
    deb=np.empty(len(me.polygons),'i');me.polygons.foreach_get('loop_start',deb)
    return np.flatnonzero(m[ind[ids[deb]]]),int(m.sum())

def ajouter(s):
    assert not any(o.name.startswith('V33 •')for o in s.objects)
    o=s.objects[mun];v=sommets(o);masque=[];paires=[]
    for row in csv.DictReader((J/'Depose.csv').open()):
        k=int(row['face'])
        a,b,c,d=v[list(o.data.polygons[k].vertices)]
        p=(a+d)*.5;q=(b+c)*.5
        cible=[float(row[i])for i in 'xyzuvw']
        assert np.allclose(np.r_[p,q],cible,atol=.0001,rtol=0),k
        masque.extend(range(k-9,k+1));paires.append((p,q))
    assert len(set(masque))==len(masque)
    m=s.objects['Moellons • '+mun]
    decoupe,n=blocs(m,paires)
    compte=[reserver(o,masque),reserver(m,decoupe),n]
    print('Faces de mur, faces de décors et blocs masqués',compte,flush=True)
    with bpy.data.libraries.load(str(B/'Ensemble.blend'),link=False)as(a,b):
        b.collections=[x for x in a.collections if x.startswith('V33 •')]
    assert len(b.collections)==1
    col=b.collections[0]
    s.collection.children.link(col)
    s['V33 / Réserves']=compte
    s['V33 / Réversibilité']='Masquer la collection V33 et désactiver les deux modificateurs « '+cle+' » sur les murets et leurs moellons.'
    return col

if __name__=='__main__':
    mont='mont' in sys.argv
    nom='Mont-V33' if mont else 'Terrasses'
    s=ouvrir(master) if mont else secteur()
    def etat():
        return (s.camera.name,s.frame_start,s.frame_end,s.render.fps,len([o for o in s.objects if o.animation_data]))
    avant=etat()
    assert s.frame_end==(2304 if mont else 216)
    collection=ajouter(s)
    assert len(collection.all_objects)==len(list(csv.DictReader(open(J/'Maillages.csv'))))
    s.name='V33 • '+('Mont complet • Terrasses' if mont else 'Jardins suspendus et arrière-cours')
    d=bpy.data.collections.new('33   Terrasses • Quatorze cadrages')
    s.collection.children.link(d)
    with (J/'Vues.csv').open('w') as f:
        table=csv.writer(f)
        table.writerow(['vue','x','y','z','qw','qx','qy','qz','focale','exposition','decentrement_y'])
        for i,cadre in enumerate(cadres(),1):
            p,q,l,ev,dy=cadre
            nouvelle(s,d,'V33 / %02d • Terrasses'%i,cadre)
            table.writerow([i,*p,*q,l,ev,dy])
    d.hide_viewport=True
    s['V33 / Études']='Collection 33, vues fixes, ratio 16:9 et exposition EV de chaque caméra, à l’image 39 du secteur.'
    s['V33 / Sources']='Interprétation des jardins et des cours arrière dans le repère du film. Voir le carnet.'
    if not mont:
        s.frame_set(39)
        s.render.filepath='//Images/Montee-'
    assert avant==etat()
    chemin=Path(os.getenv('SORTIE',B))/(nom+'.blend')
    print('Prêt',avant,chemin,[i.filepath for i in bpy.data.libraries],flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(chemin),compress=True,relative_remap=False)
    print('Écrit',chemin.stat().st_size)
