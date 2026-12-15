"""Reprendre la dernière révision Drone et préserver ses images et son film."""
from pathlib import Path
import sys,json,hashlib,importlib
import numpy as np
import bpy
import cadres,ogival

REFERENCE='49010ba88d367c6031569d93e662a465be1a1ce5166b236e963de0a635f70844'
MODIFS=('lateral','ferrures','souffle','ogival','verre_choeur','romanes','galeries','lancettes','boutants','incidence')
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

def monter(entree,sortie):
    if sortie.exists():raise FileExistsError(sortie)
    if sha(entree)!=REFERENCE:raise ValueError('Choisir la copie de la revue Drone non modifiée.')
    bpy.ops.wm.open_mainfile(filepath=str(entree),use_scripts=False,load_ui=True)
    s=bpy.context.scene
    assert s.get('msm_drone') and not s.get('msm_arches')
    journal=dict(source=entree.name,empreinte=REFERENCE,film=film(),avant=ogival.sonder())
    notes=sortie.parent/'mesures'/'operations.json'
    for nom in MODIFS:
        module=importlib.import_module(nom)
        assert Path(module.__file__).parent.resolve()==ICI
        bilan=module.appliquer()
        assert bilan,nom
        bpy.context.view_layer.update()
        journal[nom]=bilan
        print('REPRISE',nom,str(bilan)[:128],flush=True)
        rendre_compte(notes,journal)
    cadres.installer(s)
    journal['cameras']=list(cadres.lire())
    journal['apres']=ogival.sonder()
    assert journal['apres']['traversants']==0
    assert film()==journal['film']
    s['msm_arches']='Étude • arcs romans et gothiques, cloître et réseaux de verre'
    doc=bpy.data.texts.new('Lire • arches et verrières')
    doc.write('Collection « Abbaye • arches et verrières ». Les caméras fixes Étude sont documentées dans le dossier de comparaison.\n')
    doc.write('Revue à l’image 398 sous Cycles. Le film et les lumières du modèle Drone sont conservés.\n')
    doc.write('Ouvrir 03 pour le disque, 05 pour le remplage du bras nord, 13 pour le rond-point, 20 pour les plombs du réfectoire et 24 pour la galerie.\n')
    doc.write('Les profils, épaisseurs, couleurs, quelques cotes et la répartition de plusieurs motifs sont interprétés à partir des photos et des planches.\n')
    doc.use_fake_user=True
    assert 'FINISHED'in bpy.ops.wm.save_as_mainfile(filepath=str(sortie),compress=True,relative_remap=False,copy=True)
    journal['fichier']=sortie.name;journal['sha256']=sha(sortie)
    rendre_compte(notes,journal)
    print('COPIE',journal['sha256'],flush=True)

if __name__=='__main__':monter(*(Path(x).resolve() for x in sys.argv[-2:]))
