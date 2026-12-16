"""Enrichir la scène 00 et ajouter la visite 28. Aucune écriture dans un master antérieur."""
from vestibule import *
def installer():
    s=ouvrir()
    assert len(bpy.data.scenes)==31
    portes=[q for q in bpy.data.scenes if nporte in q.objects]
    with bpy.data.libraries.load(str(out/libre),link=False) as (src,dst):
        dst.scenes=[nom]
    v=dst.scenes[0];v.use_fake_user=True
    # Isoler la branche du vantail pour garder sa position en scène 23.
    def doubler(c,k):
        a=c.children[k];b=a.copy()
        c.children.unlink(a);c.children.link(b)
        b.name='TC • '+k[5:]
        return b
    c=doubler(s.collection,'MV • Liaisons de la Merveille')
    d=doubler(c,'MV • 05 • Huisseries et balisage')
    d.objects.unlink(d.objects[nporte])
    d.objects.link(v.objects[nouveau])
    for coll in v.collection.children:
        if coll.name.startswith(('TC • Notre-Dame des Trente','TC • 08 •')):s.collection.children.link(coll)
    assert nporte not in s.objects and nouveau in s.objects
    assert all(nporte in q.objects for q in portes if q!=s)
    bpy.context.window.scene=v
    v.frame_set(1);bpy.context.view_layer.update()
    for scr in bpy.data.screens:
        for area in scr.areas:
            if area.type=='VIEW_3D':
                a=area.spaces.active;a.camera=v.camera;a.clip_start=.014;a.clip_end=2200
                a.overlay.show_overlays=False;a.region_3d.view_perspective='CAMERA'
                a.shading.color_type='MATERIAL';a.shading.show_cavity=True
    assert len(bpy.data.scenes)==32
    for lib in list(bpy.data.libraries):
        if not lib.users_id:bpy.data.libraries.remove(lib)
    assert all(lib.filepath.startswith("//") for lib in bpy.data.libraries)
    print('Liens',[(l.filepath,l.parent and l.parent.name) for l in bpy.data.libraries])
    print('Scènes',len(bpy.data.scenes),len(s.objects),len(v.objects))
    bpy.ops.wm.save_as_mainfile(filepath=str(out/master),compress=True,relative_remap=False)
if __name__=='__main__':installer()
