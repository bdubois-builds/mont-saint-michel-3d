"""Maquette de contrôle neuve, sans dépendance au master. Un repère par zone."""
from pathlib import Path
import bpy,math,csv,numpy as np
from mathutils import Vector
def lire(n):return list(csv.DictReader(open(n+'.csv')))
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.name='Mont • contrôle des altitudes et des murs'
s.unit_settings.system='METRIC'
def coll(n):
 c=bpy.data.collections.new(n);s.collection.children.link(c);return c
def obj(c,n,d):
 o=bpy.data.objects.new(n,d);c.objects.link(o);return o
def mat(n,c):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1)
 return m
base=coll('00 • Enveloppe du Mont • pas de 40 cm')
murs=coll('01 • Dalles en conflit • 41 zones')
rev=coll('02 • Autres parallèles • à arbitrer')
lid=coll('03 • LiDAR • V39')
cam=coll('04 • Points de vue')
c1=mat('Chevauchement',(.85,.085,.026));c2=mat('Deuxième ligne',(.015,.095,.13));c3=mat('À examiner',(.85,.44,.03))
ch=mat('Modèle au-dessus',(.62,.04,.19));cb=mat('Modèle au-dessous',(.025,.31,.63))
def mesh(c,n,P,F,m,ray=False):
 d=bpy.data.meshes.new(n)
 d.from_pydata(P,[],F);d.update()
 d.materials.append(m)
 o=obj(c,n,d);o.show_in_front=ray
 return o
def surface():
 H=np.load('jardin.npz')['z']
 z=H[2::4,2::4].astype('f')*.01
 y,x=np.indices(z.shape)
 P=np.c_[x.ravel()*.4-159.75,y.ravel()*.4-149.75,np.maximum(z.ravel(),5.4)]
 A=(y*z.shape[1]+x)[:-1,:-1].ravel()
 i=z.shape[1];F=np.c_[A,A+1,A+1+i,A+i]
 o=mesh(base,'Relief • modèle simplifié, V39 avec jardin sud',P.tolist(),F.tolist(),mat('Pierre',(.73,.73,.65)))
 o.hide_select=True
surface()
t={r['cle']:r for r in lire('axes-M')};paires=lire('contacts-M');P={}
for r in lire('priorites'):
 k=r['id'];p=[p for p in paires if p['id']==k]
 actif=any(a['collision']=='1'for a in p)
 verts=[];faces=[];colors=[];deja=set()
 for a in sorted(p,key=lambda v:v['collision']=='1',reverse=True):
    for j in ('a','b'):
        if a[j]in deja:continue
        deja.add(a[j]);v=t[a[j]]
        x,y,z,u,w,h=[float(v[b]) for b in 'xyzuvh']
        dx=u-x;dy=w-y
        d=.085/math.hypot(dx,dy);X=-dy*d;Y=dx*d
        b=len(verts);verts.extend([(x-X,y-Y,z+.05),(x+X,y+Y,z+.05),(u+X,w+Y,h+.05),(u-X,w-Y,h+.05)])
        faces.append((b+3,b+2,b+1,b))
        colors.append(int(j=='b'))
 o=mesh(murs if actif else rev,k+' • '+r['priorite'][5:],verts,faces,c1 if actif else c3,True)
 o.data.materials.append(c2)
 for f,i in zip(o.data.polygons,colors):f.material_index=i
 for v,q in r.items():o[v]=q
 o['Segments']=' '.join(sorted(deja))
 t0=t[r['face_A']]
 P[k]=(float(r['point_x']),float(r['point_y']),.5*(float(t0['z'])+float(t0['h'])))
for r in lire('ecarts'):
 k=r['id'];verts=[];faces=[]
 for q in lire('cellules'):
    if q['id']!=k:continue
    x=float(q['x']);y=float(q['y'])
    for z in [float(r['med_sol_laser']),float(r['med_modele'])]:
        verts.extend([(x+i,y+j,z)for i,j in [(-.46,-.46),(.46,-.46),(.46,.46),(-.46,.46)]])
    b=len(verts)-8
    faces.extend([tuple(b+v for v in f)for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]])
 o=mesh(lid,k+' • '+r['ecart_m']+' m',verts,faces,ch if float(r['ecart_m'])>0 else cb,True)
 for v,q in r.items():o[v]=q
 P[k]=(float(r['x']),float(r['y']),float(r['med_modele']))
for j,k in enumerate(['Mont','L01','L02','M02','M09','M12','M03','M57','M27','L09'],1):
 c=bpy.data.cameras.new(k);o=obj(cam,k,c)
 c.type='ORTHO';c.ortho_scale=506 if j==1 else (42 if k=='L01' else 32)
 target=Vector(P.get(k,(0,0,20)));o.location=target+Vector((0,0,280))
 o.rotation_euler=(0,0,0);c.clip_end=1000
 s.timeline_markers.new(k,frame=j).camera=o
 if j==1:s.camera=o
s.frame_end=10;s.frame_set(1)
s.render.engine='BLENDER_WORKBENCH'
s.render.resolution_x=1680;s.render.resolution_y=1000
for scr in bpy.data.screens:
 for ar in scr.areas:
    if ar.type=='VIEW_3D':
        v=ar.spaces.active;v.clip_end=2000;v.overlay.show_overlays=False
        v.shading.type='SOLID';v.shading.color_type='MATERIAL';v.shading.show_cavity=True
        v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=9;v.region_3d.view_distance=210
s.display.shading.color_type='MATERIAL'
bpy.data.texts.new('Mode d’emploi').write("""Mont-Saint-Michel   /   Contrôle géométrique
Images 1 à 10 pour les points de vue. Utiliser le mode Solide et les couleurs des matériaux.
Repères toujours au premier plan. Isoler les collections 01 à 03 si nécessaire.
Choisir un objet par son identifiant dans la liste puis consulter ses propriétés personnalisées.
Orange et bleu nuit, paires en conflit. Ocre et bleu nuit, autres alignements.
Les bandes de 17 cm symbolisent les axes. Elles ne donnent pas la largeur du muret.
Les colonnes relient les deux médianes d’un groupe. Rouge, modèle plus haut. Bleu, modèle plus bas.
Fond simplifié à 40 cm. Les coupes et les mesures utilisent la géométrie et la grille à 10 cm.
© IGN LiDAR HD, acquisition du 4 mars 2026, édition du 20 novembre 2026, Licence Ouverte 2.0.
Modèle V39 et étude du jardin sud, PR 38. Voir le carnet pour les limites et les crédits.
""")
dest=str(Path('Reperes.blend').resolve())
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=dest,compress=True)
bpy.ops.wm.open_mainfile(filepath=dest,use_scripts=False,load_ui=False)
s=bpy.context.scene
assert not bpy.data.libraries and len(s.objects)==246 and len(s.timeline_markers)==10
for f in range(1,11):
 s.frame_set(f);assert s.camera.name==next(m.name for m in s.timeline_markers if m.frame==f)
print('OK',len(s.objects))
