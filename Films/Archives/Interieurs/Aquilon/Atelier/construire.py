"""Générateur de la salle et de ses raccords. Blender 4.5 LTS et Shapely 2.1."""
import sys,bpy
from pathlib import Path
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'Atelier'))
from escaliers import *
import matieres,parcours
NOM='18 • Aquilon • Vues'
VUES=[
 ('Les deux nefs',(13.916,-2.342,3.672),(6.227,.057,1.897),18.12,.039),
 ('À la montée',(4.518,1.319,1.458),(11.678,-.829,2.245),20.7,.106),
 ('Les degrés et la rampe',(5.198,-1.075,1.336),(12.33,-1.089,2.289),20.8,.103),
 ('Sous les doubleaux',(1.473,.511,1.475),(8.2,.586,2.309),18.35,.073),
 ('Volutes et tailloirs',(9.027,-1.167,1.912),(7.15,.103,2.614),47.5,.048),
 ('Les jours du nord',(8.575,-2.692,1.57),(6.549,2.38,2.323),20.55,.087),
 ('Porte occidentale',(6.878,-1.263,1.619),(.749,-1.147,1.237),20.65,.043),
 ('Du seuil bas à la salle',(-.986,-1.674,-.096),(4.159,-1.013,1.722),17.85,.036),
 ('À la grille rabattue',(22.921,-2.039,H+1.485),(18.168,-2.106,H-1.291),19.,.084),
 ('Le repos sous la voûte',(16.593,-2.051,4.866),(11.013,-1.566,2.527),17.35,-.014),
 ('Au niveau des dalles',(12.965,1.169,1.346),(4.717,.904,1.948),21.55,.117),
 ('Les reins de la voûte',(5.261,-2.185,1.218),(7.827,.362,4.218),17.1,.058),
 ('Le grand jour depuis les marches',(11.138,-2.157,1.987),(6.651,.604,2.146),17.05,.091)]
def collection(n,parent):
    col=bpy.data.collections.new(n);parent.children.link(col);return col
def obj(n,data,col,parent):
    o=bpy.data.objects.new(n,data);col.objects.link(o);o.parent=parent;return o
def eclairer(s,r,c):
    def jour(n,a,q,w,l,h=0,couleur=(1.,.727,.449)):
        m=bpy.data.lights.new('AQ • '+n,'AREA');m.energy=w;m.color=couleur;m.size=l
        if h:m.shape='RECTANGLE';m.size_y=h
        else:m.shape='DISK'
        o=obj(m.name,m,c,r);o.location=a;o.rotation_euler=(V(q)-V(a)).to_track_quat('-Z','Y').to_euler()
        o.visible_camera=o.visible_glossy=o.visible_transmission=False
    for x,y,z,w,u,v in [(9.46,4.113,2.797,1235,1.512,1.512),(5.408,4.359,1.966,355,.52,1.227),(2.91,4.282,1.504,142,.42,1.097)]:
        jour('Jour de la baie %.2f'%x,(x,y,z),(x-.67,-1.,1.079),w,u,v,(.788,.877,1.))
    jour('Lumière haute du nord',(9.31,2.899,3.219),(7.99,-.64,2.397),441,2.19,1.75,(.846,.912,1.))
    jour('Retour sur les deux nefs',(5.264,1.831,1.497),(6.926,.432,4.497),138,2.643,0,(1.,.862,.716))
    jour('Retour sur la travée quatre',(12.15,1.685,2.912),(12.83,-1.508,2.38),148,2.173,0,(.94,.953,1.))
    jour('Retour au pied des marches',(1.9,.68,2.57),(2.461,-1.6,.65),76,1.945)
    jour('Sous le jour ouest',(3.92,2.897,.168),(3.2,3.168,1.538),36,.132,0,(1.,.435,.156))
    jour('Veille à l’est',(14.001,2.91,.168),(15.409,3.091,2.091),25,.171,0,(1.,.458,.179))
    jour('Porte basse',(1.361,-1.066,.42),(-.337,-1.919,-.808),23,.394)
    jour('Lanterne basse',(.707,-.929,-.724),(.762,-2.033,-1.153),8,.106,0,(1.,.455,.161))
    jour('Galerie • nord',(-3.241,1.983,.844),(-2.766,-2.757,-.63),48,1.041)
    jour('Galerie • retour',(-3.689,-3.576,.883),(-2.179,-1.72,.126),16,.679)
    jour('Reflet du seuil',(-1.136,-2.041,.426),(-2.855,-1.942,-.879),43,.682)
    jour('Basse galerie • fin du parcours',(-4.163,2.052,-1.346),(-4.142,3.275,.385),82,.347,0,(1.,.593,.302))
    jour('Retour du couloir',(-2.823,.147,.846),(-3.717,2.244,-1.165),36,1.03)
    jour('Palier du degré',(15.88,-1.52,4.682),(13.688,-2.56,2.345),39,.738)
    jour('Marche éclairée',(18.574,-1.629,4.653),(18.441,-2.316,4.163),7,.129,0,(1,.444,.171))
def construire(dest,pm):
    bpy.ops.wm.open_mainfile(filepath=str(pm),load_ui=False,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    s=bpy.data.scenes['Le Promenoir des moines'];bpy.context.window.scene=s
    for autre in list(bpy.data.scenes):
        if autre!=s:bpy.data.scenes.remove(autre)
    s.name=NOM;s.use_fake_user=True;s.timeline_markers.clear()
    enlever_condamnation()
    racine=collection('Salle de l’Aquilon',s.collection)
    rep=obj('AQ • Repère du dallage',None,racine,None)
    rep.matrix_world=s.objects['Promenoir • repère de la Merveille'].matrix_world.copy()
    rep.location.z-=H
    rep['Source']='Gout XV, XVI, XVIII et fig. 433. Corroyer 31 et 54. POP et photos 01–05.'
    rep['Niveau indicatif']=70.35-H
    b=Corps()
    for fn in (supports,voutes,murs,dallage,mobilier,monter):
        fn(b);print(fn.__name__,sum(p.nb for p,_,_ in b.liste),flush=True)
    mats=matieres.fabriquer()
    cls={g:collection('AQ %02d • '%(i+1)+g,racine) for i,g in enumerate((F,S,A,G,E,J,B,T,O))}
    for p,g,bev in b.liste:
        o=p.finir(cls[g],mats,rep,bev,2)
        if o and ('Fût monolithe' in o.name or 'Corbeille à volutes' in o.name):o.data.set_sharp_from_angle(angle=.571)
    eclairer(s,rep,collection('AQ • Jour et lumière de visite',s.collection))
    cams=collection('AQ • Cadrages',s.collection)
    for i,(titre,a,v,l,dy) in enumerate(VUES,1):
        m=bpy.data.cameras.new('AQ %02d • '%i+titre);m.lens=l;m.sensor_width=36;m.shift_y=dy;m.clip_start=.023;m.clip_end=440
        o=obj(m.name,m,cams,rep);o.location=a;o.rotation_euler=(V(v)-V(a)).to_track_quat('-Z','Y').to_euler()
        if i==1:s.camera=o
    s['Interprétation']='Aquilon dans son état de visite. Écart des sols déduit de la fig. 31. Géométrie des marches restituée. Galerie 7 limitée, hypothèse historique.'
    s.render.filepath='//Rendus/Aquilon-';s.render.fps=24;s.render.fps_base=1
    s.cycles.diffuse_bounces=6;s.cycles.max_bounces=12;s.cycles.caustics_reflective=False;s.cycles.caustics_refractive=False
    s.cycles.denoising_use_gpu=False
    bpy.context.view_layer.update()
    parcours.creer(s,rep)
    bpy.context.window.scene=s
    for e in bpy.data.screens:
        for a in e.areas:
            if a.type!='VIEW_3D':continue
            v=a.spaces.active;v.camera=s.camera;v.clip_start=.019;v.clip_end=16000
            v.region_3d.view_location=rep.matrix_world@V((8.,0,2.62));v.region_3d.view_distance=8
            v.region_3d.view_perspective='CAMERA';v.overlay.show_overlays=False
            v.shading.color_type='MATERIAL';v.shading.show_cavity=True;v.shading.cavity_type='WORLD'
    bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    print(len(s.objects),sum(l[0].nb for l in b.liste),sum(len(o.data.polygons) for o in s.objects if o.type=='MESH'))
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    print(dest,dest.stat().st_size)
if __name__=='__main__':
    construire(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else base/'Aquilon-et-Promenoir.blend',Path(sys.argv[2]).resolve() if len(sys.argv)>2 else base.parent/'Promenoir/Promenoir-des-moines.blend')

