"""Reprendre les mesures de chambre à réglages constants. Pas de sauvegarde du fichier Blender."""
import sys,os,json,math
from pathlib import Path
import bpy
from mathutils import Vector,Quaternion
import rendre
ICI=Path(__file__).resolve().parent
def lire():
    return json.loads((ICI/'prises.json').read_text())
def installer(s):
    p=lire()
    nom='Passages • caméras de contrôle'
    g=bpy.data.collections.get(nom)
    if not g:
        g=bpy.data.collections.new(nom)
        s.collection.children.link(g)
        g.color_tag='COLOR_05'
    for k,v in p.items():
        n='Relecture • '+k
        o=g.objects.get(n)
        if not o:
            o=bpy.data.objects.new(n,bpy.data.cameras.new(n))
            g.objects.link(o)
        o.location=v['eye']
        o.rotation_mode='QUATERNION'
        o.rotation_quaternion=Quaternion(v['rotation']) if 'rotation' in v else (Vector(v['target'])-Vector(v['eye'])).to_track_quat('-Z','Y')@Quaternion((0.,0.,1.),math.radians(v.get('roll',0)))
        a=o.data
        a.lens=v['lens'] if 'lens' in v else 18/math.tan(math.radians(v['fov']/2))
        a.clip_start=.035;a.clip_end=80000.;a.sensor_fit='HORIZONTAL';a.sensor_width=36;a.display_size=.15
        a.shift_x=v.get('shift_x',0);a.shift_y=v.get('shift',v.get('shift_y',0))
        o['exposition']=v['expo'];o['rapport_largeur_hauteur']=v['aspect'];o['document']=v['photo'] or 'Vol de référence'
        rendre.CAMERAS[k]=n
        rendre.VUES[k]=(v['aspect'],1.)
    bpy.context.view_layer.update()
def calcul(f,d,noms):
    d=d.resolve()
    bpy.ops.wm.open_mainfile(filepath=str(f.resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene;s.frame_set(398)
    p=lire()
    if d.name in ('soleil','temoin-nord'):
        sun=s.objects['Soleil du sud-ouest']
        sun.animation_data_clear()
        sun.rotation_mode='QUATERNION'
        sun.rotation_quaternion=(-Vector((.424024,.734431,.529919))).to_track_quat('-Z','Y')
        bpy.context.view_layer.update()
    rendre.cadrer=installer
    c={'r':(1000,6),'s':(840,5),'n':(848,6),'g':(990,6),'p':(910,5),'photo':(1280,7)}
    formats={k:c[v['format']] for k,v in p.items()}
    if d.name=='essai':formats={k:(488,3) for k in p}
    if not noms:noms=list(p)
    rendre.rendre(d,496,4,noms,formats)
if __name__=='__main__':
    calcul(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3:])
