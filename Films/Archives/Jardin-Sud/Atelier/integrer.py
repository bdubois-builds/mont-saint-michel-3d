"""Tester l'ajout sur Mont-V39. Sauvegarde dans un nouveau fichier seulement sur demande."""
import sys,bpy,json,hashlib,argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from terrasse_sud import appliquer, afficher, ARBRES, MOD, COL

def empreinte(src):
    with src.open('rb') as f:
        d=hashlib.sha256()
        for b in iter(lambda:f.read(2**20),b''):d.update(b)
    return d.hexdigest()

def tester(s):
    camera=s.camera;instant=s.frame_current
    n=len(s.objects)
    resultat=appliquer(s)
    noms=[o.name for o in s.objects if o.modifiers.get(MOD)]
    nb=len(s.collection.children[COL].objects)
    if len(s.objects)!=n+nb:raise ValueError('Comptage du secteur')
    for actif in (True,False,True):
        afficher(s,actif)
        bpy.context.view_layer.update()
        for o in noms:
            mod=s.objects[o].modifiers[MOD]
            assert mod.show_viewport==mod.show_render==actif
        for o in ARBRES:
            assert s.objects[o].hide_viewport==s.objects[o].hide_render==actif
        assert s.collection.children[COL].hide_render!=actif
    assert appliquer(s)=={'existant':True} and len(s.objects)==n+nb
    assert s.camera==camera and instant==s.frame_current
    resultat.update(objets_ajoutes=nb,objets_avant=n,commutation=True,
        repetition_sans_doublon=True,camera=camera.name if camera else None,
        image=instant,modificateurs=noms,blender=bpy.app.version_string)
    return resultat

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source',type=Path)
    p.add_argument('--copie',type=Path)
    p.add_argument('--rapport',type=Path)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    for f in (a.copie,a.rapport):
        if f and f.exists():p.error('Choisir une nouvelle destination pour '+str(f))
    if a.copie and a.copie.suffix!='.blend':p.error('Copie .blend requise')
    if a.rapport and a.rapport.suffix!='.json':p.error('Rapport .json requis')
    sha=empreinte(a.source)
    if sha!='8790991f39f391c8f132d29b0c880e7d8e1a3e20fc8444438c8b7f90b2507144':
        p.error('Le fichier fourni ne correspond pas au master V39 contrôlé.')
    bpy.ops.wm.open_mainfile(filepath=str(a.source.resolve()),load_ui=False,use_scripts=False)
    if any(lib.is_missing for lib in bpy.data.libraries):p.error('Bibliothèque de tournage manquante')
    resultat=tester(bpy.context.scene)
    resultat['source_sha256']=sha
    if a.copie:
        bpy.ops.wm.save_as_mainfile(filepath=str(a.copie.resolve()),compress=True,relative_remap=True)
    assert empreinte(a.source)==sha
    msg=json.dumps(resultat,ensure_ascii=False,indent=2)
    print(msg)
    if a.rapport:a.rapport.write_text(msg+'\n',encoding='utf-8')
