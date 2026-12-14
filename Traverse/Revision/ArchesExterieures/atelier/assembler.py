"""Reprendre la révision des arches et verrières et préserver ses images et son film."""
from pathlib import Path
import sys,json,hashlib,importlib
import numpy as np
import bpy
import cadres

REFERENCE='2cd996af792d8f86588001cf0fdbb5c74f500f7b70e07466f07e0a993a3bd91d'
MODIFS=('gaultier','terrasse','logis','portail','occident','archivolte','beffroi')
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
    if sha(entree)!=REFERENCE:raise ValueError('Choisir la copie de la revue des arches et verrières non modifiée.')
    bpy.ops.wm.open_mainfile(filepath=str(entree),use_scripts=False,load_ui=True)
    s=bpy.context.scene
    assert s.get('msm_arches') and not s.get('msm_exterieurs')
    journal=dict(source=entree.name,empreinte=REFERENCE,film=film())
    notes=sortie.parent/'mesures'/'operations.json'
    anciens=set(s.objects.keys())
    for nom in MODIFS:
        module=importlib.import_module(nom)
        assert Path(module.__file__).parent.resolve()==ICI
        bilan=module.appliquer()
        assert bilan,nom
        bpy.context.view_layer.update()
        journal[nom]=bilan
        print('REPRISE',nom,str(bilan)[:128],flush=True)
        rendre_compte(notes,journal)
    journal['zones']=sorted(set(s.objects.keys())-anciens|{'Logis abbatiaux • front méridional','Tribunes et bâtiments monastiques'})
    cadres.installer(s)
    journal['cameras']=list(cadres.lire())
    assert film()==journal['film']
    s['msm_exterieurs']='Arches extérieures • sept secteurs'
    doc=bpy.data.texts.new('Lire • arches extérieures')
    doc.write('Collection « Abbaye • arches extérieures ». Caméras de contrôle à l’image 398, projection horizontale, Cycles.\n')
    doc.write('01 à 03 Saut-Gaultier, 04 à 06 terrasse ouest, 07 à 09 logis, 10 à 12 portail, 13 à 15 cloître, 16 à 18 transept nord, 19 à 21 beffroi, 22 et 23 ensemble, 24 calage du Saut-Gaultier.\n')
    doc.write('Chaque caméra conserve les valeurs de rapport hauteur et largeur, exposition et référence dans ses propriétés. Le film garde sa propre caméra.\n')
    doc.write('Interprétation photographique. Les reliefs, joints, moulures et retraits ne sont pas cotés sur place.\n')
    doc.use_fake_user=True
    assert 'FINISHED'in bpy.ops.wm.save_as_mainfile(filepath=str(sortie),compress=True,relative_remap=False,copy=True)
    journal['fichier']=sortie.name;journal['sha256']=sha(sortie)
    rendre_compte(notes,journal)
    print('COPIE',journal['sha256'],flush=True)

if __name__=='__main__':monter(*(Path(x).resolve() for x in sys.argv[-2:]))
