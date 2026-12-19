"""Regrouper les quatre scènes et poser les repères des prises sur leur chronologie."""
from commun import *
import os
racine=P('Village/Scenes')
def verifier(p):
 bpy.ops.wm.open_mainfile(filepath=str(p.resolve()),load_ui=False,use_scripts=False)
 assert not any(x.is_missing for x in bpy.data.libraries)
 assert not any(x.source=='FILE' and not x.packed_file and not P(bpy.path.abspath(x.filepath,library=x.library)).is_file()for x in bpy.data.images)
 result={}
 scenes=[s for s in bpy.data.scenes if not s.library]
 assert len(scenes)==4,[s.name for s in scenes]
 for s in scenes:
  actif(s)
  assert s.get('Vues') and s.camera
  vues=json.loads(s['Vues']);marks=sorted(s.timeline_markers,key=lambda m:m.frame)
  assert [m.camera['code']for m in marks]==[v['id']for v in vues]
  assert s.camera['code']==vues[0]['id']
  assert all((m.camera.location-Vector(q['eye'])).length<1e-4 and abs(m.camera.data.lens-q['mm'])<1e-4 and abs(m.camera.data.shift_y-q.get('shift',0))<1e-5 and (m.camera.rotation_euler.to_matrix()@Vector((0,0,-1))).angle(Vector(q['look'])-m.camera.location)<.001 for m,q in zip(marks,vues))
  if s.name.startswith('01'):
   paths=[o for o in s.objects if o.type=='CURVE' and o.get('source','').startswith('w') and o.get('V59') is not None]
   assert len(paths)==348 and all(o.hide_render for o in paths)
   d=lire(D/'chemins.json')
   for o in paths:
    if o['V59']:
     assert np.allclose(np.asarray([tuple(x.co)[:3]for x in o.data.splines[0].points]),d['revisions'][o['source']],atol=.00002)
  result[s.name]={'nb_objets':len(s.objects),'cameras':{m.camera['code']:m.frame for m in marks}}
  print(s.name,len(marks),flush=True)
 rel=[l.filepath for l in bpy.data.libraries if not l.parent]
 assert all(a.startswith('//')for a in rel)
 ecrire('Controle/visite.json',dict(sha256=sha(p),tailles_octets=p.stat().st_size,scenes=result,bibliotheques=rel))
def assembler(choix,p):
 source=racine/'Etude.blend'
 bpy.ops.wm.open_mainfile(filepath=str(source.resolve()),load_ui=False,use_scripts=False)
 s=bpy.context.scene
 import liaisons
 liaisons.poser(s)
 qs={q['id']:q for q in json.loads(s['Vues'])}
 assert len(qs)>=len(set(choix))==len(choix)>0
 s['Vues']=json.dumps([qs[k]for k in choix],ensure_ascii=False)
 ss=[s]
 with bpy.data.libraries.load(str((racine/'Demeures.blend').resolve()),link=True)as(src,dst):
  dst.scenes=sorted(src.scenes)
 for scene in dst.scenes:
  local=scene.copy()
  local.name=scene.name
  ss.append(local)
  bpy.data.scenes.remove(scene)
 for t in ss:
  t.use_fake_user=True
  t.timeline_markers.clear();t.animation_data_clear()
  cameras={o['code']:o for o in t.objects if o.type=='CAMERA' and 'code' in o}
  vues=json.loads(t['Vues'])
  for k in set(cameras)-{q['id']for q in vues}:
   assert t==s and not cameras[k].library
   bpy.data.objects.remove(cameras[k],do_unlink=True)
  n=398 if t==s else 1
  t.frame_end=n+len(vues)-1;t.frame_start=n
  t.use_preview_range=False
  for i,q in enumerate(vues):
   m=t.timeline_markers.new(q['id']+' · '+q['titre'],frame=n+i)
   m.camera=cameras[q['id']]
  t.camera=cameras[vues[0]['id']]
  t.frame_set(n)
  t.view_settings.exposure=vues[0].get('ev',0)
  t.render.image_settings.file_format='JPEG';t.render.image_settings.quality=98
  t.render.filepath='//../../Tirages/'+t.name[:2]+'-'
  t.cycles.samples=80 if t==s else 88;t.cycles.use_denoising=True
  t.render.use_compositing=False;t.render.use_sequencer=False;t.render.use_motion_blur=False
  t['Navigation']='Caméra • pavé 0. Flèches gauche et droite pour parcourir les repères. Les tirages emploient les HDRI externes de prises.py.'
 actif(s)
 assert not p.exists()
 for l in bpy.data.libraries:
  if not l.parent and not l.filepath.startswith('//'):
   l.filepath='//'+os.path.relpath(l.filepath,p.parent)
 bpy.ops.wm.save_as_mainfile(filepath=str(p.resolve()),compress=True,relative_remap=False,check_existing=False)
 print('Étapes',len(choix),p,flush=True)
if __name__=='__main__':
 p=racine/sys.argv[1]
 if sys.argv[2:]:assembler(sys.argv[2:],p)
 verifier(p)
