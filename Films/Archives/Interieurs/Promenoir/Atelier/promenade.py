"""Trois mouvements pour un essai de 15 secondes dans la salle."""
import bpy,math
from mathutils import Vector as V
from pathlib import Path
FICHIER=Path(__file__).resolve().parent.parent/'Promenoir-des-moines.blend'
PLANS=[(1,144,'01 • La nef du nord',17.74),
       (145,240,'02 • La corbeille',50.4),
       (241,360,'03 • Des ocres à la lumière',18.85)]

def pose(i):
    j=next(k for k,(a,b,_,_) in enumerate(PLANS) if a<=i<=b)
    a,b,_,_=PLANS[j]
    u=(i-a)/(b-a)
    t=u-.42*math.sin(2*math.pi*u)/(2*math.pi)
    if j==0:
        p=(2.335+1.932*t,1.927-.184*t,1.314+.137*t)
        q=(11.284+.386*t,-1.15-.192*t,2.296+.497*t)
    elif j==1:
        angle=.684+.326*t
        d=2.327-.206*t
        p=(11.70+d*math.cos(angle),d*math.sin(angle),1.512+.274*t)
        q=(11.698,-.017,2.202+.279*t)
    else:
        p=(25.954-2.849*t,1.932-.924*t,1.468+.095*t)
        q=(15.32-.528*t,-.383-.453*t,2.28-.185*t)
    return V(p),(V(q)-V(p)).to_track_quat('-Z','Y'),(V(q)-V(p)).length-.334

def lignes(o):
    action=o.animation_data
    for fc in action.action.layers[0].strips[0].channelbag(action.action_slot).fcurves:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
        fc.update()

def installer(sc):
    s=sc.copy();s.use_fake_user=True
    s.name='Promenoir • Parcours 15 s'
    col=bpy.data.collections.new('11 • Trois mouvements de caméra')
    s.collection.children.link(col)
    racine=s.objects['Promenoir • repère de la Merveille']
    s.frame_start=1;s.frame_end=360
    r=s.render;r.resolution_x=2560;r.resolution_y=1072;r.fps=24;r.fps_base=1.
    r.use_motion_blur=True;r.motion_blur_shutter=.418;r.motion_blur_position='CENTER'
    r.use_persistent_data=True;r.filepath='//Photogrammes/Promenoir-'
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
