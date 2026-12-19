"""Transfert des faces évaluées de Blender au moteur de visite. Coordonnées monde en mètres."""
import bpy,sys,json,time,hashlib,os
import numpy as np
from pathlib import Path as P
from reseau import objets
from commun import sha,ecrire
f=P('Village/Scenes/Voirie.blend')
assert sha(f)=='ee5e21982a46c6ca7b89a3387ba291363f16e13e8e640a8bb7a63a1d0ac0fea7'
bpy.ops.wm.open_mainfile(filepath=str(f.resolve()),load_ui=False,use_scripts=False)
s=bpy.context.scene
s.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()
M={};cartes=[]; compte=[];nv=nt=0
images={}
def exporter(image):
    if image in images:return images[image]
    w,h=image.size
    if not w or not h:return [0,0,0]
    # Le cache de visite contient les cartes de couleur réduites, sans modifier le .blend.
    lim=1536 if image.name.startswith(('DC-','Drones-Center','Feuillage')) else 768
    if max(w,h)>lim:
        image.scale(max(1,round(w*lim/max(w,h))),max(1,round(h*lim/max(w,h))))
    w,h=image.size
    tex=np.empty(w*h*image.channels,'f4')
    image.pixels.foreach_get(tex)
    a=tex.reshape(-1,image.channels)[:,:3]
    if a.shape[1]!=3:return [0,0,0]
    pos=pixels.tell()//3
    q=np.sqrt(np.clip(a,0,1))
    np.rint(q*255).astype('u1').tofile(pixels)
    images[image]=[pos,w,h]
    return images[image]
def color(m):
    if not m:return 0
    if m in M:return M[m]
    c=list(m.diffuse_color)[:3];tex=[];palette=[];bs=None;noise=[]
    if m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type=='BSDF_PRINCIPLED':
                a=n.inputs[0]
                if not a.is_linked:bs=list(a.default_value)[:3]
            if n.type=='VALTORGB':
                palette.append([[round(x.position,3)]+list(x.color)[:3]for x in n.color_ramp.elements])
            if n.type=='TEX_NOISE':noise.append(n.inputs['Scale'].default_value)
            if n.type=='TEX_IMAGE' and n.image:tex.append(n.image.name)
    carte=[0,0,0]
    mode=0
    if tex:
        image=next(n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE'and n.image)
        if '_couleur' in image.name:
            mode=2
        elif image.name.startswith(('DC-','Drones-Center','Feuillage','ecorce','Color_','bourg_interieurs','estampe_','boutique')):
            mode=1
        if mode:carte=exporter(image)
    M[m]=len(cartes)
    cartes.append(dict(n=m.name,c=c,b=bs,p=palette,t=tex,bruit=noise,carte=carte,mode=mode))
    return M[m]
racine=P('Cache')
racine.mkdir(exist_ok=True)
cartes.append(dict(n='Sans matière',c=[.32,.26,.22],b=None,p=[],t=[],bruit=[]))
deb=time.time()
pixels=(racine/'atlas.bin').open('wb')
uvfile=(racine/'uv.bin').open('wb')
with (racine/'points.bin').open('wb')as fp,(racine/'faces.bin').open('wb')as ff,(racine/'mat.bin').open('wb')as fm:
 for i,(o,m,nom)in enumerate(objets(s)):
    ev=o.evaluated_get(dg)
    if ev.type=='MESH':me=ev.data
    else:me=ev.to_mesh()
    if not me or not len(me.polygons):continue
    vs=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',vs)
    t=np.asarray(m,dtype='f4')
    verts=vs.reshape(-1,3)@t[:3,:3].T+t[:3,3]
    tr=me.loop_triangles
    idx=np.empty(len(tr)*3,'i4');tr.foreach_get('vertices',idx)
    mat=np.empty(len(tr),'i4');tr.foreach_get('material_index',mat)
    table=np.array([color(x.material)for x in ev.material_slots]or [0],dtype='i4')
    if me.uv_layers.active:
        uv=me.uv_layers.active.data
        coords=np.empty(len(uv)*2,'f4')
        uv.foreach_get('uv',coords)
        boucles=np.empty(3*len(tr),'i4')
        tr.foreach_get('loops',boucles)
        coords.reshape(-1,2)[boucles].tofile(uvfile)
    else:
        np.zeros(len(tr)*6,'f4').tofile(uvfile)
    verts.tofile(fp);(idx+nv).tofile(ff);table.take(mat,mode='clip').tofile(fm)
    compte.append((nom,nt,len(tr),nv,len(verts)))
    nv+=len(verts);nt+=len(tr)
    if ev.type!='MESH':ev.to_mesh_clear()
    if i%500==0:print(i,nv,nt,len(cartes),nom[:30],round(time.time()-deb,2),flush=True)
pixels.close();uvfile.close()
ecrire('Cache/objets.json',compte)
ecrire('Controle/matieres.json',cartes)
ecrire('Controle/maillage.json',dict(modele=sha(f),sommets=nv,triangles=nt,matieres=len(cartes),objets=len(compte),textures=len(images),temps=round(time.time()-deb,2)))
print('FIN',nv,nt,len(cartes))

