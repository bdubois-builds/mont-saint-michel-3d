"""La lumière et le parcours sont conservés dans la scène. Les sources initiales sont inchangées."""
from pathlib import Path
import sys,bpy as b,os
sys.path.insert(0,'.')
import accords,prises,compo_degre,sequence
s=b.context.scene
D=b.data
accords.joindre(s)
s['Sources']='IGN, Drones-Center, OSM, plans de Corroyer. Voir Sources.md et notices.'
s['Coordonnées']='Lambert-93 X+367760, Y+6846810. Altitude NGF. Restitution artistique.'
s['Visite']='Visiter.command sur Mac ou exécuter Marcher.py. Chronologie 1–1721 pour le plan-séquence.'
col=D.collections.new("Regards • portes, escaliers et passages")
s.collection.children.link(col)
cam=s.objects['Traversée • plan-séquence']
for name in (*prises.vues,*compo_degre.CAMERAS):
 s.render.resolution_x=3840;s.render.resolution_y=2560
 prises.cadrer(s,name)
 obj=cam.copy();obj.data=cam.data.copy()
 obj.name='Vue • '+name
 obj.data.name=obj.name
 obj.animation_data_clear();obj.data.animation_data_clear()
 obj['exposition']=s.view_settings.exposure;obj['portrait']=s.render.resolution_x<s.render.resolution_y
 col.objects.link(obj)
s.render.resolution_x=2560;s.render.resolution_y=1440
s.render.image_settings.file_format='PNG'
s.render.filepath='//rendus/'
s.camera=cam;cam.data.shift_y=.035;s.frame_set(398)
for t in list(D.texts):
 D.texts.remove(t)
def document(name,txt):
 t=D.texts.new(name);t.write(txt);t.use_fake_user=True
document("Marcher.py",Path("Marcher.py").read_text())
document("Lisez-moi",'''LA TRAVERSÉE  |  Le Mont-Saint-Michel

Le projet réunit le village, les terrasses, l’église et les salles de la Merveille.
Les images 1 à 1721 proposent un aller-retour en plan-séquence.
Le fichier est autonome pour la modélisation et le rendu.

Pour marcher au clavier, gardez le sous-dossier scripts à côté du projet.
Dans une fenêtre d’éditeur de texte, sélectionnez Marcher.py puis Alt + P.
Les vues dédiées aux accès sont rangées dans « Regards • portes, escaliers et passages ».
Les cadrages F01 à F09 montrent les salles basses.
Les crédits et les choix de restitution sont détaillés dans Guide.md et Sources.md.
''')
for c in list(D.collections):
 if c.name.startswith(('Caméras','Points de vue','Regards','Observatoire')):c.color_tag='COLOR_05'
for cname,colr in [('Église haute','COLOR_02'),('Cloître et réfectoire','COLOR_04'),('Portails et passage du cloître','COLOR_03'),('Salles basses','COLOR_06'),('L’ascension • Châtelet et Grand Degré','COLOR_02')]:
 D.collections[cname].color_tag=colr
s.cycles.preview_samples=16;s.cycles.use_preview_denoising=True
s.render.use_persistent_data=True
s.cycles.use_denoising=True
s.render.film_transparent=False
b.context.preferences.filepaths.save_version=0
b.context.view_layer.update()
b.ops.file.pack_all()
D.orphans_purge(do_recursive=True)
b.ops.wm.save_as_mainfile(filepath=str(Path('MontFinal.blend').resolve()),compress=True)
print('Livré',s.name,len(D.scenes),len(s.objects),len(D.meshes),len(D.materials))
