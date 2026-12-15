"""Inventaire reproductible des données Blender et recherche de défauts de dépliage."""
import hashlib, json, sys
from collections import Counter
from pathlib import Path
import bpy
import numpy as np

def tableau(blocs, attribut, dim=1, dtype='i4'):
    a=np.empty((len(blocs),dim),dtype=dtype)
    blocs.foreach_get(attribut,a.ravel())
    return a if dim>1 else a.ravel()

def uv_plats(mesh, indices):
    """Aire UV par face, calculée dans chaque polygone. Signalement uniquement."""
    layer=next((l for l in mesh.uv_layers if l.active_render),mesh.uv_layers.active)
    if not layer:
        return None
    uv=tableau(layer.data,'uv',2,'f4').astype(np.float64)
    assert np.isfinite(uv).all(),mesh.name
    starts=tableau(mesh.polygons,'loop_start')
    fins=starts+tableau(mesh.polygons,'loop_total')-1
    suivants=np.arange(1,len(uv)+1)
    suivants[fins]=starts
    aire=np.abs(np.add.reduceat(uv[:,0]*uv[suivants,1]-uv[:,1]*uv[suivants,0],starts))
    return (aire<2.e-11)&indices

def source_uv(noeud, vus):
    if noeud in vus:
        return False
    vus.add(noeud)
    if noeud.type=='UVMAP':
        return True
    if noeud.type=='TEX_IMAGE' and not noeud.inputs['Vector'].is_linked:
        return True
    for p in noeud.inputs:
        if noeud.type=='TEX_IMAGE' and p.name!='Vector':
            continue
        for l in p.links:
            if l.from_node.type=='TEX_COORD' and l.from_socket.name=='UV':
                return True
            if source_uv(l.from_node,vus):
                return True
    return False

def inventaire():
    d=bpy.data
    sc=bpy.context.scene
    s=dict(version=list(bpy.app.version),scenes=len(d.scenes),objets=len(d.objects),
           maillages=len(d.meshes),materiaux=len(d.materials),images=len(d.images),
           faces=sum(len(m.polygons) for m in d.meshes),
           cameras=sum(o.type=='CAMERA' for o in d.objects),
           camera_active=sc.camera.name if sc.camera else None,
           bibliotheques=[lib.filepath for lib in d.libraries])
    images={}
    anomalies=[]
    textures_uv=set()
    for img in d.images:
        if img.source not in ('FILE','TILED'):
            continue
        empreintes=[hashlib.sha256(p.packed_file.data).hexdigest() for p in img.packed_files]
        images[img.name]=empreintes
        if not empreintes:
            anomalies.append(['externe',img.name])
        if any(x in img.name for x in ('_normal.', '_rugosite.')) and not img.colorspace_settings.is_data:
            anomalies.append(['espace colorimétrique',img.name])
    for m in d.materials:
        if not m.use_nodes:
            continue
        nodes=m.node_tree.nodes
        if not any(n.type=='OUTPUT_MATERIAL' and n.is_active_output and any(t.is_linked for t in n.inputs) for n in nodes):
            anomalies.append(['sortie débranchée',m.name])
        for n in nodes:
            if n.type!='TEX_IMAGE':
                continue
            if not n.image and any(t.is_linked for t in n.outputs):
                anomalies.append(['image manquante',m.name])
            if source_uv(n,set()):
                textures_uv.add(m.name)
    bilan=Counter()
    controle=[]
    for m in d.meshes:
        if not len(m.polygons):
            continue
        coords=tableau(m.vertices,'co',3,'f4')
        if not np.isfinite(coords).all():
            anomalies.append(['coordonnées',m.name])
        mi=tableau(m.polygons,'material_index')
        actifs=np.unique(mi)
        if len(m.materials) and any(i>=len(m.materials) or m.materials[i] is None for i in actifs):
            anomalies.append(['matériau non assigné',m.name])
        uv_mat=[i for i,ma in enumerate(m.materials) if ma and ma.name in textures_uv]
        if not uv_mat:
            continue
        sel=np.isin(mi,uv_mat)
        if not sel.any():
            continue
        bilan['maillages_avec_textures_uv']+=1
        bilan['faces_avec_textures_uv']+=int(sel.sum())
        plats=uv_plats(m,sel)
        if plats is None:
            anomalies.append(['sans UV',m.name,int(sel.sum())])
        elif plats.any():
            a=tableau(m.polygons,'area',1,'f4')
            p=plats&(a>1e-7)
            if p.any():
                bilan['faces_uv_plats']+=int(p.sum())
                controle.append([m.name,int(p.sum()),round(float(a[p].sum()),5),[m.materials[i].name for i in np.unique(mi[p])]])
    return dict(**s,**bilan,alertes=anomalies,uv_a_verifier=sorted(controle,key=lambda x:-x[2]),
                empreintes_images_incorporees=images)

def verifier(fichier, dossier):
    bpy.ops.wm.open_mainfile(filepath=str(fichier),use_scripts=False,load_ui=False)
    r=inventaire()
    dossier.mkdir(exist_ok=True,parents=True)
    sortie=dossier/(fichier.stem+'.json')
    sortie.write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n')
    print(fichier.name,{k:v for k,v in r.items() if type(v)==int},'alertes',len(r['alertes']),flush=True)
    with (dossier/(fichier.stem+'.tsv')).open('w') as f:
        print('objet','type','donnée','faces','collections','matériaux',sep='\t',file=f)
        for o in bpy.data.objects:
            print(o.name,o.type,o.data.name if o.data else '',len(o.data.polygons) if o.type=='MESH' else '',
                  ', '.join(c.name for c in o.users_collection),', '.join(m.name for m in o.material_slots),sep='\t',file=f)
    return r

if __name__=='__main__':
    dest,*fichiers=sys.argv[sys.argv.index('--')+1:]
    for fichier in fichiers:
        verifier(Path(fichier).resolve(),Path(dest).resolve())
