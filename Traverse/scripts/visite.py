"""Aucun script exécuté à l'ouverture ordinaire du .blend. Lancer Visiter.command."""
import bpy as b
import sys,time,traceback
from pathlib import Path
from mathutils import Vector
from math import sin,cos,exp,pi
sys.dont_write_bytecode=True
base=Path(b.data.filepath).resolve().parent
sys.path.insert(0,str(base/'scripts' if (base/'scripts'/'pilote.py').is_file() else base))
from pilote import Moteur
import carte
from espace import eglise,N,BASE
from sequence import smooth
MOVE=set('ZQSDWA')|{'LEFT_ARROW','RIGHT_ARROW','UP_ARROW','DOWN_ARROW'}
DIG=dict(zip('ZERO ONE TWO THREE FOUR FIVE SIX SEVEN EIGHT NINE'.split(),'0123456789'))
class Voyage(b.types.Operator,Moteur):
 bl_idname="view3d.mont_traversee"
 bl_label="La Traversée du Mont"
 bl_options={'BLOCKING'}
 def center(self):
  r=self.region
  self.mx=r.x+r.width//2;self.my=r.y+r.height//2
  self.win.cursor_warp(self.mx,self.my)
 def perspective(self):
  d=Vector((sin(self.yaw)*cos(self.pitch),cos(self.yaw)*cos(self.pitch),sin(self.pitch)))
  self.rv.view_perspective='PERSP'
  self.rv.view_distance=1.2
  self.rv.view_rotation=d.to_track_quat('-Z','Y')
  self.rv.view_location=Vector((self.x,self.y,self.alt+self.yeux))+1.2*d
  self.area.tag_redraw()
 def vue(self,ray):
  self.cycles=ray
  self.v.shading.type='RENDERED' if ray else 'SOLID'
  if ray:
   self.v.shading.use_scene_world_render=True
   self.v.shading.use_scene_lights_render=True
   self.scene.cycles.preview_samples=22;self.scene.cycles.use_preview_denoising=True
   self.scene.view_settings.exposure=self.lumiere()
  else:
   self.v.shading.light='STUDIO';self.v.shading.color_type='TEXTURE'
   self.v.shading.show_cavity=True;self.v.shading.cavity_type='WORLD'
   self.v.shading.curvature_valley_factor=1.32
  self.area.tag_redraw()
 def lumiere(self):
  x,y=eglise(self.x,self.y)
  if self.z<68 and self.nom not in ('Salle des Gardes','Châtelet','Grand Degré'):return .08
  if self.nom=='Crypte des Gros Piliers':return .54
  if 78.01<self.z and -65<x<20 and -9.4<y<9.4:return .04+.258*smooth((x+39)/6)
  return .64
 def hud(self):
  if not self.hidden and b.context.area==self.area:carte.dessiner(self)
 def invoke(self,c,e):
  self.win=c.window;self.area=c.area;self.region=c.region;self.scene=c.scene;self.wm=c.window_manager
  self.v=c.space_data;self.rv=self.v.region_3d
  self.debut()
  self.menu=self.plein=self.hidden=self.cycles=False
  self._saved=[(ob,key,getattr(ob,key).copy() if hasattr(getattr(ob,key),'copy') else getattr(ob,key))for ob,keys in (
   (self.rv,['view_perspective','view_distance','view_rotation','view_location']),
   (self.v,['lens','show_gizmo','show_region_toolbar','show_region_ui','clip_start','clip_end']),
   (self.scene.view_settings,['exposure']),
   (self.v.overlay,['show_overlays']), (self.v.shading,['light','color_type','show_cavity','cavity_type','type']))for key in keys]
  self.v.overlay.show_overlays=False;self.v.show_gizmo=False;self.v.show_region_toolbar=False;self.v.show_region_ui=False
  self.v.clip_start=.035;self.v.clip_end=70000
  self.v.lens=41.20
  self.vue(False)
  self.perspective()
  self.t=self.lastmouse=time.monotonic()
  self.handle=b.types.SpaceView3D.draw_handler_add(self.hud,(),'WINDOW','POST_PIXEL')
  self.timer=self.wm.event_timer_add(1/48,window=self.win)
  self.win.cursor_modal_set('NONE')
  self.focus=False
  self.center()
  self.wm.modal_handler_add(self)
  b.app.driver_namespace["Traversée"]=self
  return {'RUNNING_MODAL'}
 def sortir(self):
  self.win.cursor_modal_restore()
  self.wm.event_timer_remove(self.timer)
  b.types.SpaceView3D.draw_handler_remove(self.handle,'WINDOW')
  b.app.driver_namespace.pop('Traversée',None)
  for ob,k,v in self._saved:setattr(ob,k,v)
  self.area.tag_redraw()
 def modal(self,context,event):
  try:return self.loop(event)
  except Exception:
   traceback.print_exc();self.sortir();return {'CANCELLED'}
 def loop(self,e):
  key=e.type;now=time.monotonic()
  active={'RUNNING_MODAL'}
  if key=='WINDOW_DEACTIVATE':
   self.pressed.clear();self.guide=0;self.t=now;self.focus=False;return active
  if key=='TIMER':
   dt=now-self.t;self.t=now
   if self.menu or self.plein:return active
   moving=self.pressed or self.guide or abs(self.z-self.alt)>.001
   if moving or self.message:
    self.tick(dt,look=now-self.lastmouse>1.65)
    self.perspective()
   return active
  if key=='MOUSEMOVE':
   if not getattr(self,'focus',True):
    self.center();self.focus=True;return active
   dx=e.mouse_x-self.mx;dy=e.mouse_y-self.my
   if (dx or dy):
    self.center()
    if abs(dx)>.47*self.region.width or abs(dy)>.47*self.region.height:return active
    if not (self.menu or self.plein):
     self.yaw+=dx*.0028
     self.pitch=max(-1.48,min(1.48,self.pitch+dy*.0028))
     self.lastmouse=now;self.perspective()
   return active
  self.vitesse=e.shift
  if e.value=='RELEASE':
   self.pressed.discard(key);return active
  if e.value!='PRESS':return active
  if e.is_repeat and not self.menu:return active
  if key=='ESC':
   if self.menu or self.plein:self.menu=self.plein=False
   else:self.sortir();return {'FINISHED'}
  elif key=='H':self.hidden=not self.hidden;self.plein=self.menu=False
  elif key=='TAB':self.menu=not self.menu;self.hidden=self.plein=False;self.pressed.clear()
  elif key=='M':self.plein=not self.plein;self.menu=self.hidden=False;self.pressed.clear()
  elif key=='R':
   self.guide=0;self.pressed.clear();self.vue(not self.cycles)
  elif self.menu and key in MOVE:
   inc=-1 if key in ('LEFT_ARROW','A','Q') else 1 if key in ('RIGHT_ARROW','D') else -3 if key in ('UP_ARROW','Z','W') else 3
   self.selection=(self.selection+inc)%len(self.lieux)
  elif self.menu and key in ('RET','NUMPAD_ENTER'):
   if self.cycles:self.vue(False)
   self.jump(self.selection);self.menu=False
  elif key in MOVE|{'J','K','SPACE'} and not self.menu:
   self.plein=False
   if self.cycles:self.vue(False)
   if key in {'J','K'}:
    self.lastmouse=0.
    self.suivre(1 if key=='J' else -1)
   else:
    self.guide=0
    if key in MOVE:self.pressed.add(key)
  elif key in ('WHEELUPMOUSE','WHEELDOWNMOUSE'):
   self.v.lens=min(82,max(28,self.v.lens* (1.075 if key.startswith('WHEELUP') else 1/1.075)))
  else:
   ch=DIG.get(key,key[-1] if key.startswith('NUMPAD_') else key)
   if ch!='_' and len(ch)==1 and ch in carte.TOUCHES:
    if self.cycles:self.vue(False)
    self.jump(carte.TOUCHES.index(ch));self.menu=self.plein=False
  self.perspective()
  return active
def lancer():
 if b.app.driver_namespace.get("Traversée"):return
 win=b.context.window_manager.windows[0]
 area=max(([a for a in win.screen.areas if a.type=='VIEW_3D'] or list(win.screen.areas)),key=lambda a:a.width*a.height)
 area.type='VIEW_3D';region=next(r for r in area.regions if r.type=='WINDOW')
 class0=getattr(b.types,'VIEW3D_OT_mont_traversee',None)
 if class0:b.utils.unregister_class(class0)
 b.utils.register_class(Voyage)
 with b.context.temp_override(window=win,area=area,region=region):
  b.ops.view3d.mont_traversee('INVOKE_DEFAULT')
if __name__=='__main__' and not b.app.background:b.app.timers.register(lancer,first_interval=.45)
