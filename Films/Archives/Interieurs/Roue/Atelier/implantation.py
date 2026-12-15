"""Implantation indicative sous le Saut-Gaultier avec retrait de l'ancien fond de baie."""
import sys,bpy,math
import numpy as np
from itertools import groupby
from pathlib import Path
from mathutils import Vector as V
d=Path(__file__).resolve().parent.parent
out=d/'Implantation.blend'
origine=d.parent/'Promenoir/Implantation.blend'
cible='Tribunes et bâtiments monastiques'
corrige='Saut-Gaultier • dégagement de la salle'
ancre='Roue • axe du poulain'

def selection(o,inv):
    # Les modificateurs du décor sont conservés. Les indices sont calculés
    # avant toute retouche dans le repère local de l'axe du plan incliné.
    me=o.data
    mm=np.array(inv@o.matrix_world,'f')
    vv=np.empty(3*len(me.vertices),'f');me.vertices.foreach_get('co',vv)
    vv=vv.reshape(-1,3)@mm[:3,:3].T+mm[:3,3]
    me.calc_loop_triangles()
    i=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',i)
    p=vv[i.reshape(-1,3)]
    idx=np.empty(len(me.loop_triangles),'i');me.loop_triangles.foreach_get('polygon_index',idx)
    a=p.min(1);b=p.max(1)
    def zone(x,y,z,X,Y,Z):
        return ((b>[x,y,z]).all(1)&(a<[X,Y,Z]).all(1))
    # Le fond du passage de l'ancien décor empiète sur la salle et le câble.
    masque=zone(-5.094,2.005,-.001,6.08,15.27,5.28)|zone(-.67,1.25,.03,.67,2.01,2.83)
    # Libérer aussi la crête de l'ancien glacis, à la hauteur des deux rails.
    masque |= zone(-.621,-.181,-.49,.621,1.268,1.201)
    return np.unique(idx[masque]).tolist()

def degager(o,inv):
    ids=selection(o,inv)
    if not ids:return o
    assert 0<len(ids)<.04*len(o.data.polygons)
    ob=o.copy();ob.name=corrige
    ob['Faces masquées dans la copie']=len(ids)
    g=bpy.data.node_groups.new('Poulain • retrait réversible du fond de baie','GeometryNodeTree')
    g.interface.new_socket(name="Géométrie",in_out='INPUT',socket_type='NodeSocketGeometry')
    g.interface.new_socket(name="Géométrie",in_out='OUTPUT',socket_type='NodeSocketGeometry')
    L=g.links.new
    def node(k,x,y):
        n=g.nodes.new(k);n.location=(x,y);return n
    source=node('NodeGroupInput',0,500)
    num=node('GeometryNodeInputIndex',-800,60)
    cible=node('NodeGroupOutput',1870,410)
    def logique(a,b,op,x,y):
        t=node('FunctionNodeBooleanMath',x,y)
        t.operation=op;L(a,t.inputs[0]);L(b,t.inputs[1])
        return t.outputs[0]
    def compare(i,op,y):
        t=node('FunctionNodeCompare',-490,y)
        t.data_type='INT';t.operation=op
        L(num.outputs[0],t.inputs[2]);t.inputs[3].default_value=i
        return t.outputs[0]
    def union(l):
        x=30;dy=516
        while len(l)>1:
            l=[logique(a,b,'OR',x,-i*dy) for i,(a,b) in enumerate(zip(l[::2],l[1::2]))]+([l[-1]] if len(l)%2 else [])
            x+=205;dy*=1.7
        return l[0]
    morceaux=[]
    for j,(_,groupe) in enumerate(groupby(enumerate(ids),lambda t:t[1]-t[0])):
        s=list(groupe);a=s[0][1];b=s[-1][1]
        y=-j*522
        morceaux.append(logique(compare(a,'GREATER_EQUAL',y),compare(b,'LESS_EQUAL',y-243),'AND',-215,y))
    coupe=node('GeometryNodeDeleteGeometry',1570,400);coupe.domain='FACE';coupe.mode='ALL'
    L(source.outputs[0],coupe.inputs[0]);L(union(morceaux),coupe.inputs['Selection'])
    L(coupe.outputs[0],cible.inputs[0])
    mod=ob.modifiers.new(name='Poulain • ancien fond de baie',type='NODES');mod.node_group=g
    ob.modifiers.move(len(ob.modifiers)-1,0)
    print('Retrait dans la copie',len(ids),'faces sur',len(o.data.polygons),'•',len(morceaux),'intervalles.')
    return ob

def prolonger(s):
    # Les quatre sommets de coupe de chaque rail proviennent de la voie
    # de V21. Raccord local de la dernière station au seuil de cette salle.
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from treuil import Bois
    g=bpy.data.collections.new('Poulain • raccord au seuil')
    s.collection.children.link(g)
    racine=s.objects[ancre];I=racine.matrix_world.inverted()
    ob=s.objects['Poulain • voie du traîneau']
    T=I@ob.matrix_world
    vv=[T@v.co for v in ob.data.vertices]
    tip=[v for v in vv if v.y>-.29 and v.z>-.553]
    assert len(tip)==8
    t=Bois();p=Bois()
    for signe in (-1,1):
        # En bout, une légère contre-pente rejoint le seuil horizontal.
        depart=sorted([v for v in tip if signe*v.x>0],key=lambda v:(round(v.z,3),v.x))
        depart=[depart[i] for i in (0,1,3,2)]
        lits=[depart]
        for y,z in ((-.109,-.266),(.127,-.094),(.387,-.019),(.71,.003),(1.069,.002)):
            lits.append([(signe*.32+dx*.05,y,z+dz*.081) for dx,dz in ((-1,-1),(1,-1),(1,0),(-1,0))])
        t.volume(lits,'bois')
    for y,z,dz in [(.122,-.094,.54),(.533,-.008,.081),(.928,.002,0)]:
        t.volume([[(x,y+a,z-.079+dz*a+b) for a,b in [(-.062,0),(.062,0),(.062,-.066),(-.062,-.066)]]
                  for x in (-.516,.516)],'bois')
    profils=[(-.217,-.611),(-.089,-.414),(.127,-.231),(.387,-.16),(.71,-.136),(1.091,-.136)]
    p.volume([[(-.661,y,-.963),(.661,y,-.963),(.661,y,z),(-.661,y,z)] for y,z in profils],'sol')
    for signe in (-1,1):
        for y0,y1,h0,h1 in [(-.213,.252,.089,.228),(.257,.663,.232,.279),(.668,1.081,.28,.281)]:
            p.volume([[(signe*x,y,z) for x,z in [(.637,-.914),(1.018,-.914),(1.018,h),(.637,h)]]
                      for y,h in [(y0,h0),(y1,h1)]],'bord')
    mats={}
    # Matériaux de la salle, en coordonnées locales sur les seules rallonges.
    mats['bois']=next(m for m in bpy.data.materials if m.name.startswith('Roue • Chêne • débit 2'))
    mats['sol']=next(m for m in bpy.data.materials if m.name.startswith('Roue • Dalle patinée 1'))
    mats['bord']=next(m for m in bpy.data.materials if m.name.startswith('Roue • Maçonnerie • pierre 3'))
    for ob in [t.fin(g,mats,'Poulain • rails au seuil'),p.fin(g,mats,'Poulain • joues au seuil',.005)]:
        ob.parent=racine
    bpy.context.view_layer.update()

def construire():
    bpy.ops.wm.open_mainfile(filepath=str(origine),load_ui=True,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    s=bpy.context.scene;s.frame_set(398)
    s.name='Implantation • Roue, Promenoir et Chevaliers'
    with bpy.data.libraries.load(str(d/'Salle-de-la-Roue.blend'),relative=True,link=True) as (src,res):
        res.collections=['Salle de la Roue']
    salle=res.collections[0];s.collection.children.link(salle)
    bpy.context.view_layer.update()
    M=s.objects[ancre].matrix_world.copy()
    prolonger(s)
    ancien=s.objects[cible]
    copie=degager(ancien,M.inverted())
    def branche(c):
        if not c.all_objects.get(cible):return c
        b=bpy.data.collections.new(c.name+' • raccord')
        for o in c.objects:b.objects.link(copie if o==ancien else o)
        for g in c.children:b.children.link(branche(g))
        return b
    for c in list(s.collection.children):
        if c.all_objects.get(cible):
            g=branche(c)
            s.collection.children.unlink(c);s.collection.children.link(g)
    bpy.context.view_layer.update()
    s.camera=next(o for o in salle.all_objects if o.name.startswith('R. 01 '))
    s['Lecture']='Vérification des volumes. Pour les plans de caméra, ouvrir Salle-de-la-Roue.blend.'
    s.render.filepath='//Images/implantation-'
    s.view_settings.exposure=-.667
    assert s.objects.get(corrige) and not s.objects.get(cible)
    for e in bpy.data.screens:
        for a in e.areas:
            if a.type=='VIEW_3D':
                v=a.spaces.active;v.camera=s.camera
                v.region_3d.view_perspective='CAMERA'
                v.region_3d.view_location=M@V((.8,7.95,2.03));v.overlay.show_overlays=False
                v.clip_start=.023;v.clip_end=16000.
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)
def verifier():
    bpy.ops.wm.open_mainfile(filepath=str(out),load_ui=True,use_scripts=False)
    s=bpy.context.scene
    print('Relecture du raccord',len(s.objects),'objets • caméra',s.camera.name)
    assert len(s.objects)>2000 and s.camera.name.startswith('R. 01')
    for nom in [ancre,'Promenoir • repère de la Merveille','Chevaliers • repère de la Merveille',
                'Poulain • voie du traîneau',corrige,'Parvis • retrait derrière le promenoir']:
        assert s.objects.get(nom),nom
    assert not s.objects.get(cible)
    for b in bpy.data.libraries:
        print('Bibliothèque',b.filepath)
        assert b.filepath.startswith('//') and not b.is_missing
    M=s.objects[ancre].matrix_world
    dg=bpy.context.evaluated_depsgraph_get()
    o=s.objects[corrige];evalo=o.evaluated_get(dg)
    print('Faces neutralisées par le premier modificateur',o['Faces masquées dans la copie'])
    print('Faces du décor encore présentes dans le volume contrôlé',len(selection(evalo,M.inverted())))
    # Calage de la ligne médiane au dernier couple de rails.
    rails=s.objects['Poulain • voie du traîneau']
    T=M.inverted()@rails.matrix_world
    vv=np.array([T@v.co for v in rails.data.vertices])
    zmax=float(vv[:,2].max())
    top=vv[vv[:,2]>zmax-.24]
    off=abs(.5*(float(top[:,0].min())+float(top[:,0].max())))
    print(f'Écart transversal de la voie à son sommet {off:.3f} m • écart altimétrique depuis le seuil {zmax:.3f} m.')
    assert off<.06 and not selection(evalo,M.inverted())
    piece=s.objects['Poulain • rails au seuil']
    T=M.inverted()@piece.matrix_world
    add=np.array([T@v.co for v in piece.data.vertices])
    t=vv[(vv[:,1]>-.29)&(vv[:,2]>-.553)]
    ecarts=np.linalg.norm(t[:,None]-add[None,:],axis=-1).min(axis=1)
    print('Raccord des deux rails •',len(t),'sommets en contact • écart maximal',round(ecarts.max()*1000,3),'mm')
    assert len(t)==8 and ecarts.max()<.001
    assert abs(add[:,1].max()-1.069)<.002 and abs(add[add[:,1]>1.045,2].max())<.005
    print('Hauteur des deux longrines en bout après prolongement +0,002 m au-dessus du seuil.')
    print('Les trois modules et les références relatives sont chargés.')
if __name__=='__main__':
    if '--controle' in sys.argv:verifier()
    else:construire()
