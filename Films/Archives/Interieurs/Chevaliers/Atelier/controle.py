from pathlib import Path
import bpy, math, sys
from mathutils import Vector
base=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(base/'Atelier'))
from metier import AX, X, Y, sommet

def verifier(fichier):
    bpy.ops.wm.open_mainfile(filepath=str(base/fichier),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    bpy.context.view_layer.update()
    assert all(not lib.is_missing and Path(bpy.path.abspath(lib.filepath)).is_file() for lib in bpy.data.libraries)
    assert all(not o.is_missing for o in sc.objects)
    assert sc.camera and sc.camera.name.startswith('Ch. 01')
    c=bpy.data.collections['Salle des Chevaliers']
    objets=list(c.all_objects)
    libres=[o for o in objets if o.name.startswith('Pile libre')]
    assert len(libres)==15
    assert len([o for o in objets if 'voûtains' in o.name])==25
    assert len([o for o in objets if o.type=='CAMERA']) == 13
    assert not [s for s in objets if s.type=='MESH' and any(m is None for m in s.data.materials)]
    print(fichier,len(sc.objects),'objets, dont',len(objets),'dans la salle. Bibliothèques', [l.filepath for l in bpy.data.libraries],flush=True)
    parent=bpy.data.objects['Chevaliers • repère de la Merveille']
    M=parent.matrix_world
    D=bpy.context.evaluated_depsgraph_get()
    def sonde(p,d,t=15.):
        sens=M.to_3x3()@Vector(d)
        ok,pt,no,id,ob,m=sc.ray_cast(D,M@Vector(p),sens,distance=t)
        if not ok:return '',-1
        return ob.name,(pt-(M@Vector(p))).length
    n=0
    for j in range(4):
        for i in range(2 if j==3 else 0,6 if j==3 else 7):
            pt=(sommet(i,j)+sommet(i+1,j+1)+sommet(i+1,j)+sommet(i,j+1))*.25
            pt.z=2.31
            nom,dist=sonde(pt,(0.,0.,1.))
            assert 'clefs' in nom and abs(2.31+dist-6.958)<.01,(pt,nom,dist)
            n+=1
    print(n,'clefs. Sous-face contrôlée à 6,96 m.',flush=True)
    for i in range(7):
        centre=(AX[i]+AX[i+1])/2-(.664 if i==0 else 0)
        p=(centre+.071,Y[0]-.5,5.487)
        nom,d=sonde(p,(0,1,0),3.)
        assert 'verrières' in nom or 'plombs' in nom,(p,nom,d)
        assert d>1.08
    print('Sept baies nord dégagées.',flush=True)
    # Une visée oblique sur le joint bas du meneau depuis le plan 01.
    camera=sc.camera
    for x in [1146,1149,1151]:
        ray=camera.rotation_euler.to_matrix()@Vector(((x+.5-600)*.03,(375-477.5)*.03,-camera.data.lens))
        nom,d=sonde(camera.location,ray.normalized(),7.)
        assert 'appareil et claveaux' in nom,(nom,d)
    print('Le meneau masque le vitrage aux trois visées rasantes.',flush=True)
    sol=[]
    for y in [-8.51,-14.11]:
        for i in range(256):
            nom,d=sonde((-1-i*.098,y,1.6),(0,0,-1),2)
            assert nom.startswith('Pavement') and abs(d-1.60)<.021,(nom,d)
            sol.append(d)
    for i in range(10):
        nom,d=sonde((-19.54-.145-.29*i,-18.504,2.7),(0,0,-1),3.)
        assert abs((2.7-d)-(i+1)*.186)<.018,(nom,d)
    nom,d=sonde((-18.49,-18.822,2),(0,0,-1),3)
    assert abs(2-d)<.021,(nom,d)
    print('Dallage contrôlé en',len(sol),'points. Seuil et dix hauteurs de marche vérifiés.',flush=True)
    for o in objets:
        if o.type!='CAMERA':continue
        d=o.rotation_euler.to_matrix()@Vector((0,0,-1))
        nom,longueur=sonde(o.location,d,44.)
        print(o.name,nom,round(longueur,2))
        assert longueur>1.4
    if len(bpy.data.libraries):
        assert 'Merveille • liaisons autour des baies' in sc.objects
        assert 'Merveille • mur des Chevaliers' not in sc.objects
        assert len(sc.objects)>6000
    print('Contrôle terminé.',flush=True)
if __name__=='__main__':
    verifier('Salle-des-Chevaliers.blend')
    verifier('Mont-et-Chevaliers.blend')
