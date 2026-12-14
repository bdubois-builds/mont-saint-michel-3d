"""Caméras de contrôle du deuxième passage. Angles d'orbite comptés du nord vers l'est."""
import bpy
from mathutils import Vector
from math import radians, sin, cos
from pathlib import Path
import sys, json
ICI=Path(__file__).resolve().parent
sys.path[:0]=[str(ICI.parent),str(ICI.parents[1]/'Construction')]
from espace import nef, abbaye, ANG
import rendre

CADRES={}
def ajouter(nom,pos,cible,focale=28,expo=.12,fmt=(3,2)):
    CADRES[nom]=(pos,cible,focale,expo,fmt)
for i in range(24):
    az=radians(i*15)
    ajouter('Tour%03d'%(i*15),(-3+106*sin(az),6+106*cos(az),111),(-3,6,106),29,.08,(6,5))

    ajouter('Large%03d'%(i*15),(-3+124*sin(az),6+124*cos(az),111),(-3,6,100),27,.08,(5,4))
def eglise(n,p,c,f):
    ajouter(n,nef(*p),nef(*c),f,.22)
eglise('ArcadeNord',(-26.71,-3.1,1.66),(-26.71,4.65,4.8),25)
eglise('TribuneNord',(-29.4,-1.55,1.66),(-26.71,4.50,9.40),42)
eglise('ArcadeSud',(-20.99,3.1,1.66),(-20.99,-4.65,4.8),24)
eglise('RondPoint',(5.40,-1.92,2.20),(12.41,3.68,6.15),27)
eglise('Triforium',(3.4,-3.22,2.22),(7.25,5.0,12.8),45)
eglise('PilesCroisee',(-15.5,0,1.65),(0,0,10.6),21)
eglise('ReversArcade',(-18.8,7.15,1.65),(-23,-3.45,4.0),19)
ajouter('Preau',abbaye(0,-.4,1.62),abbaye(-9,-.4,2.1),35,.22)
ajouter('Colonnettes',abbaye(-10.85,-5.2,1.62),abbaye(-8.4,-1.75,2.15),28,.53)
ajouter('GalerieOuest',abbaye(-9.85,-3.48,1.6),abbaye(-12,0,1.6),21,.5)
ajouter('Chevet',nef(44,0,14.4),nef(15.5,0,13.8),40,.1)
ajouter('BoutantsNord',nef(26,24,13),nef(11,6,12.3),33,.1)
ajouter('BoutantsSud',nef(25,-23,12),nef(11,-6,12.3),33,.1)
ajouter('ExtTransept',nef(-17.3,24,5.0),nef(.0,14,13.),26,.1)
ajouter('GaleriesMer',abbaye(-48,41,-7),abbaye(-4,10,-4),37,.1)
ajouter('Passage',(-9,-29,82.),(-7,-9,85.),22,.2)
ajouter('Beffroi',(-20,-29,95.),(0,-.5,107.4),50,.1)
ajouter('Porte',nef(-53,-1.0,1.7),nef(-34,-1,7.4),28,.1)
ajouter('CloitreNord',abbaye(-9.56,8.22,1.51),abbaye(-11.,10.72,1.60),35,.54)
ajouter('BaiesOuest',abbaye(-10.15,.70,1.62),abbaye(-13.15,.68,1.52),13,.48)
ajouter('Deambulation',abbaye(-5.6,-3.3,1.55),abbaye(-9.78,-7.55,1.9),27,.21)
ajouter('Nord',nef(-23.,38.,10.),nef(-6.55,19.6,9.5),31,.1)
ajouter('ChapellesNord',(30,34,106),(14,10,98),42,.1)
ajouter('ChapellesSud',(48,-20,108),(18,2,98),48,.1)
eglise('Frise',(5.20,-3.4,11.85),(6.95,5,12.8),35)
eglise('Oculus',(-6.55,-6.5,5.5),(-6.55,-19.9,11.9),29)
# Les panoramas visent le milieu de la zone, avec une ligne d'horizon horizontale.
def sphere(n,p,c,e):
    ajouter(n,p,(c[0],c[1],p[2]),None,e,(2,1))
sphere('SphereNef',nef(-23.6,.0,1.75),nef(0,0,1.75),.32)
sphere('SphereChoeur',nef(1.45,-.15,2.18),nef(12,0,2.),.25)
sphere('SphereCloitre',abbaye(-10.6,-4.7,1.65),abbaye(-3.,.05,1.65),.54)
sphere('SpherePreau',abbaye(0,.1,1.68),abbaye(0,-9,1.65),.15)
sphere('SphereChevet',nef(37,1,14.),nef(15,0,14),.10)
sphere('SphereParvis',nef(-51,-.9,1.68),nef(-34,-.9,1.7),.13)
def configurer(s):
    col=s.collection.children.get('Abbaye • revue 360')
    if not col:
        col=bpy.data.collections.new('Abbaye • revue 360')
        s.collection.children.link(col)
        col.color_tag='COLOR_05'
    for n,(position,cible,f,expo,fmt) in CADRES.items():
        if col.objects.get('Photo • '+n):
            continue
        opt=bpy.data.cameras.new('360 • '+n)
        o=bpy.data.objects.new('Photo • '+n,opt)
        col.objects.link(o)
        o.location=position
        o.rotation_euler=(Vector(cible)-Vector(position)).to_track_quat('-Z','Y').to_euler()
        opt.sensor_fit='HORIZONTAL'
        opt.clip_start=.04
        opt.clip_end=30000.
        opt.display_size=.32
        if f is None:
            opt.type='PANO'
            opt.panorama_type='EQUIRECTANGULAR'
        else:
            opt.lens=f
        o['exposition']=expo
        o['format_photo']=list(fmt)
    bpy.context.view_layer.update()

def calculer(scene,dest,qualite,noms):
    bpy.ops.wm.open_mainfile(filepath=str(scene.resolve()),use_scripts=False,load_ui=False)
    rendre.cadrer=configurer
    rendre.VUES.update({k:v[-1] for k,v in CADRES.items()})
    if not noms:
        noms=[n for n in CADRES if not n.startswith(('Tour','Sphere','Large'))]+[n for n in CADRES if n.startswith('Tour')]
    formats={n:((512,4) if n.startswith('Tour') else (640,5)) for n in noms}
    for n in ('CloitreNord','BaiesOuest','Deambulation','Nord','ChapellesNord','ChapellesSud','Frise','Oculus'):
        if n in formats:formats[n]=(544,4)
    if qualite=='complet':
        noms=[k for k in CADRES if k.startswith('Large')]+[n for n in CADRES if n.startswith('Sphere')]
    for n in noms:
        if n.startswith('Sphere'):
            formats[n]=(1536,4) if n in ('SphereNef','SphereChoeur') else (1792,4)
        elif n.startswith('Large'):
            formats[n]=(640,4)
    if qualite=='ardoises':
        if not noms or any(not n.startswith('Sphere') for n in noms):
            raise ValueError('Sélectionner les panoramas à recalculer')
        # Davantage de pixels par rangée de tuiles en vue rasante.
        bpy.context.scene.cycles.pixel_filter_type='BLACKMAN_HARRIS'
        bpy.context.scene.cycles.filter_width=1.8
        formats={n:(3072,8) for n in noms}
    elif qualite=='sphere':
        formats={n:(2048,8) for n in noms}
    elif qualite=='repere':
        formats={n:(1024,3) for n in noms}
    elif qualite=='detail':
        formats={n:(900,8) for n in noms}
    # La série de comparaison et les six sphères partagent le plafond de 2 048 pixels.
    # Le mode supplémentaire « sphere » permet une épreuve sans ce plafond.
    rendre.rendre(dest.resolve(),1024 if qualite=='sphere' else 512,4,noms,formats)
    for n in noms:
        if CADRES[n][2] is None:
            f=dest/(n+'.json')
            meta=json.loads(f.read_text())
            meta.pop('focale',None)
            meta['panorama']='EQUIRECTANGULAR'
            if qualite=='ardoises':
                meta.update(filtre='BLACKMAN_HARRIS',largeur_filtre=1.8)
            f.write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':
    scene,dest,qualite,*noms=sys.argv[sys.argv.index('--')+1:]
    calculer(Path(scene),Path(dest),qualite,noms)
