"""Montage d'une visite autonome depuis une copie en mémoire. Les scènes 00, 27 et 28 restent intactes sur disque."""
from outils import *
import sys
from mathutils import Vector,Matrix
sys.path.insert(0,str(TC/'Atelier'))
from repere import fixe
sortie=D/'Traversee.blend'
def construire():
    bpy.ops.wm.open_mainfile(filepath=str(TC/'Mont-Saint-Michel-Trente-Cierges.blend'),load_ui=False,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    s=next(q for q in bpy.data.scenes if q.name.startswith('00 •'))
    v=next(q for q in bpy.data.scenes if q.name.startswith('28 •'))
    orig=v.camera
    rep=orig.parent
    v.name='PM-TC • Du promenoir aux Trente-Cierges'
    v['Version']='Étude en double du raccord. Les salles et leurs niveaux restent dans le repère du master.'
    v['Mesures']='Les plans, les huit sections et les essais de dégagement accompagnent la visite.'
    lot=bpy.data.collections.new('PM • Dernières travées et porte')
    v.collection.children.link(lot)
    mats={}
    for k,(nom,xyz,tri) in objets.items():
        if nom.startswith(('AQ •','CR •','NS •','TC •','Terrasse','Parapets','Parvis','Merveille ouest','MV • Vestibule','MV • Deux volées','MV • Berceau rampant')):continue
        o=s.objects[nom]
        u=o.copy();u.data=o.data.copy();u.parent=None;u.matrix_world=fixe(o)
        u.name='PM • '+nom
        for j,m in enumerate(o.data.materials):
            if not m:continue
            if m not in mats:mats[m]=m.copy()
            u.data.materials[j]=mats[m]
        lot.objects.link(u)
    print('Promenoir',len(lot.objects),'objets')
    def area(n,p,q,flux,col,w,h):
        a=bpy.data.lights.new('PM • '+n,'AREA')
        o=bpy.data.objects.new(a.name,a);lot.objects.link(o);o.parent=rep
        o.location=p;o.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()
        a.shape='RECTANGLE';a.energy=flux;a.color=col;a.size=w;a.size_y=h
        o.visible_camera=False;o.visible_transmission=False
    area('Jour de la travée',(-13.52,3.722,2.64),(-15.87,.284,.14),250,(.838,.89,1.),1.246,2.145)
    area('Retour sud',(-11.64,-1.329,1.556),(-10.3,1.33,2.6),67,(1,.79,.54),2.,1.59)
    area('Jour ouest',(-17.85,2.67,2.032),(-11.55,.8,1.15),105,(1.,.878,.689),1.2,1.65)
    area('Voûte du passage',(-7.654,2.81,2.972),(-5.457,1.24,.987),47,(1.,.816,.608),1.25,1.05)
    area('Rebond du dallage',(-6.516,1.833,.36),(-8.658,2.388,2.405),25,(1.,.761,.538),.884,.8)
    c=orig.copy();c.data=orig.data.copy();c.animation_data_clear();c.data.animation_data_clear()
    c.name='PM-TC • Raccord animé • 42 s'
    lot.objects.link(c);v.camera=c;v.timeline_markers.clear()
    orig.name='TC • Caméra d’origine • 32 s'
    v.frame_start=1;v.frame_end=1008;v.render.fps=24
    for i,row in enumerate(lire(D/'Camera.csv'),1):
        p=[float(row[k]) for k in ['X','Y','Z']]
        dr=Vector([float(row[k]) for k in ['Dx','Dy','Dz']])
        c.location=p;c.rotation_euler=dr.to_track_quat('-Z','Y').to_euler()
        for path in ('location','rotation_euler'):c.keyframe_insert(data_path=path,frame=i)
        c.data.lens=float(row['Focale_mm'])
        if i in [1,1008] or 145<=i<=241:c.data.keyframe_insert(data_path='lens',frame=i)
    for owner in (c,c.data):
        if owner==c:
            for f in owner.animation_data.action.fcurves:
                for k in f.keyframe_points:k.interpolation='LINEAR'
    for i,label in [(1,'Promenoir · scène 27'),(145,'Arc et bifurcation'),(241,'Vestibule · scène 28'),(337,'Vantail'),(446,'Colonne'),(554,'Arc rampant'),(672,'Chapelle'),(731,'Premier banc'),(865,'Doubleau'),(985,'Autel')]:
        v.timeline_markers.new(label,frame=i)
    v.frame_set(1)
    # La salle est publiée seule. L'archive de calcul ne contient aucune scène d'origine.
    bpy.data.libraries.write(str(cache/'branche.blend'),{v},compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(cache/'branche.blend'),load_ui=False,use_scripts=False)
    v=bpy.context.scene
    assert v.name.startswith('PM-TC') and len(bpy.data.scenes)==1
    assert not bpy.data.libraries,[(l.name,l.filepath) for l in bpy.data.libraries]
    assert not [im for im in bpy.data.images if im.source=='FILE' and not im.packed_file and im.filepath]
    for scr in bpy.data.screens:
        for ar in scr.areas:
            if ar.type=='VIEW_3D':
                a=ar.spaces.active;a.camera=v.camera;a.clip_start=.014;a.clip_end=2200
                a.overlay.show_overlays=False;a.region_3d.view_perspective='CAMERA'
                a.shading.color_type='MATERIAL';a.shading.show_cavity=True
    v.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(sortie),compress=True)
def test():
    bpy.ops.wm.open_mainfile(filepath=str(sortie),load_ui=False,use_scripts=False)
    sc=bpy.context.scene;c=sc.camera
    assert sc.frame_end==1008 and len(bpy.data.libraries)==0 and sc.render.fps==24
    assert c.parent.name.startswith('TC • Repère')
    fs=sorted([f for f in c.animation_data.action.fcurves],key=lambda f:(f.data_path,f.array_index))
    assert len(fs)==6
    from mathutils import Euler
    for j,q in enumerate(lire(D/'Camera.csv'),1):
        v=[f.evaluate(j) for f in fs]
        dr=Euler(v[3:]).to_matrix()@Vector((0,0,-1))
        assert np.max(np.abs(np.r_[v[:3],list(dr)]-np.array([float(q[k]) for k in ['X','Y','Z','Dx','Dy','Dz']])))<.00001
        # Blender 4.5 peut ranger la caméra et son optique dans deux emplacements de la même action.
        sc.frame_set(j)
        assert abs(c.data.lens-float(q['Focale_mm']))<.00002,(j,c.data.lens,q['Focale_mm'])
        assert np.max(np.abs(np.array(c.location)-v[:3]))<.00001
    print('Visite autonome vérifiée',len(sc.objects),'objets',j,'poses')
if __name__=='__main__':
    if '--controle' not in sys.argv:construire()
    test()
