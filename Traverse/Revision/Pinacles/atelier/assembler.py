"""Reprendre le chevet de la Traversée dans une copie distincte."""
from pathlib import Path
import sys,json,hashlib,importlib
import numpy as np
import bpy
import cadres

REFERENCE='4ef13b3e5d23deb66683d0c2b6d6b70bc61cbedf138ea99ac3ba88736326848b'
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
    import pinacles,balustrade,controle
    if sortie.exists():raise FileExistsError(sortie)
    assert sha(f)==REFERENCE
    bpy.ops.wm.open_mainfile(filepath=str(f),use_scripts=False,load_ui=True)
    s=bpy.context.scene
    assert s.get('msm_travees') and not s.get('msm_pinacles')
    d=sortie.parent/'mesures'
    etat=dict(source=f.name,empreinte=REFERENCE,film=film())
    rendre_compte(d/'inventaire-avant.json',controle.inventaire())
    etat['pinacles']=pinacles.appliquer()
    etat['balustrade']=balustrade.appliquer()
    bpy.context.view_layer.update()
    cadres.installer(s)
    etat['cameras']=list(cadres.lire())
    assert film()==etat['film']
    s['msm_pinacles']='Pinacles de la terrasse, des arcs-boutants, de la dentelle et du chœur'
    doc=bpy.data.texts.new('Lire • les pinacles')
    doc.write('La caméra animée de la visite reste active. À l’image 398, voir les caméras Pinacles • 14-Parapet, 13-AlSepPhoenix, 02-Dentelle et 06-Fleuron.\n')
    doc.write('La collection Chevet • pinacles sculptés contient les 40 ouvrages. R désigne la terrasse, M les piles intermédiaires, E les culées extérieures, I le mur haut. E03 domine l’escalier de Dentelle.\n')
    doc.write('Relevé Drones-Center de 2022 pour le Centre des monuments nationaux, CC BY 4.0. Coupes et photos, dont AlSepPhoenix (Wikimedia Commons, CC BY 4.0). Les sculptures et la patine sont interprétées. Les axes R09 et R10 reprennent les têtes basses observées au relevé.\n')
    doc.use_fake_user=True
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(sortie),compress=True,relative_remap=False,copy=True)
    etat.update(fichier=sortie.name,sha256=sha(sortie))
    rendre_compte(d/'operations.json',etat)
    print('Copie',etat['sha256'],flush=True)

if __name__=='__main__':monter(*(Path(x).resolve() for x in sys.argv[-2:]))
