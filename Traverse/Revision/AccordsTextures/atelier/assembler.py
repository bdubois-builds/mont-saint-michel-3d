"""Reprendre la révision des arches extérieures et préserver ses images et son film."""
from pathlib import Path
import sys,json,hashlib,importlib
import numpy as np
import bpy
import cadres

REFERENCE='53a2a9df64ea8e85837e34b4b50b16d43d58150928d6438edecc06c9ec3bb642'
MODIFS=('terrasse','sud','portail','logis','ouest','nord','beffroi','facades')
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

def geometrie():
    # Sommets et topologie, indépendants des textures et des numéros de matériau.
    import controle
    h=hashlib.sha256()
    compte=0
    for m in sorted(bpy.data.meshes,key=lambda m:m.name):
        h.update(m.name.encode())
        for bloc,champ,dim,typ in ((m.vertices,'co',3,'f4'),(m.edges,'vertices',2,'i4'),
            (m.loops,'vertex_index',1,'i4'),(m.polygons,'loop_start',1,'i4')):
            h.update(controle.tableau(bloc,champ,dim,typ))
        compte+=len(m.vertices)
    return dict(sommets=compte,empreinte=h.hexdigest())

def affectations():
    return {o.name:[m.material.name if m.material else None for m in o.material_slots]
            for o in bpy.context.scene.objects if o.type=='MESH'}

def monter(entree,sortie):
    if sortie.exists():raise FileExistsError(sortie)
    if sha(entree)!=REFERENCE:raise ValueError('Choisir la copie de la revue des arches extérieures non modifiée.')
    bpy.ops.wm.open_mainfile(filepath=str(entree),use_scripts=False,load_ui=True)
    s=bpy.context.scene
    assert s.get('msm_exterieurs') and not s.get('msm_textures')
    journal=dict(source=entree.name,empreinte=REFERENCE,film=film())
    notes=sortie.parent/'mesures'/'operations.json'
    journal['forme']=geometrie()
    anciens=affectations()
    for nom in MODIFS:
        module=importlib.import_module(nom)
        assert Path(module.__file__).parent.resolve()==ICI
        bilan=module.appliquer()
        assert bilan,nom
        bpy.context.view_layer.update()
        journal[nom]=bilan
        print('REPRISE',nom,str(bilan)[:128],flush=True)
        rendre_compte(notes,journal)
    nouveaux=affectations()
    journal['zones']=sorted(k for k,v in nouveaux.items() if v!=anciens[k])
    assert journal['forme']==geometrie()
    assert film()==journal['film']
    journal['cameras']=list(cadres.lire())
    cadres.installer(s)
    s['msm_textures']='Harmonisation des matériaux extérieurs'
    doc=bpy.data.texts.new('Lire • cohérence des textures')
    doc.write('Les caméras Extérieur 01 à 24 reprennent les contrôles des arches. Les vues 25 à 34 suivent la Merveille, les couvertures et le chevet.\n')
    doc.write('Épreuves dans Cycles à l’image 398. Les essais de soleil au nord-est sont réservés au comparateur.\n')
    doc.write('Conserver la caméra de la traversée pour la promenade. Voir LIRE.md pour les correspondances et les limites du contrôle.\n')
    doc.use_fake_user=True
    assert 'FINISHED'in bpy.ops.wm.save_as_mainfile(filepath=str(sortie),compress=True,relative_remap=False,copy=True)
    journal['fichier']=sortie.name;journal['sha256']=sha(sortie)
    rendre_compte(notes,journal)
    print('COPIE',journal['sha256'],flush=True)

if __name__=='__main__':monter(*(Path(x).resolve() for x in sys.argv[-2:]))
