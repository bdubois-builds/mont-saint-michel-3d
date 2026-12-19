"""Lancer les mêmes rayons sur les scènes V57 et V58 à l'image 398. Python 3.11 avec bpy 4.5.17."""
import csv, hashlib, json, sys
from pathlib import Path as P
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ICI=P(__file__).resolve().parent
def lire(p):
    return json.loads(p.read_text(encoding='utf-8'))
def sonder(ver):
    assert ver in ('V57','V58','V58-Finition','V58-Passage')
    sortie=P('Controle')/('Reperage-'+ver+'.csv')
    if sortie.exists() or sortie.is_symlink():raise FileExistsError(sortie)
    sortie.parent.mkdir(exist_ok=True)
    nom='Mont-'+ver+'.blend'
    fichier=P('Atlas' if ver=='V57' else 'Accords','Scenes',nom).resolve()
    if ver=='V57':empreinte=lire(ICI/'index.json')[nom][0]
    elif ver=='V58-Passage':empreinte=lire(P('Controle/passage.json'))['sha256']
    elif ver=='V58-Finition':empreinte=lire(P('Controle/finition.json'))['sha256']
    else:empreinte=lire(P('Controle/chantier.json'))['sha256']
    with fichier.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==empreinte
    bpy.ops.wm.open_mainfile(filepath=str(fichier),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    s.frame_set(398)
    assert len(s.objects)=={'V57':7015,'V58':7024,'V58-Passage':7026,'V58-Finition':lire(P('Controle/finition.json'))['objets'] if ver=='V58-Finition' else -1}[ver]
    assert not any(img.source=='FILE' and not img.packed_file and not P(bpy.path.abspath(img.filepath,library=img.library)).is_file() for img in bpy.data.images)
    print(ver,len(s.objects),len(bpy.data.materials),len(bpy.data.images),flush=True)
    dg=bpy.context.evaluated_depsgraph_get()
    table={p['id']:p for p in lire(ICI/'douze.json')}
    rows=[]
    for key,points in lire(ICI/'reperes.json').items():
        q=table[key]
        eye=Vector(q['eye'])
        rot=(Vector(q['look'])-eye).to_track_quat('-Z','Y')
        cache={}
        for x,y,label in points:
            u=(x+.5-1920)/3840
            v=(1080-y-.5)/3840+q.get('shift',0)
            rayon=(rot@Vector((36*u,36*v,-q['mm']))).normalized()
            ok,hit,_,i,o,A=s.ray_cast(dg,eye,rayon,distance=5000)
            row=dict(id=key,pixel_x=x,pixel_y=y,repere=label,objet='',materiau='',x_m='',y_m='',z_local_m='',face='',distance_m='')
            if ok:
                row.update(objet=o.name,x_m=round(hit.x,4),y_m=round(hit.y,4),z_local_m=round(hit.z,4),face=i,distance_m=round((hit-eye).length,4))
                if o.type=='MESH':
                    ev=o.evaluated_get(dg)
                    f=i
                    if len(o.modifiers):
                        if o.name not in cache:cache[o.name]=BVHTree.FromObject(o,dg)
                        _,_,f,_=cache[o.name].find_nearest(A.inverted_safe()@hit,.004)
                    if f is not None and 0<=f<len(ev.data.polygons):
                        b=ev.data.polygons[f].material_index
                        if b<len(ev.material_slots) and ev.material_slots[b].material:
                            row['materiau']=ev.material_slots[b].material.name
            rows.append(row)
        print(key,len(points),flush=True)
    if ver=='V58-Passage':
        # Le centre de chaque nouvelle coupe est projeté dans la caméra du chemin.
        q=table['E04']
        eye=Vector(q['eye'])
        rot=(Vector(q['look'])-eye).to_track_quat('-Z','Y')
        e=[]
        for i,bloc in enumerate(lire(ICI/'decoupes.json')):
            pos=sum((Vector(v)for v in bloc['coupe']),Vector())/len(bloc['coupe'])
            cam=rot.inverted()@(pos-eye)
            x=1920-.5-cam.x*q['mm']*3840/(36*cam.z)
            y=1080-.5+cam.y*q['mm']*3840/(36*cam.z)+3840*q.get('shift',0)
            dans=cam.z<0 and 0<=x<3840 and 0<=y<2160
            ok,p,n,f,obj,m=s.ray_cast(dg,eye,(pos-eye).normalized(),distance=5000)
            objet=obj.name if ok else ''
            e.append(dict(coupe=i+1,x=round(x,1),y=round(y,1),cadre=dans,premier_contact=objet if dans else 'Hors cadre'))
            print('Coupe',i+1,round(x),round(y),dans,objet,flush=True)
        with P('Controle/Coupes.csv').open('x',encoding='utf-8-sig',newline='')as fout:
            writer=csv.DictWriter(fout,fieldnames=list(e[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(e)

    with sortie.open('x',encoding='utf-8-sig',newline='')as out:
        w=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(ver,len(rows),'rayons',flush=True)

if __name__=='__main__':
    for ver in sys.argv[1:] or ['V58']:sonder(ver)

