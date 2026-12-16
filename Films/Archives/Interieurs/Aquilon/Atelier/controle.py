"""Contrôle indépendant par rayons sur les surfaces évaluées, modificateurs compris."""
import sys,bpy,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from parcours import *
def epreuve(s,strict=True):
    bpy.context.window.scene=s;bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    mat=s.objects['AQ • Repère du dallage'].matrix_world.copy();R=mat.to_3x3()
    def rayon(pt,n,d=50):
        ok,hit,no,index,o,_=s.ray_cast(dg,mat@V(pt),R@V(n),distance=d)
        return ((hit-mat@V(pt)).length if ok else 999,o.name if ok else 'vide')
    import collections
    pb=collections.Counter();rapport=[];mini=999;axe=999;ok_pieds=0;err=[];trou=0
    pr=s.camera
    if s.name==NOM_PLAN:
        def pose(i):
            s.frame_set(i)
            cam=s.camera
            ob=mat.inverted()@cam.matrix_world
            return ob.translation,ob.to_3x3()@V((0,0,-1))
    else:
        def pose(i):
            import mathutils
            p,e=cadre(i);return p,mathutils.Euler(e).to_matrix()@V((0,0,-1))
    avant=None;maxpas=0
    for i in range(1,NB+1):
        p,reg=pose(i);x,y,z=p
        if avant:maxpas=max(maxpas,(V(p)-avant).length)
        avant=V(p)
        r,o=rayon(p,reg)
        axe=min(axe,r)
        if r<.58:pb['visée '+o]+=1
        for dy in [0,-.296,.296]:
            t=(x,y+dy,z)
            bas,sol=rayon(t,(0,0,-1))
            haut,voute=rayon(t,(0,0,1))
            if not (.94<bas<1.902):
                pb['Sol '+sol]+=1
                if len(err)<6:err.append((i,round(x,3),round(bas,2),sol))
            else:ok_pieds+=1
            if haut>30:trou+=1
            if haut+bas<mini:
                mini=haut+bas;no=(i,round(x,4),round(y+dy,3),sol,voute)
            if haut+bas<1.948:pb['Hauteur '+voute]+=1
            if dy==0:
                rapport.append((i,x,y,z,bas,haut,sol,voute))
                for sens in (-1,1):
                    for h in (.3,.82,1.31,1.784):
                        d,n=rayon((x,y,z-bas+h),(0,sens,0),.323)
                        if d<.314:pb['Largeur '+n]+=1
    print('Référence',s.name)
    print('Hauteur minimale sur trois lignes',round(mini,3),no)
    print('Sol',ok_pieds,'/',NB*3,'points. Zénith sans retour',trou)
    print('Dégagement minimal dans l’axe optique',round(axe,3),'m. Avance maximale',round(maxpas*24,3),'m/s')
    print('Écarts',dict(pb),err)
    if strict:assert not pb and not trou and mini>=1.948 and axe>.579
    return rapport
def voir(s):
    bpy.context.window.scene=s;bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    for o in sorted(s.objects,key=lambda o:o.name):
        if o.type=='CAMERA' and o.name.startswith('AQ '):
            pt=o.matrix_world.translation
            ok,hit,no,index,f,_=s.ray_cast(dg,pt,o.matrix_world.to_3x3()@V((0,0,-1)),distance=120)
            print(o.name,round((pt-hit).length,2),f.name if f else 'vide')
def run(f,strict):
    bpy.ops.wm.open_mainfile(filepath=str(Path(f).resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    print('Blender',bpy.app.version_string,'bibliothèques',len(bpy.data.libraries),'images',len(bpy.data.images))
    print([(scene.name,len(scene.objects)) for scene in bpy.data.scenes])
    print('Géométrie de l’Aquilon',sum(o.get('Éléments',0) for o in bpy.data.collections['Salle de l’Aquilon'].all_objects),'éléments')
    print('Faces',sum(len(o.data.polygons) for o in s.objects if o.type=='MESH'))
    voir(s)
    r=epreuve(bpy.data.scenes.get(NOM_PLAN,s),strict)
    if strict:
        assert not bpy.data.libraries and len(bpy.data.scenes)==2
        assert len([o for o in s.objects if 'AQ • Fût monolithe' in o.name])==3
if __name__=='__main__':run(sys.argv[1],len(sys.argv)==2)

