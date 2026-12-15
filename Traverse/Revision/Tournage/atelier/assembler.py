"""Préparer la copie de tournage du Mont-Saint-Michel."""
from pathlib import Path
import sys,json,hashlib,importlib
import numpy as np
import bpy


REFERENCE='c1557be86eac710f5572bd59972a12417fe8e601f1a58480fa507801ccbd25ae'
ICI=Path(__file__).resolve().parent

def sha(f):
    with f.open('rb')as s:return hashlib.file_digest(s,'sha256').hexdigest()

def convertir(v):
    if isinstance(v,np.ndarray):return v.tolist()
    if isinstance(v,np.generic):return v.item()
    raise ValueError(str(type(v)))

def rendre_compte(f,r):
    f.parent.mkdir(parents=True,exist_ok=True)
    f.write_text(json.dumps(r,default=convertir,ensure_ascii=False,indent=2)+'\n')

def film():
    s=bpy.context.scene
    return dict(nom=s.name,camera=s.camera.name,plage=[s.frame_start,s.frame_end,s.frame_current],moteur=s.render.engine,
        cadence=s.render.fps,sortie=[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage],
        exposition=s.view_settings.exposure,vue=s.view_settings.view_transform,alpha=s.render.film_transparent,
        eclairage=sorted([o.name,o.data.type,o.data.energy,list(o.data.color)]for o in s.objects if o.type=='LIGHT'),
        reperes=[[m.name,m.frame,m.camera.name if m.camera else None]for m in s.timeline_markers],
        anim=len(bpy.data.actions),formes=len(bpy.data.shape_keys))

def monter(f,sortie):
    import controle,pont,crypte,raccord,boutique,bancs,fournil,integrer
    if sortie.exists():raise FileExistsError(sortie)
    assert sha(f)==REFERENCE
    bpy.ops.wm.open_mainfile(filepath=str(f),use_scripts=False,load_ui=True)
    s=bpy.context.scene
    assert s.get('msm_passages') and not s.get('msm_tournage')
    d=ICI.parent/'mesures'
    etat=dict(source=f.name,empreinte=REFERENCE,avant=film())
    for a in (pont,crypte,raccord,boutique,bancs,fournil):
        etat[a.__name__]=a.appliquer(ICI.parent/'scripts') if a==bancs else a.appliquer()
        print('En place',a.__name__,flush=True)
    s['msm_tournage']='La Traversée, Vol sacré et Sous le chœur. Voir Lire • dernier tournage.'
    integrer.installer()
    s.render.image_settings.color_depth='16'
    s.render.use_stamp=False
    s.render.filepath='//rendus/TR/image_'
    bpy.context.view_layer.update()
    etat['apres']=film()
    assert all(etat['avant'][k]==v for k,v in etat['apres'].items() if k!='eclairage')
    rendre_compte(d/'operations.json',etat)
    print('Enregistrement',flush=True)
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(sortie),compress=True,relative_remap=False,copy=True)
    etat.update(fichier=sortie.name,sha256=sha(sortie))
    rendre_compte(d/'operations.json',etat)
    print('Copie',etat['sha256'],flush=True)

if __name__=='__main__':monter(*(Path(x).resolve() for x in sys.argv[-2:]))
