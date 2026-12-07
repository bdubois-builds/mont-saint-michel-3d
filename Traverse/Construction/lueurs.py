"""Retirer les deux surfaces intérieures de l'ancien décor derrière les baies."""
def ajouter(scene):
 import bpy,bmesh
 from mathutils import Vector as V,Matrix
 from crypte_lien import h,AH
 T=Matrix.Translation(h(0,0,0))@Matrix.Rotation(AH,4,'Z')
 for o in list(scene.objects):
  if not o.name.startswith(("Merveille • réfectoire et salle des Hôtes","Merveille • logis et contreforts")) or o.get('baies_reservees'):continue
  if o.data.users>1:o.data=o.data.copy()
  bm=bmesh.new();bm.from_mesh(o.data)
  mat=T.inverted()@o.matrix_world
  # On délimite la portion sous le plancher du réfectoire.
  cuts=((16.95,51.92),(-1.40,9.64),(-.15,8.44))
  for i,(lo,hi)in enumerate(cuts):
   norm=V(mat[i][:3])
   for x in (lo,hi):
    q=V((0,0,0));q[i]=x
    bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],dist=.00001,
        plane_co=mat.inverted()@q,plane_no=norm,clear_inner=False,clear_outer=False)
  faces=[]
  for f in bm.faces:
   p=mat@f.calc_center_median()
   if all(lo-1e-4<p[i]<hi+1e-4 for i,(lo,hi)in enumerate(cuts)):faces.append(f)
  print('Intérieur dégagé',o.name,len(faces))
  bmesh.ops.delete(bm,geom=faces,context='FACES')
  bm.to_mesh(o.data);bm.free()
  o.data.update();o['baies_reservees']=True
 col=next(c for c in scene.collection.children_recursive if c.name.startswith("Le double vaisseau"))
 if col.get('appoint'):return
 col['appoint']=True
 for x in [22.61,34.02,45.66]:
  n='Hôtes • reflet sur les ogives'
  light=bpy.data.lights.new(n,type='AREA');light.shape="DISK"
  light.color=(1.,.884,.748);light.energy=32.;light.size=3.32
  obj=bpy.data.objects.new(n,light);col.objects.link(obj)
  obj.location=h(x,4.77,2.11)
  obj.rotation_euler=(V(h(x+.28,2.53,7.08))-obj.location).to_track_quat('-Z','Y').to_euler()
