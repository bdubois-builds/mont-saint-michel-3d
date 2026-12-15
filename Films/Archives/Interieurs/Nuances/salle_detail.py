"""Salle des Hôtes : mortier mat, plombs de tête et verre vu de près."""
import bpy, math
from mathutils import Vector

def regler(s):
    sol=s.objects['Dalles blondes • salle des Hôtes'].data
    idx=sol.materials.find('Lits de chaux • polis par le passage')
    if idx<0:return
    chaux=sol.materials[idx].copy()
    chaux.name='Hôtes • chaux mate entre les dalles'
    b=chaux.node_tree.nodes.get('Principled BSDF')
    for k,v in [('Roughness',.79),('Specular IOR Level',.22),('Coat Weight',0.)]:
        sock=b.inputs[k]
        for link in list(sock.links):chaux.node_tree.links.remove(link)
        sock.default_value=v
    sol.materials[idx]=chaux
    # Lumière nord plus douce dans l'axe des lancettes tout en gardant le flux indirect.
    fen=s.objects['Lancettes • vitraux, plombs et embrasures']
    m=next(m for m in fen.data.materials if m.name.startswith('V19 • verre des ogives'))
    j=next(n for n in m.node_tree.nodes if n.label=='Conserver le flux indirect')
    j.inputs[1].default_value=.54-j.inputs[2].default_value
    sud=s.objects['Les trois portes du mur sud']
    # Recaler les seules boîtes de jambage qui franchissent le milieu. La largeur
    # disponible est de 235 mm entre tableaux, 126,5 mm depuis la lèvre.
    mesh=sud.data
    vus=set()
    for p in mesh.polygons:
        if p.material_index!=1 or len(p.vertices)!=4:continue
        pts=[mesh.vertices[k].co for k in p.vertices]
        if not all(abs(v.y+1.339)<.00015 for v in pts):continue
        lo=min(v.x for v in pts);hi=max(v.x for v in pts)
        if not .25<hi-lo<.40:continue
        for c in (43.43,48.19):
            if not lo<c<hi:continue
            if abs(lo-c+.1265)<.001: mauvais=hi; cible=c-.001
            elif abs(hi-c-.1265)<.001:mauvais=lo;cible=c+.001
            else:continue
            for k in p.vertices:
                if abs(mesh.vertices[k].co.x-mauvais)<.0004:
                    vus.add((k,cible))
    for k,cible in vus:
        v=mesh.vertices[k].co
        for e in mesh.vertices[max(0,k-7):k+8]:
            if abs(e.co.x-v.x)<.0002 and abs(e.co.y+1.836)<.0002 and abs(e.co.z-v.z)<.0002:
                e.co.x=cible
        v.x=cible
    mesh.update()
    print('Meneaux • arêtes ajustées',len(vus),flush=True)
    # Continuité des losanges dans les arcs, clipping sur les deux arcs de cercle.
    curve=bpy.data.curves.new('Plombs des têtes de lancettes','CURVE')
    curve.dimensions='3D';curve.bevel_depth=.00345;curve.bevel_resolution=1;curve.use_fill_caps=True
    curve.materials.append(bpy.data.materials['Fer patiné'])
    def trait(a,b):
        sp=curve.splines.new('POLY');sp.points.add(1)
        sp.points[0].co=(*a,1);sp.points[1].co=(*b,1)
    def tete(origine,dx,w,h,pied,depart):
        r=w*.25+h*h/w
        def dedans(t,sgn,z):
            x=sgn*(t-w/2)
            return z+1.61*t <= math.sqrt(max(0,r*r-(abs(x)+r-w/2)**2))
        def point(t,sgn,z):
            return origine+dx*(sgn*(t-w/2))+Vector((0,0,z+1.61*t))
        for sgn in (-1,1):
            z=pied-1.61*w-depart
            while z<h:
                # À pas de 1 mm le raccord reste dans le joint de plomb.
                bon=[k*.001 for k in range(round(w*1000)+1) if z+1.61*k*.001>=0 and dedans(k*.001,sgn,z)]
                if len(bon)>8:trait(point(bon[0],sgn,z),point(bon[-1],sgn,z))
                z+=.19
    for c,z,haut in [(43.43,1.17,3.184),(48.19,.487,5.16)]:
        for i in (-1,1):tete(Vector((c+i*.378,-1.501 if c<46 else -1.813,haut)),Vector((-1,0,0)),.521,.519,z,haut)
    for k in range(7):
        for i in (-1,1):tete(Vector((17.14+(k+.5)*4.783+i*.515,9.437,5.271)),Vector((1,0,0)),.627,.437,.52,5.271)
    for k in (0,1):
        for i in (-1,1):tete(Vector((51.748,-1.37+(k+.5)*4.84+i*.515,5.271)),Vector((0,-1,0)),.627,.437,.52,5.271)
    ob=bpy.data.objects.new(curve.name,curve);sud.users_collection[0].objects.link(ob)
    ob.matrix_world=sud.matrix_world.copy()
    # Intégrer le réseau dans la maçonnerie existante. La scène de tournage
    # désactive le calcul de certaines courbes non converties au rendu.
    import bmesh
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    g=ob.evaluated_get(deps); aj=g.to_mesh()
    for f in aj.polygons:f.material_index=mesh.materials.find('Fer patiné')
    assert len(aj.vertices)>5000
    bm=bmesh.new();bm.from_mesh(mesh);bm.from_mesh(aj);bm.to_mesh(mesh);bm.free()
    g.to_mesh_clear();mesh.update()
    bpy.data.objects.remove(ob,do_unlink=True)
