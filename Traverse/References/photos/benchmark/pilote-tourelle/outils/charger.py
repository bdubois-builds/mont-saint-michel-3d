# Module commun : charge seulement les collections utiles du .blend (mémoire limitée).
import bpy, resource
P='/workspace/msm-fix/Traverse-fix.blend'
UTILES=['Abbaye','Église haute','Abbatiale • chœur flamboyant','Cloître et réfectoire','Portails et passage du cloître','Relief','Remparts','Patine • maçonnerie en relief','L’ascension • Châtelet et Grand Degré','Couvertures • faîtages, solins et zinc','Baie et lumières']
def charger(noms=UTILES, chemin=P):
    with bpy.data.libraries.load(chemin) as (src, dst):
        dst.collections=[n for n in noms if n in src.collections]
    for c in list(dst.collections):
        if c and c.name not in [x.name for x in bpy.context.scene.collection.children]:
            try: bpy.context.scene.collection.children.link(c)
            except RuntimeError: pass
    print('CHARGE',[(c.name,len(c.all_objects)) for c in dst.collections if c],'MEM',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024,flush=True)
