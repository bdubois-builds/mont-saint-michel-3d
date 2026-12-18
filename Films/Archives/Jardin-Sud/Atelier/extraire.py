import sys,os,math,bpy,bmesh,numpy as np
from pathlib import Path
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
noms=['Soleil • sud-est de la terrasse','Réverbération • nord']
for r in open('objets.tsv'):
    n,t,h,c,*d=r.strip().split('\t')
    x,y,z,a,b,f=map(float,d[:6])
    if t not in ('MESH','EMPTY') or int(h) or x>40 or y>-41 or a< -43 or b< -107 or z>61 or f<9:continue
    if n.startswith(('La baie • relief','Dalles en bancs','Blocs ','Pavés taillés •','Placettes •')):continue
    noms.append(n)
with bpy.data.libraries.load(str(Path(sys.argv[1]).resolve()),link=True)as(lib,data):
 data.objects=noms;data.worlds=['Éclaircie • 48° || ciel Poly Haven']
s.world=data.worlds[0]
s.frame_set(398)
for ob in data.objects:s.collection.objects.link(ob)
bpy.context.view_layer.update()
matrices={ob.name:ob.matrix_world.copy() for ob in data.objects}
for ob in data.objects:s.collection.objects.unlink(ob)
with open('geometries','w')as f:
 for orig in data.objects:
    o=orig.copy()
    if o.type=='MESH':
        me=o.data;vs=me.vertices;v=np.empty(3*len(vs),'f');vs.foreach_get('co',v)
        m=np.array(matrices[orig.name])
        w=v.reshape(-1,3)@m[:3,:3].T+m[:3,3]
        keep=(w[:,0]>-50)&(w[:,0]<48)&(w[:,1]>-118)&(w[:,1]<-36)&(w[:,2]<73)
        if not keep.any():continue
        if not keep.all() and len(vs)>250 and (me.polygons or len(me.edges)==0):
            if len(me.polygons):
                # Inclure les faces longues qui franchissent la limite.
                idx=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',idx)
                start=np.empty(len(me.polygons),'i');me.polygons.foreach_get('loop_start',start)
                good=np.logical_or.reduceat(keep[idx],start)
                keep[idx[np.repeat(good,np.diff(np.r_[start,len(idx)]))]]=True
            bm=bmesh.new();bm.from_mesh(me)
            bm.verts.ensure_lookup_table()
            bmesh.ops.delete(bm,geom=[bm.verts[int(i)] for i in np.flatnonzero(~keep)],context='VERTS')
            m=me.copy()
            bm.to_mesh(m);bm.free();m.update()
            o.data=m
        else:o.data=me.copy()
        print(o.name,len(o.data.vertices),len(o.data.polygons),len(o.modifiers),*[m.name if m else '-' for m in o.data.materials][:5],file=f,flush=True)
    s.collection.objects.link(o)
    o.matrix_world=matrices[orig.name]
    o.name=orig.name
    if o.type=='EMPTY':print('E',o.name,o.location[:],o.instance_collection and o.instance_collection.name,file=f,flush=True)
s.frame_set(398);bpy.context.view_layer.update()
print('BASE',len(s.objects),len(bpy.data.images),len(bpy.data.materials))
print('liens',[l.name for l in bpy.data.libraries])
print('vides',[(o.name,o.location[:]) for o in s.objects if o.type=='EMPTY'][:3])
print('info',[(o.name,o.location[:],o.rotation_euler[:],o.data.energy) for o in s.objects if o.type=='LIGHT'])
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('sud39.blend'),compress=True)
