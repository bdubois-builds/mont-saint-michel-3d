"""Épreuves comparables avec Blender 4.5 LTS et Cycles sur CPU. Aucune écriture dans le .blend."""
import sys, time, json, os
from pathlib import Path
import bpy

VUES = {
    "F01":(1600,1068), "F02":(1064,1600), "F04":(1600,1064),
    "F05":(1200,1600), "F06":(680,1024), "F07":(900,1600),
    "F08":(1240,1600), "F09":(1041,1600), "Passerelle":(1067,1600),
    "Machicoulis":(1200,1600), "Portail":(1087,1600), "Gaultier":(1064,1600),
    "Nef":(1080,1920), "Sanctuaire":(1600,2400)
}
CAMERAS = {
    "Mont":"00  Le Mont","Rue":"03  Grande Rue","Roy":"02  Porte du Roy",
    "Ouest":"Flanc occidental","Jardins":"09  Jardins du Mont","Ronde":"05  Chemin de ronde",
    "Cloitre":"14  Cloître de la Merveille","Refectoire":"04 • Le réfectoire",
    "Arrivee":"17  Arrivée par la baie", "Nord":"Le nord à pleine mer",
    "Poste":"Les pavés de la Poste","Gabriel":"La tour Gabriel","SaintPierre":"04  Saint-Pierre",
    "Auberge":"Auberge Saint-Pierre • entrée", "Fournil":"Le Fournil du Mont • 1",
    "Gres":"Grès de la baie • entrée","Marine":"Le Cabinet de marine • 1",
    "Marees":"L’Atelier des Marées • 1","Venelles":"Maison des venelles • entrée",
    "Aubert":"Le rocher de Saint-Aubert","Chevet":"19  Le chevet",
    "Machicoulis":"Vue • Mâchicoulis", "Terrasse":"07  Terrasse de l’Ouest",
    "Bourg":"11  Le bourg","Parvis":"Le parvis de l’abbaye"
}

# Point de vue · coordonnées dans la base de l'abbaye, azimut, élévation, focale.
MERVEILLE={
    'Cloitre':(-10.84,-10.33,1.72,51.78,1.40,26.53),
    'Galerie':(-10.35,-4.,1.76,127.3,.55,24),
    'Refectoire':(17.12,-.10,1.50,31.1,4.,24.),
}
TOUR={
    'Terrasses':((144.8,13.55,20.3),(133.7,11.6,26.95),37),
    'Tourelle':((-16.335,-30.775,82),(-2.265,-9.513,97),30),
    'Corniche':((-19.951,-32.756,99),(-2.472,-12.669,96.8),36),
    'Croisee':((-18.777,-29.347,84),(-1.805,-7.325,103),38),
    'Sud':((23,-534,8.6),(0,0,72),53),
    'Survol':((155,-422,175),(0,0,60),42),
    'Versant':((95,345,75),(0,0,66),36),
}
from math import cos, sin, radians, tan
for i in range(16):
    a=radians(i*22.5)
    TOUR['Orbite%03d'%int(i*22.5+.5)]=((150*sin(a),150*cos(a),98+150*tan(radians(12))),(0,0,98),45)
TOUR['Toits']=((-64.,-71.,166.),(-5,0,92),45)
TOUR['ChevetEst']=((111.,22.,108.),(8,5,96),67)
QUARTIERS={
    'rue': 't083 t090 t093 t095 t096 t098 t106 t120 t128 t134',
    'revue': 'r042a r039ra r089a r011ha r041b',
    'maisons':'terr-sud cb-ruelle',
    'abbaye':'pl i6 e3',
    'entree':'c_pont',
    'avancee':'t079f',
    'fanils':'f03-cour-vers-logis f04-entree-passage f06-cour-interieure',
    'poulain':'p2 c2',
    'remparts':'t143 t158 t169',
    'venelles':'e1',
    'ouest':'o05-pied-tour',
    'interieurs-a':'c1 b1',
    'interieurs-b':'logis-1 atelier-1',
    'interieurs-existants':'auberge-1 gres-1 venelles-1 fournil-1 marees-1 marine-1',
}
def quartiers():
    res={}
    racine=Path(__file__).resolve().parents[1]/'Construction'/'Rue'
    for zone,cles in QUARTIERS.items():
        fichier=racine/'vues_panoramax.json' if zone=='rue' else racine/'zones'/zone/('vues-'+zone+'.json')
        vs={v['key']:v for v in json.loads(fichier.read_text())}
        for cle in cles.split():
            res[zone+'-'+cle]=vs[cle]
    return res
RUES=quartiers()
VUES.update(Cloitre=(1280,880),Galerie=(1280,851),Refectoire=(1280,851),
            Tourelle=(648,900),Corniche=(1280,720),Croisee=(600,900),
            Sud=(1280,853),Survol=(16,9),Versant=(16,9))
VUES.update({nom:(4,3) for nom in RUES})
for nom in TOUR:
    VUES.setdefault(nom,(16,9))

poses={
1:((21.89,2.29,1.397),(45,6.97,3.806),18.7,.076),
2:((28.69,3.77,1.38),(17.18,3.45,2.98),24,.066),
4:((38.32,5.03,3.63),(36.27,3.47,4.67),51,.0),
5:((8.25,-3.35,1.363),(14.85,4.58,2.74),24,.026),
6:((8.53,-.76,1.57),(3.75,-4.48,1.202),29,.002),
7:((6.346,3.912,1.32),(5.50,2.50,6.146),45,-.304),
8:((4.64,-5.96,1.54),(9.51,-10.18,2.41),21,.06),
9:((10.27,9.45,1.10),(8.77,11.59,1.62),44,.0)
}

def cadrer(s):
    """Ajouter les rapprochements photo sans changer les caméras ni la chronologie existantes."""
    from math import pi, radians, sin, cos, tan
    from mathutils import Vector
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Construction'))
    from espace import ANG, W, nef, abbaye
    from crypte_lien import c, h as hotes
    from degre_nav import world
    col='Révision • photographies'
    galerie=s.collection.children.get(col)
    if galerie is None:
        galerie=bpy.data.collections.new(col)
        s.collection.children.link(galerie)
        galerie.color_tag='COLOR_04'
    axes={
        'Nef': (-33.6,0,1.65,0,29.78,27.91,-.0769),
        'Sanctuaire': (-2.1,0,2.06,0,35.97,17.3,-.0087),
        'Portail': (-56.4,W-.17,1.66,.2,25.5,26.,0.),
    }
    for nom,(w,h) in VUES.items():
        if 'Photo • '+nom in galerie.objects:
            continue
        ref=s.objects.get(CAMERAS.get(nom,'Vue • '+nom))
        if nom in MERVEILLE or nom in TOUR or nom in RUES:
            ref=s.objects['Vue • Portail']
        if ref is None:
            ref=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(nom+' •'))
        cam=ref.copy()
        cam.data=ref.data.copy()
        cam.animation_data_clear()
        cam.data.animation_data_clear()
        cam.name='Photo • '+nom
        cam.data.name=cam.name
        cam['format_photo']=[w,h]
        cam['portrait']=w<h
        galerie.objects.link(cam)
        if nom in axes:
            x,y,z,az,el,lens,shift=axes[nom]
            cam.location=nef(x,y,z)
            cam.rotation_euler=(pi/2+radians(el),0,ANG+radians(az)-pi/2)
            cam.data.lens=lens
            cam.data.shift_y=shift
        if nom.startswith('F'):
            n=int(nom[1:])
            transfo=hotes if n<=4 else c
            loc,tgt,lens,shift=poses[n]
            cam.location=transfo(*loc)
            cam.rotation_euler=(Vector(transfo(*tgt))-cam.location).to_track_quat('-Z','Y').to_euler()
            cam.data.lens=lens
            cam.data.shift_y=shift
        if nom in MERVEILLE:
            x,y,z,az,el,lens=MERVEILLE[nom]
            cam.location=abbaye(x,y,z)
            cam.rotation_euler=(pi/2+radians(el),0,ANG-.162+radians(az)-pi/2)
            cam.data.lens=lens
            cam.data.shift_y=0
            cam['exposition']=.48
        if nom in TOUR:
            loc,tgt,lens=TOUR[nom]
            cam.location=loc
            cam.rotation_euler=(Vector(tgt)-cam.location).to_track_quat('-Z','Y').to_euler()
            cam.data.lens=lens
            cam.data.shift_y=0
            cam['exposition']=.08
        if nom in RUES:
            v=RUES[nom]
            cam.location=(v['x'],v['y'],v['z']+v.get('h',1.55))
            az=radians(v['az'])
            el=radians(v.get('pitch',-6.))
            cam.rotation_euler=Vector((sin(az)*cos(el),cos(az)*cos(el),sin(el))).to_track_quat('-Z','Y').to_euler()
            cam.data.sensor_fit='HORIZONTAL'
            cam.data.clip_start=.065
            cam.data.shift_y=0
            cam['exposition']=v.get('expo',.35)
            if v.get('fish'):
                cam.data.type='PANO'
                cam.data.panorama_type='FISHEYE_EQUISOLID'
                cam.data.fisheye_lens=v['fish']
                cam.data.fisheye_fov=pi
            else:
                cam.data.lens=18./tan(radians(v.get('fov',92.))/2.)
        if nom=='Passerelle':
            cam.location=world((12.75,-21.99),78.23)
            but=Vector(world((32.30,-20.65),79.2))
            cam.rotation_euler=(but-cam.location).to_track_quat('-Z','Y').to_euler()
            cam.data.lens=32.
            cam.data.shift_y=0.
    bpy.context.view_layer.update()


def rendre(dest, taille, samples, noms, formats=None):
    s=bpy.context.scene
    s.frame_set(398)
    for marqueur in s.timeline_markers:
        if marqueur.camera:
            marqueur.camera=None
    s.animation_data_clear()
    cadrer(s)
    # Figer les objets animés (notamment les bannières) sur la même image.
    # Ne pas reconstruire l'accélérateur de rayons pour le vent dans les neuf
    # groupes de végétation. L'instant 398 reste identique sur toutes les vues.
    for arbre in bpy.data.node_groups:
        if arbre.bl_idname!='GeometryNodeTree' or not arbre.name.startswith('Plantations •'):
            continue
        for n in list(arbre.nodes):
            if n.type!='INPUT_SCENE_TIME':
                continue
            for prise in n.outputs:
                if not prise.is_linked:
                    continue
                v=arbre.nodes.new('ShaderNodeValue')
                t=s.frame_current_final
                v.outputs[0].default_value=t*s.render.fps_base/s.render.fps if prise.name=='Seconds' else t
                for lien in list(prise.links):
                    arbre.links.new(v.outputs[0],lien.to_socket)
            arbre.nodes.remove(n)
    for ob in s.objects:
        if ob.animation_data:
            ob.animation_data_clear()
    for key in bpy.data.shape_keys:
        if key.animation_data:
            key.animation_data_clear()
    for m in bpy.data.materials:
        if m.node_tree and m.node_tree.animation_data:
            m.node_tree.animation_data_clear()
    bpy.context.view_layer.update()
    s.render.engine='CYCLES'
    s.render.threads_mode='FIXED'
    s.render.threads=4
    s.render.use_persistent_data=True
    s.render.use_motion_blur=False
    s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.image_settings.color_depth='8'
    c=s.cycles
    c.device='CPU'
    if taille<=512:
        s.render.use_simplify=True
        s.render.simplify_subdivision_render=6
        c.texture_limit_render='2048'
    c.denoiser='OPENIMAGEDENOISE'
    c.denoising_use_gpu=False
    c.use_denoising=True
    c.use_adaptive_sampling=False
    c.samples=samples
    c.use_animated_seed=False
    c.seed=0
    c.max_bounces=6
    c.diffuse_bounces=3
    c.glossy_bounces=3
    c.transparent_max_bounces=10
    c.transmission_bounces=6
    c.sample_clamp_indirect=7
    dest.mkdir(exist_ok=True,parents=True)
    # Changer seulement la pose d'une caméra de rendu limite les reconstructions de la scène.
    optique=bpy.data.cameras.new('Épreuve temporaire')
    oeil=bpy.data.objects.new('Épreuve temporaire',optique)
    s.collection.objects.link(oeil)
    s.camera=oeil
    for nom in noms:
        t=time.time()
        if os.getenv('REPRISE') and (dest/(nom+'.json')).is_file() and (dest/(nom+'.png')).is_file():
            continue
        cam=s.objects.get('Photo • '+nom) or s.objects.get(CAMERAS.get(nom,'Vue • '+nom))
        if cam is None:
            cam=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(nom+' •'))
        oeil.matrix_world=cam.matrix_world
        for prop in ('type','sensor_fit','sensor_width','sensor_height','clip_start','clip_end','lens',
                     'shift_x','shift_y','panorama_type','fisheye_lens','fisheye_fov'):
            setattr(optique,prop,getattr(cam.data,prop))
        s.view_settings.exposure=cam.get('exposition',.1)
        x,y=VUES.get(nom,(16,10))
        rapide=taille<=512 and (nom.startswith('Orbite') or nom in RUES and nom not in ('rue-t095','rue-t096','revue-r089a','maisons-terr-sud'))
        px=min(taille,352) if rapide else taille
        c.samples=min(samples,3) if rapide else samples
        if formats and nom in formats:
            px,c.samples=formats[nom]
        s.render.resolution_x=round(px*x/max(x,y))
        s.render.resolution_y=round(px*y/max(x,y))
        bpy.context.view_layer.update()
        s.render.filepath=str(dest/(nom+'.png'))
        bpy.ops.render.render(write_still=True)
        assert s.camera==oeil,nom
        meta=dict(camera=cam.name,position=list(cam.matrix_world.translation),
                  rotation=list(cam.matrix_world.to_quaternion()),projection=cam.data.type,
                  focale=cam.data.fisheye_lens if cam.data.type=='PANO' else cam.data.lens,
                  decalage=[cam.data.shift_x,cam.data.shift_y],exposition=s.view_settings.exposure,
                  taille=[s.render.resolution_x,s.render.resolution_y],echantillons=c.samples)
        (dest/(nom+'.json')).write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
        print('VUE',nom,round(time.time()-t,1),flush=True)

if __name__=='__main__':
    fichier,dossier,taille,samples,*vues=sys.argv[sys.argv.index('--')+1:]
    bpy.ops.wm.open_mainfile(filepath=str(Path(fichier).resolve()),use_scripts=False,load_ui=False)
    rendre(Path(dossier).resolve(),int(taille),int(samples),vues or [*VUES,'Gardes','Maquettes','F03','Aubert','Jardins'])
