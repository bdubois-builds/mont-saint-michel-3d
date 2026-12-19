from pathlib import Path as P
import bpy,json,hashlib,numpy as np,sys,time
from mathutils import Vector
from math import radians,cos,sin
D=P(__file__).resolve().parent
def lire(p):return json.loads(P(p).read_text(encoding='utf-8'))
def ecrire(p,d):
 p=P(p);p.parent.mkdir(exist_ok=True,parents=True);t=p.with_suffix('.part')
 t.write_text(json.dumps(d,ensure_ascii=False,indent=1,default=lambda x:x.tolist() if hasattr(x,'tolist')else list(x)))
 t.replace(p)
def sha(p):
 with P(p).open('rb')as file:return hashlib.file_digest(file,'sha256').hexdigest()
def actif(s):
 bpy.context.window.scene=s
 bpy.context.view_layer.update()
def groupe(s,nom):
 c=bpy.data.collections.new('V59 • '+nom)
 s.collection.children.link(c)
 return c
def base():
 p=P('Accords/Scenes/Mont-V58-Passage.blend').resolve()
 assert sha(p)=='a17ac4b5c941ba2ffbf894bf47dbf051d869b7d0d2b8dd4b6f4fa60ad810f091'
 bpy.ops.wm.read_factory_settings(use_empty=True)
 a=bpy.context.scene
 with bpy.data.libraries.load(str(p),link=True) as (src,dst):dst.scenes=[src.scenes[0]]
 old=dst.scenes[0]
 s=old.copy()
 s.name='01 • Village'
 actif(s);s.frame_set(398)
 bpy.data.scenes.remove(a);bpy.data.scenes.remove(old)
 actif(s)
 assert len(s.objects)==7026
 s.use_fake_user=True
 return s
def sauver(p):
 p=P(p).resolve()
 p.parent.mkdir(parents=True,exist_ok=True)
 assert not p.exists(),p
 for l in bpy.data.libraries:
  if not l.parent:
   a=P(bpy.path.abspath(l.filepath)).resolve()
   assert a.is_file() and P.cwd().resolve() in a.parents,a
   import os
   l.filepath='//'+os.path.relpath(a,p.parent)
 bpy.ops.wm.save_as_mainfile(filepath=str(p),relative_remap=False,check_existing=False,compress=True)
 print(p,sha(p),p.stat().st_size,flush=True)

