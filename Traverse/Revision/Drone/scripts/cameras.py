"""Caméras de comparaison. Angles dérivés des projections visibles dans les captures."""
import sys,os,math,bpy,json
from mathutils import Quaternion,Vector
from pathlib import Path
import rendre
D=Path(__file__).resolve().parent.parent
cadres=json.loads((D/'scripts/prises.json').read_text())
def installer(s):
    collection='Abbaye • contrôles drone'
    g=bpy.data.collections.get(collection)
    if not g:
        g=bpy.data.collections.new(collection)
        s.collection.children.link(g)
        g.color_tag='COLOR_04'
    for n,p in cadres.items():
        nom='Drone • '+n
        ob=g.objects.get(nom)
        if not ob:
            ob=bpy.data.objects.new(nom,bpy.data.cameras.new(nom))
            g.objects.link(ob)
        ob.location=p['eye']
        ob.rotation_mode='QUATERNION'
        ob.rotation_quaternion=(Vector(p['target'])-Vector(p['eye'])).to_track_quat('-Z','Y')@Quaternion((0.,0.,1.),math.radians(p.get('roll',0)))
        o=ob.data;o.lens=18/math.tan(math.radians(.5*p['fov']))
        o.clip_start=.04;o.clip_end=80000.;o.sensor_fit='HORIZONTAL';o.sensor_width=36;o.display_size=.2
        o.shift_x=p.get('shift_x',0);o.shift_y=p.get('shift',p.get('shift_y',0))
        ob['exposition']=p['expo']
        ob['rapport_largeur_hauteur']=p['aspect']
        rendre.CAMERAS[n]=nom
        rendre.VUES[n]=(p['aspect'],1.)
    for n in range(0,360,30):
        nom='Large%03d'%n
        rendre.CAMERAS[nom]='Photo • '+nom
        rendre.VUES[nom]=(5,4)
    for v in ('01-mer','09-chevet'):
        rendre.CAMERAS['Detail-'+v]=rendre.CAMERAS[v]
        rendre.VUES['Detail-'+v]=rendre.VUES[v]
    bpy.context.view_layer.update()
def calcul(f,dest,noms):
    bpy.ops.wm.open_mainfile(filepath=str(f.resolve()),use_scripts=False,load_ui=False)
    rendre.cadrer=installer
    qs={}
    for n in noms:
        if n.startswith('Large'):qs[n]=(448,3)
        elif n.startswith('Detail'):qs[n]=(1236,10) if n=='Detail-01-mer' else (947,8)
        elif n in ('01-mer','02-ouest','03-haut','04-degre','06-rose','15-ref','12-nord','24-lancettes','27-mur'):
            qs[n]=(768,5)
        elif n.startswith('P') or n in ('BaiesOuest','Preau','RondPoint','CloitreNord','Triforium'):
            qs[n]=(512,4)
        else:qs[n]=(608,4)
    rendre.rendre(dest,496,4,noms,qs)
if __name__=='__main__':
    priorite=['01-mer','02-ouest','03-haut','04-degre','24-lancettes','27-mur','06-rose','15-ref','17-tour','09-chevet','28-pentes','P130','P016','P033','P034','P044','P045']
    vues=sys.argv[3:]
    if vues==['--campagne']:
        debut=['09-chevet','11-portail','01-mer','15-ref','27-mur','02-ouest','03-haut','06-rose','24-lancettes','07-arcs','08-sud','30-croisee','31-raccord','32-tourelle']
        vues=debut+[n for n in cadres if n not in debut]+['Large%03d'%n for n in range(0,360,30)]+['Detail-09-chevet','Detail-01-mer']
    calcul(Path(sys.argv[1]),Path(sys.argv[2]).resolve(),vues or priorite+[n for n in cadres if n not in priorite])
