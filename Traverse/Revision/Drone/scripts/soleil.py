"""Soleil extérieur orienté vers la façade nord, épreuve non enregistrée dans la scène."""
from pathlib import Path
import sys,math,json
import bpy
from mathutils import Vector
import cameras,rendre

def epreuve(f,dest):
    bpy.ops.wm.open_mainfile(filepath=str(f),use_scripts=False,load_ui=False)
    s=bpy.context.scene
    s.frame_set(398)
    bpy.context.view_layer.update()
    soleil=s.objects['Soleil du sud-ouest']
    assert soleil.data.type=='SUN' and not soleil.parent and not soleil.constraints
    def reglage():
        bpy.context.view_layer.update()
        return dict(direction=list(soleil.matrix_world.to_quaternion()@Vector((0.,0.,1.))),
                    energie=soleil.data.energy,taille_angulaire=soleil.data.angle,
                    couleur=list(soleil.data.color))
    avant=reglage()
    # Repère de la scène. NE à 30 degrés à l'est de l'axe Y, hauteur 32 degrés.
    a,h=math.radians(30),math.radians(32)
    v=Vector((math.cos(h)*math.sin(a),math.cos(h)*math.cos(a),math.sin(h)))
    soleil.animation_data_clear()
    soleil.rotation_mode='QUATERNION'
    soleil.rotation_quaternion=(-v).to_track_quat('-Z','Y')
    apres=reglage()
    assert (Vector(apres['direction'])-v).length<.001
    dest.mkdir(exist_ok=True,parents=True)
    (dest/'soleil.json').write_text(json.dumps(dict(original=avant,nord_est=apres),indent=2)+'\n')
    noms=['01-mer','24-lancettes','03-haut','19-est']
    formats={n:((608,4) if n=='19-est'else (768,5))for n in noms}
    rendre.cadrer=cameras.installer
    rendre.rendre(dest,496,4,noms,formats)
    assert reglage()==apres
if __name__=='__main__':epreuve(*(Path(p).resolve()for p in sys.argv[-2:]))
