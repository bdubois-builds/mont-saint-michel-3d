"""Blender 4.5 LTS -b --factory-startup --python-exit-code 1 -P construire.py"""
from pathlib import Path
import sys,math,os
dossier=Path(__file__).resolve().parent
sys.path.insert(0,str(dossier))
import matieres,chapiteaux,cheminees,galerie,voutes,murs
from metier import *
from murs import eclairage

def pavage(c,mats):
    t=Taille()
    y=Y[0]+.014
    for j in range(39):
        z=y-alea.uniform(.488,.564)
        if z<Y[3]:break
        x=X[7]-.041
        while x<X[0]:
            a=min(X[0]+.043,x+alea.uniform(.707,1.037) if x>X[7] or j%2==0 else x+.397)
            if X[0]-a<.252:a=X[0]+.043
            t.pose(x+.004,a-.004,z+.004,y-.004,-.137,alea.uniform(-.0015,.0012),alea.choice(['sol0','sol1','sol2','sol3','dalle','dalle']))
            x=a
        y=z
    # Complément du dernier lit autour du pied de la tribune.
    while y>-19.23:
        x=X[7]-.036
        z=y-.524
        while x<X[0]:
            a=min(X[0]+.041,x+alea.uniform(.707,1.037))
            if X[0]-a<.22:a=X[0]+.041
            if y>=Y[3] or X[6]<a and x<X[2]:
                t.pose(x+.004,a-.004,z+.004,y-.004,-.137,0.,'dalle')
            x=a
        y=z
    t.pose(X[7]-.04,X[0]+.037,Y[3]-.1,Y[0]+.015,-.20,-.015,'bloc0')
    t.pose(X[6],X[2],-19.30,Y[3]-.095,-.2,-.016,'bloc0')
    t.fin(c,mats,'Pavement • assises de granit',.0048)

def supports(c,eng,l,mats):
    modeles={}
    for j in range(5):
        for i in range(8):
            if j==4 and not 2<=i<=6:continue
            if j==0 and i in (2,6):continue
            p=sommet(i,j)
            libre=(j in [1,2] and 0<i<7) or (j==3 and i in (3,4,5))
            index=(i*2+j+i*j//2)%3 if libre else 3+(i+j)%2
            dest=c if libre else eng
            if index not in modeles:
                o,=chapiteaux.construire(dest,mats,hauteur=4.09,rayon=.365 if libre else .244,variante=index%3)
                modeles[index]=o
            else:
                o=modeles[index].copy();dest.objects.link(o)
            o.name=("Pile libre" if libre else "Support engagé")+f" • rang {j} / axe {i}"
            o.location=p
            o.rotation_euler.z=(i*47+j*22.5)%360*pi/180 if libre else 0
            if not libre:
                for signe in (-1,1):
                    u=V((1,0,0)) if j in (0,3,4) else V((0,1,0))
                    if j==4:u.y=.116
                    k=Taille()
                    k.profil(p+.313*signe*u,[(0,.157),(.24,.157),(.275,.166),(.34,.15),(.38,.118),
                           (.42,.124),(.463,.101),(3.699,.101),(3.722,.119),(3.747,.117),(3.75,.101),
                           (3.933,.159),(3.98,.188),(4.048,.181),(4.06,.192),(4.09,.192)],'colonne')
                    k.fin(eng,mats,f'Colonnette • {j}/{i} '+('a' if signe<0 else 'b'))
    for j,i in enumerate((2,6)):
        for o in cheminees.construire(eng,mats,largeur=3.36,profondeur=1.55,hauteur=7.30,variante=j):
            o.location+=sommet(i,0)

def lumiere(l):
    # Rebond du jour sur les dalles et éclairage d'appoint de la visite
    for i in [1,2,3,4,5,6]:
        for j in [1,2]:
            sens=1 if (j==2 and i%2==0) else -1
            p=sommet(i,j)+V((.76,sens*.768,2.31))
            t=sommet(i,j)+V((.316,sens*.353,3.86))
            ob=eclairage(l,'Accent • chapiteau',p,t,279 if i%2 else 170,(1,.435,.185),.096,mode='SPOT')
            ob.data.spot_size=1.205;ob.data.spot_blend=.84
    for i in (2,6):
        # La lumière des dalles remonte dans les deux foyers éteints.
        eclairage(l,'Rebond • contrecœur',sommet(i,0)+V((-.23,-1.84,.94)),
                  sommet(i,0)+V((0,-.25,1.06)),27,(.959,.903,.81),2.04,1.22)
        for k in [-1,1]:
            p=sommet(i,0)+V((1.48*k,-1.85,3.44))
            t=sommet(i,0)+V((.67*k,-.52,5.255))
            a=eclairage(l,'Accent • culot',p,t,152,(1,.532,.273),.117,mode='SPOT')
            a.data.spot_size=.847;a.data.spot_blend=.96
    # Un rayon incliné dans la grande embrasure, à l’heure du couchant.
    p=V((-27.56,-8.61,4.49))
    a=eclairage(l,'Ouest • soleil de fin de journée',p,(-17.21,-10.494,.008),1160,
              (1,.686,.382),3.04,1.968)
    a.data.spread=math.radians(14)
    for i in (1,3,5):
        for j in (1,2):
            p=(sommet(i,j)+sommet(i+1,j+1))*.5+V((0,0,.35))
            eclairage(l,'Lumière réfléchie • voûte',p,p+V((0,0,1)),61,(1,.791,.577),3.32)
            eclairage(l,'Lumière diffuse • nef',p+V((0,0,5.61)),p,42,(.83,.904,1),3.31)

CADRAGES=[
 ('La cheminée et le grand jour',(-4.104,-6.734,1.283),(-12.87,-2.452,3.703),16.3),
 ('Le grand jour',(-1.4,-8.495,1.45),(-24.65,-8.515,3.04),24.),
 ('Depuis la galerie',(-18.238,-18.458,3.423),(-9.67,-9.631,3.053),16.5),
 ('La hotte orientale',(-12.88,-8.91,1.49),(-8.32,-2.13,3.07),21.),
 ('Les croisées',(-10.091,-10.02,2.49),(-15.26,-6.16,5.889),18.),
 ('Les marches',(-10.29,-12.2,1.56),(-18.785,-17.7,2.19),22.),
 ('Les crochets',(-10.04,-8.04,3.15),(-11.78,-5.68,3.81),53.),
 ('Le mur oriental',(-25.98,-8.74,1.648),(-4.91,-8.22,3.31),21.),
 ('La lancette',(-6.27,-14.133,1.538),(-25.05,-13.796,3.19),22.),
 ('Sur le bas-côté',(-2.39,-4.075,1.495),(-19.78,-4.174,3.743),20.),
 ('Les petits culots',(-10.58,-6.91,3.442),(-7.892,-2.73,4.63),32.),
 ('La galerie oblique',(-20.161,-20.06,3.356),(-9.651,-17.202,2.87),19.),
 ('Les nervures',(-8.962,-9.764,1.387),(-12.419,-6.474,4.519),19.),
]
def installer():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    sc=bpy.context.scene
    sc.name='La Merveille • Salle des Chevaliers'
    sc.unit_settings.system='METRIC'
    allc=bpy.data.collections.new("Salle des Chevaliers")
    sc.collection.children.link(allc)
    def lot(n):
        c=bpy.data.collections.new(n);allc.children.link(c)
        return c
    root=bpy.data.objects.new('Chevaliers • repère de la Merveille',None)
    allc.objects.link(root)
    root.location=(0.,39.98,70.35);root.rotation_euler.z=math.atan(.104)
    root['Source']='Plan et coupe de Corroyer, fig. 16, 59, 63 et 65. Relevé photographique de la Merveille.'
    root['Unité']='mètre'
    root['Sol de la salle']=70.35
    mats=matieres.palette()
    c1,c2,c3,c4,c5,c6,l1,l2,cam=[lot(n) for n in (
        '01 • Dallage','02 • Murs et verrières','03 • Quinze piles libres','04 • Supports engagés et foyers',
        '05 • Voûtes sur croisée d’ogives','06 • Galerie sud et escalier','07 • Jour des verrières',
        '08 • Rebond et accents','09 • Points de vue')]
    pavage(c1,mats);murs.construire(c2,l1,mats)
    supports(c3,c4,l2,mats)
    voutes.construire(c5,mats);galerie.construire(c6,mats);lumiere(l2)
    for i,(titre,p,q,f) in enumerate(CADRAGES):
        nom=f"Ch. {i+1:02d} • "+titre
        opt=bpy.data.cameras.new(nom);opt.clip_start=.03;opt.lens=f
        opt.display_size=.24
        ob=bpy.data.objects.new(nom,opt);cam.objects.link(ob)
        ob.location=p;ob.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler()
        if i==0:sc.camera=ob
    for o in list(allc.all_objects):
        if o!=root:o.parent=root
    assert len(c3.objects)==15
    sc.render.engine='CYCLES'
    sc.cycles.samples=256;sc.cycles.use_denoising=True
    sc.cycles.adaptive_threshold=.012
    sc.cycles.max_bounces=8
    sc.cycles.diffuse_bounces=4
    sc.cycles.sample_clamp_indirect=5
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=-1.49
    sc.render.resolution_x=2400;sc.render.resolution_y=1500
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.filepath='//Images/chevaliers-'
    sc.world=bpy.data.worlds.new('Ciel • baie du Mont')
    sc.world.color=(.13,.166,.23)
    for e in bpy.data.screens:
        for a in e.areas:
            if a.type!='VIEW_3D':continue
            v=a.spaces.active
            v.clip_start=.025;v.clip_end=4000
            v.overlay.show_overlays=False
            v.shading.color_type='MATERIAL'
            v.shading.show_cavity=True
            v.shading.cavity_type='WORLD'
            v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=10
            v.region_3d.view_location=(-12,29,73)
    bpy.context.view_layer.update()
    print(len(sc.objects),"objets",sum(len(o.data.polygons) for o in sc.objects if o.type=='MESH'),"faces",flush=True)
    return sc

if __name__=='__main__':
    sc=installer()
    bpy.ops.wm.save_as_mainfile(filepath=str(dossier.parent/'Salle-des-Chevaliers.blend'),compress=True)
