from maillage import *
s=ouvrir(V30/'Scenes/Mont-V30.blend')
# Ne garder que les objets environnants pour la version transportable. Conserver le grain et les UV.
dg=bpy.context.evaluated_depsgraph_get()
ids=[];keep=[];deposes=[];exemplaires={}
mi=np.array([-12,-143,3]);ma=np.array([139,26,62])
import json
axe=np.array([(q['x'],q['y'])for q in json.load(open(J/'Axe.json'))[:175]])
# À travers la herse, le regard porte jusqu’aux remparts du Boulevard, hors du couloir.
# Garder la courtine et les portes en arrière des moellons, même à plus de 18 m de l’axe.
def voisin(a,b,rayon=18):
    if a[0]<42 and b[0]>-12 and a[1]<-94 and b[1]>-143:return True
    d=np.maximum(0,np.maximum(a[:2]-axe,axe-b[:2]))
    return np.linalg.norm(d,axis=1).min()<rayon
for o in list(s.objects):
    if not o.hide_render and o.type=='EMPTY' and o.instance_collection:
        q=T.inverted()@o.matrix_world.translation
        if voisin(np.array(q),np.array(q)) and 3<q.z<46:
            for q0 in o.instance_collection.all_objects:
                if q0.type!='MESH' or q0.hide_render:continue
                # Les gabarits sources sont dans une collection cachée, supprimée lors de l’extraction.
                # Figer la géométrie avec le décalage de la collection AVANT d’enlever les originaux.
                k=q0.copy()
                if q0.data not in exemplaires:exemplaires[q0.data]=q0.data.copy()
                k.data=exemplaires[q0.data];k.animation_data_clear();k.parent=None
                k.matrix_world=o.matrix_world@Matrix.Translation(-o.instance_collection.instance_offset)@q0.matrix_world
                k.name='Abords • '+o.name;k.hide_render=False;k.hide_viewport=False
                deposes.append(k)
                print('INSTANCE',k.name,k.dimensions[:])
            ids.append(o);continue
    if o==s.camera:continue
    if o.hide_render or (o.type=='CAMERA') or (o.type not in ['MESH','LIGHT','CURVE','FONT']):ids.append(o);continue
    if o.type=='LIGHT':
        if o.data.type!='SUN' and (T.inverted()@o.matrix_world.translation-V((85,-64,18))).length>119:ids.append(o)
        continue
    if not near(o,*mi,*ma) or not voisin(*bounds(o)):
        ids.append(o);continue
    if o.name.startswith(('V25','V26','V27','V28','V24','La baie •','Pleine mer','Bas-chœur')):
        ids.append(o);continue
    if o.name.startswith(('V29','V30','V23','Saint-Pierre','Essentage','Pan de bois','Baies   ','Porte du Roy','Maison de l','Vitrage')):
        keep.append(o);continue
    ob=o.evaluated_get(dg);me=ob.data
    if o.type!='MESH' or len(me.polygons)<6000:
        keep.append(o);continue
    v=vertices(ob);nt=len(me.loop_triangles)
    f=np.empty(nt*3,'i');me.loop_triangles.foreach_get('vertices',f);f=f.reshape(-1,3)
    # Les éclats instanciés sur le versant au-delà du Boulevard dépassent la
    # découpe du bâti. Prolonger leur terrain d'assise jusqu'au fond de la vue.
    borne=np.array([-70,-162,3]) if o.name.startswith('Versants et grève du Mont') else mi
    mask=np.ones(nt,bool)
    for j in range(3):
        a=v[:,j][f];mask&=(a.max(1)>borne[j])&(a.min(1)<ma[j])
    if not mask.any():ids.append(o);continue
    if mask.sum()>.84*nt:keep.append(o);continue
    sel,inv=np.unique(f[mask].ravel(),return_inverse=True)
    co=np.empty(3*len(me.vertices),'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3)[sel]
    new=bpy.data.meshes.new(o.name+' • secteur');new.from_pydata(co.tolist(),[],inv.reshape(-1,3).tolist())
    for slot in o.material_slots:new.materials.append(slot.material)
    ix=np.empty(nt,'i');me.loop_triangles.foreach_get('material_index',ix);new.polygons.foreach_set('material_index',ix[mask])
    lix=np.empty(nt*3,'i');me.loop_triangles.foreach_get('loops',lix);lix=lix.reshape(-1,3)[mask].ravel()
    for uv in me.uv_layers:
        uv2=new.uv_layers.new(name=uv.name);x=np.empty(2*len(me.loops),'f');uv.data.foreach_get('uv',x);uv2.data.foreach_set('uv',x.reshape(-1,2)[lix].ravel())
    for att in me.color_attributes:
        if att.domain not in ('POINT','CORNER'):continue
        x=np.empty(4*len(att.data),'f');att.data.foreach_get('color',x);att2=new.color_attributes.new(name=att.name,type=att.data_type,domain=att.domain)
        att2.data.foreach_set('color',x.reshape(-1,4)[sel if att.domain=='POINT' else lix].ravel())
    new.update();keep.append((o,new))
for p in keep:
    if type(p)==tuple:
        o,me=p;o.modifiers.clear();o.data=me
# Protéger les repères de référence, y compris les parents de deuxième niveau.
# Leur suppression remettrait les façades et leur mobilier à l’origine locale.
proteges=set()
for o in s.objects:
    if o in ids:continue
    p=o.parent
    while p:
        proteges.add(p)
        p=p.parent
print('Repères conservés',len(proteges))
bpy.data.batch_remove([o for o in ids if o not in proteges])
for k in deposes:s.collection.objects.link(k)
def purge():
    for t in [bpy.data.meshes,bpy.data.materials,bpy.data.collections,bpy.data.textures,bpy.data.images,bpy.data.node_groups,bpy.data.actions]:
        for i in t:
            if not i.library and i.use_fake_user:i.use_fake_user=False
    bpy.data.orphans_purge(do_recursive=True)
purge()
bpy.ops.object.make_local(type='ALL')
purge()
for im in bpy.data.images:
    if not im.packed_file and im.source=='FILE' and im.users>0:
        print('inclure',im.name)
        im.pack()
print('Bilan secteur',len(s.objects),len(bpy.data.libraries),len(bpy.data.images),len(bpy.data.materials),sum(len(o.data.polygons) for o in s.objects if o.type=='MESH'))
print('IMAGES',sum(i.packed_file.size for i in bpy.data.images if i.packed_file)/1e6)
for im in bpy.data.images:
    if im.packed_file and im.packed_file.size>1024*1024:print('IM',im.packed_file.size,im.name)
for lib in bpy.data.libraries:print('LIB',lib.filepath,lib.users,[(x.name,x.users)for x in lib.users_id][:8])
save('Rue')
