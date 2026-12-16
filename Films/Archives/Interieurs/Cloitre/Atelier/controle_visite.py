"""Lecture isolée de la visite complète, comparaison des F-Curves puis des dégagements."""
from pathlib import Path
import bpy,sys,numpy as np
from controle import cadre,parcours,N
f,csv=map(Path,sys.argv[1:3])
bpy.ops.wm.open_mainfile(filepath=str(f.resolve()),load_ui=True,use_scripts=False)
s,=list(bpy.data.scenes)
assert not bpy.data.libraries and not any(q.is_missing for q in bpy.data.user_map())
assert s.camera and s.camera in list(s.objects) and s.frame_start==1 and s.frame_end==N+10704
absents=[im.name for im in bpy.data.images if im.source in ('FILE','TILED','SEQUENCE','MOVIE') and not im.packed_file]
print('Bibliothèques liées',len(bpy.data.libraries),'Images externes',absents)
assert not absents
xy=cadre(s)
test=np.loadtxt(csv,delimiter=',',skiprows=1)[:,1:]
erreur=np.max(np.abs(xy-test))
print('Écart absolu maximal avec les poses du master (m ou rad)',erreur)
assert erreur<=.00000051
print('Soleils',[(o.name,o.data.energy) for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN' and not o.hide_render])
soleils=[o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN' and not o.hide_render]
assert len(soleils)==1
print('Scène',s.name,'Objets',len(s.objects))
print('Rendu',s.render.engine,s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.render.fps,s.render.image_settings.file_format,s.render.image_settings.color_depth,s.cycles.samples,s.cycles.use_adaptive_sampling,s.render.use_motion_blur)
print("Marqueurs",[(q.name,q.frame) for q in s.timeline_markers if q.frame<=N+1])
from controle import fixe
import mathutils
inv=fixe(s.objects['HT • Repère des Hôtes']).inverted()
bpy.context.window.scene=s;s.frame_set(1);bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
fonds=[]
for o in s.objects:
    if o.type!='MESH':continue
    for ma in o.material_slots:
        m=ma.material
        if not m or not m.name.startswith('RF • Réfectoire • grisaille'):continue
        spec=next(n for n in m.node_tree.nodes if n.label=='Reflet de la baie')
        lumi=next(n for n in m.node_tree.nodes if n.label=='Grisaille diffusante')
        assert spec.outputs[0].is_linked and lumi.outputs[0].is_linked
        assert abs(spec.inputs['Transmission Weight'].default_value-.315)<.001 and not spec.inputs['Transmission Weight'].is_linked
        print(m.name,'Transmission du reflet',.315,'Diffusion',lumi.inputs['Strength'].default_value)
        fonds.append(m)
assert len(fonds)==4
arbres=[]
for col in s.collection.children:
    if not any(tag in col.name for tag in ('Le double vaisseau','De la table des moines','HT • Des Hôtes','RF • Escalier')):continue
    for ob in col.all_objects:
        if ob.type!='MESH' or ob.hide_render:continue
        mat=inv@fixe(ob)
        if ob.name.startswith('HT • Les trois portes'):
            for slot in (11,12):
                m=ob.data.materials[slot]
                assert m.name.startswith('HT •')
                bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
                tr=bs.inputs['Transmission Weight'].default_value
                print(m.name,'Transmission',round(tr,3))
                assert tr>0 and not bs.inputs['Metallic'].default_value
        if not any(t in ob.name for t in ('trois portes','Descente •','Marches •','éperon','Éperon','Balises','Rampants','Tableaux','Degré oriental','Petites appliques','Dalles blondes','Crochets et feuillages','RF • ')):continue
        me=ob.evaluated_get(deps).data
        arbres.append((ob.name,mathutils.bvhtree.BVHTree.FromPolygons([mat@v.co for v in me.vertices],[p.vertices[:] for p in me.polygons])))
assert len(arbres)>=9
def distance(p,d):
    return min((arbre.ray_cast(p,d)[3] or 1e3,nom) for nom,arbre in arbres)
for x in [20.40,23.11,25.50]:
    vide=min(distance((x+dx,.46,z),(0,-1,0)) for dx in [-.45,-.225,0.,.225,.45] for z in [1.54,1.96,2.36,2.78])
    print("Passage devant le battant, x =",x,"Profondeur minimale sur vingt rayons",vide)
    assert vide[0]>2.48
for a,b,num,bas,haut in [((29.83,-4.635),(23.63,-4.635),20,5.55,9.),
                         ((24.25,-7.407),(29.83,-7.407),18,2.44,5.55),
                         ((23.11,.26),(23.11,-4.88),14,0.,2.44),
                         ((20.4,.26),(20.4,-4.88),14,0.,2.44)]:
    a=np.array(a);b=np.array(b)
    mesure=[]
    for i in range(num):
        pt=a+(b-a)*(i+.5)/num
        z=bas+(haut-bas)*(i+1)/num
        r,nom=distance((*pt,z+.36),(0,0,-1))
        assert 'Marches • trois' in nom and abs(r-.36)<.018,(nom,z,r)
        mesure.append(round(z+.36-r,4))
    print('Marches contrôlées',num,'niveaux ascendants HT',mesure)
for x,y,z in [(20.23,-4.618,9.),(30.89,-5.86,5.55),(23.17,-6.44,2.44),(23.11,.441,0.)]:
    r,nom=distance((x,y,z+.4),(0,0,-1))
    assert abs(r-.4)<.018
    print('Point de contrôle',x,y,z,'écart de sol',round(.4-r,4))
arbres.clear()
# Mesure des deux passages latéraux et de la voûte sur les maillages évalués.
for o in s.objects:
    if o.type!='MESH' or o.hide_render:continue
    if o.name.startswith(('CL • Intrados','CL • Assises','CL • Dalles','Réfectoire • banquettes','RF • Porte du cloître','Passage • seuil','Assise continue','Lit de pose continu','Est • assises croisées','Tapis de céramique • pointes et losanges')):
        me=o.evaluated_get(deps).data
        M=inv@fixe(o)
        arbres.append((o.name,mathutils.bvhtree.BVHTree.FromPolygons([M@v.co for v in me.vertices],[p.vertices[:] for p in me.polygons])))
mesures=[]
for x in np.linspace(14.25,16.92,160):
    bas=distance((x,3.49,10.2),(0,0,-1))[0]
    haut=distance((x,3.49,10.2),(0,0,1))[0]
    largeur=sum(distance((x,3.49,10.2),(0,i,0))[0] for i in (-1,1))
    # À l’est la moulure s’évase, seule la partie courante a un profil constant.
    assert 1.48<largeur and 2.72<bas+haut and 1.17<bas<1.23,(x,largeur,bas+haut)
    if 14.36<x<16.62:
        assert largeur<1.58 and bas+haut<2.81,(x,largeur,bas+haut)
    elif x>16.88:
        print('Ébrasement de sortie HT',round(x,4),'clair',round(largeur,4),round(bas+haut,4))
    mesures.append((x,10.2-bas,bas+haut,largeur))
print('Coupe longitudinale de contrôle, 160 stations. Intervalles x, sol HT, clair vertical et largeur à HT 10,20 m')
print(np.min(mesures,axis=0),np.max(mesures,axis=0))
assert abs(np.ptp(np.array(mesures)[:,1]))<.014
assert len([o for o in s.objects if o.name.startswith('Écoinçon •')])>=40
del arbres
assert parcours(s,xy)
print('Visite autonome validée')
