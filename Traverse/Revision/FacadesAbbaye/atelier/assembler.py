"""Reconstruire les travées du nord et compléter les vestiges de la terrasse."""
from pathlib import Path
import sys,json,hashlib,importlib
import numpy as np
import bpy
import cadres

REFERENCE='e708a58b0590c67171187bd5505f113df9c0f6b2e2b2e64ed5fe3946bb01ca4d'
MODIFS=('mer','vestiges')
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
    if sha(entree)!=REFERENCE:raise ValueError('Choisir la copie de la revue des textures non modifiée.')
    bpy.ops.wm.open_mainfile(filepath=str(entree),use_scripts=False,load_ui=True)
    s=bpy.context.scene
    assert s.get('msm_textures') and not s.get('msm_travees')
    journal=dict(source=entree.name,empreinte=REFERENCE,film=film())
    notes=sortie.parent/'mesures'/'operations.json'
    journal['forme_initiale']=geometrie()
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
    import mer,sondes
    assert all(nouveaux[k]==v for k,v in anciens.items())
    journal['ajouts']=sorted(set(nouveaux)-set(anciens))
    journal['zones']=journal['ajouts']+[mer.OUEST,mer.EST]
    journal['forme']=geometrie()
    assert len(journal['ajouts'])==18
    assert film()==journal['film']
    journal['cameras']=list(cadres.lire())
    cadres.installer(s)
    s['msm_travees']='Façade nord de la Merveille et terrasse occidentale'
    doc=bpy.data.texts.new('Lire • façade nord et terrasse')
    doc.write('Les caméras Extérieur 35 à 41 suivent le mur des Chevaliers puis celui des Hôtes. Les vues 04 à 06 montrent la terrasse ouest.\n')
    doc.write('La caméra de traversée reste active pour la promenade. Les profils et le dessin des plombs sont des restitutions. Voir LIRE.md.\n')
    doc.use_fake_user=True
    rayons=sondes.verifier(journal['mer'])
    assert all(r['conforme']for r in rayons)
    rendre_compte(notes.parent/'volumes.json',sondes.volumes(journal['ajouts']))
    assert 'FINISHED'in bpy.ops.wm.save_as_mainfile(filepath=str(sortie),compress=True,relative_remap=False,copy=True)
    journal['fichier']=sortie.name;journal['sha256']=sha(sortie)
    rendre_compte(notes,journal)
    print('COPIE',journal['sha256'],flush=True)

if __name__=='__main__':monter(*(Path(x).resolve() for x in sys.argv[-2:]))
