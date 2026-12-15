"""Trois mouvements pour un essai de 15 secondes dans la salle."""
import bpy,math
from mathutils import Vector as V
from pathlib import Path
FICHIER=Path(__file__).resolve().parent.parent/'Salle-de-la-Roue.blend'
PLANS=[(1,144,'01 • Le long de la fosse',15.28),
       (145,240,'02 • Trois torons',53.5),
       (241,360,'03 • Au revers du treuil',15.77)]

def pose(i):
    j=next(k for k,(a,b,_,_) in enumerate(PLANS) if a<=i<=b)
    a,b,_,_=PLANS[j]
    u=(i-a)/(b-a)
    t=u-.42*math.sin(2*math.pi*u)/(2*math.pi)
    if j==0:
        p=(-.76+.163*t,2.662+1.588*t,1.297+.309*t)
        q=(.968-.226*t,6.642+.57*t,2.029+.482*t)
    elif j==1:
        p=(-.839+.41*t,5.516+.247*t,2.264-.373*t)
        q=(-.294+.207*t,7.91,2.097+.04*t)
    else:
        p=(5.72-.358*t,7.122+1.365*t,1.446+.185*t)
        q=(1.223,8.373-.687*t,1.94+.304*t)
    return V(p),(V(q)-V(p)).to_track_quat('-Z','Y'),(V(q)-V(p)).length-.25

def lignes(o):
    action=o.animation_data
    for fc in action.action.layers[0].strips[0].channelbag(action.action_slot).fcurves:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
        fc.update()

def installer(sc):
    s=sc.copy();s.use_fake_user=True
    s.name='Roue • Parcours 15 s'
    col=bpy.data.collections.new('10 • Trois mouvements de caméra')
    s.collection.children.link(col)
    racine=s.objects['Roue • axe du poulain']
    s.frame_start=1;s.frame_end=360
    r=s.render;r.resolution_x=2560;r.resolution_y=1072;r.fps=24;r.fps_base=1.
    r.use_motion_blur=True;r.motion_blur_shutter=.418;r.motion_blur_position='CENTER'
    r.use_persistent_data=True;r.filepath='//Photogrammes/Roue-'
    r.image_settings.color_mode='RGB';r.image_settings.color_depth='16'
    cy=s.cycles;cy.samples=96;cy.adaptive_threshold=.014;cy.adaptive_min_samples=12
    cy.use_animated_seed=False;cy.caustics_refractive=False;cy.caustics_reflective=False
    for j,(a,b,nom,focale) in enumerate(PLANS):
        d=bpy.data.cameras.new(nom);d.lens=focale;d.clip_start=.026;d.display_size=.14
        o=bpy.data.objects.new(nom,d);col.objects.link(o)
        o.parent=racine;o.rotation_mode='QUATERNION'
        if j==0:s.camera=o
        if j==1:d.dof.use_dof=True;d.dof.aperture_fstop=8.
        s.timeline_markers.new(nom,frame=a).camera=o
        prev=None
        for i in range(a,b+1):
            p,q,f=pose(i)
            if prev:q.make_compatible(prev)
            prev=q.copy()
            o.location=p;o.rotation_quaternion=q
            o.keyframe_insert(data_path='location',frame=i)
            o.keyframe_insert(data_path='rotation_quaternion',frame=i)
            if j==1:
                d.dof.focus_distance=f;d.keyframe_insert(data_path='dof.focus_distance',frame=i)
        lignes(o)
        if j==1:lignes(d)
    s.frame_set(1);sc.frame_set(1)
    bpy.context.window.scene=sc
    bpy.context.view_layer.update()
    return s

if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=str(FICHIER),use_scripts=False,load_ui=True)
    bpy.context.preferences.filepaths.save_version=0
    assert len(bpy.data.scenes)==1
    installer(bpy.context.scene)
    bpy.ops.wm.save_as_mainfile(filepath=str(FICHIER),compress=True)
