"""Assembler une branche autonome de montage à partir du fichier Nord intact."""
from taille import *
from trajets import *
from functools import lru_cache
ouvre()
T,S,C=[scene(0).objects[n] for n in (TC,SM,CR)]
def translate(o,delta):
    t=o.copy();t.name='V • '+o.name
    m=fixe(o.parent)@o.matrix_parent_inverse if o.parent else Matrix.Identity(4)
    t.matrix_basis=Matrix.Translation(m.to_3x3().inverted()@delta)@o.matrix_basis
    return t
def chambre(o):
    # Les deux côtés du vestibule sont conservés, y compris le parement du doubleau.
    t=o.copy();t.name='V • '+o.name;t.data=o.data.copy()
    bm=bmesh.new();bm.from_mesh(t.data)
    A=fixe(C).inverted()@fixe(o)
    bm.transform(A)
    if 'Huisserie' not in o.name:
        g=list(bm.verts)+list(bm.edges)+list(bm.faces)
        bmesh.ops.bisect_plane(bm,geom=g,dist=.00001,plane_co=(0,-.34,0),plane_no=(0,1,0))
        # Un second bord distinct sur le plan de coupe. Les parements ne sont pas étirés.
        bmesh.ops.split_edges(bm,edges=[e for e in bm.edges if all(abs(v.co.y+.34)<.00002 for v in e.verts)])
        v=[v for v in bm.verts if v.co.y<-.34002 or (abs(v.co.y+.34)<.00002 and any(e.other_vert(v).co.y<-.34002 for e in v.link_edges))]
    else:v=[v for v in bm.verts if v.co.x>-12.35 and v.co.y<-.34]
    bmesh.ops.translate(bm,verts=v,vec=(0,-DS,0))
    bm.transform(A.inverted());bm.normal_update();bm.to_mesh(t.data);bm.free();t.data.update()
    return t
D=fixe(S).to_3x3()@Vector((0,-DS,0))
sub={S:translate(S,D)}
for o in list(S.children):
    n=o.copy();n.parent=sub[S];n.name='V • '+o.name;sub[o]=n
for o in list(C.children):
    if o.name[5:] in ['Parements de la chambre et du retour','Seuils, dallage et piédroits','Clavage des berceaux','Huisserie et témoins lumineux']:sub[o]=chambre(o)
    if o.name[5:] in ['Dernière marche','Retour sur le cintre','Fond du palier','Balise.002']:sub[o]=translate(o,D)
assert sum(1 for o in sub if o.parent==C and o.type=='MESH')==4
def degager(o):
    """Limiter la reprise de la peau du Saut-Gaultier aux volumes déjà fermés par le décor."""
    t=o.copy();t.data=o.data.copy();t.name='V • '+o.name
    A=fixe(C).inverted()@fixe(o)
    bm=bmesh.new();bm.from_mesh(t.data);bm.transform(A)
    for l,h in [((-11.92,-3.468-DS,1.11),(-6.234,-1.035-DS,4.555)),
                ((-11.89,-1.15-DS,1.15),(-9.931,-.96,4.55)),
                ((-6.256,-3.206-DS,.343),(-3.316,-1.243-DS,4.08))]:
        for k in range(3):
            n=Vector((0,0,0));n[k]=1.
            for x in [l[k],h[k]]:
                faces=[f for f in bm.faces if all(max(v.co[i] for v in f.verts)>l[i]-.00004 and min(v.co[i] for v in f.verts)<h[i]+.00004 for i in range(3)) and min(v.co[k] for v in f.verts)<x-.00001 and max(v.co[k] for v in f.verts)>x+.00001]
                if faces:
                    g=set(faces)
                    for f in faces:g.update(f.edges);g.update(f.verts)
                    bmesh.ops.bisect_plane(bm,geom=list(g),dist=.000005,plane_co=n*x,plane_no=n)
        ch=[f for f in bm.faces if all(a<x<b for a,x,b in zip(l,f.calc_center_median(),h))]
        if ch:bmesh.ops.delete(bm,geom=ch,context='FACES')
    bm.transform(A.inverted());bm.normal_update();bm.to_mesh(t.data);bm.free();t.data.update()
    return t
peau=scene(0).objects['CR • NS • Saut-Gaultier • dégagement de la salle']
sub[peau]=degager(peau)
for o in list(T.children):
    if o.name.startswith(('TC • Parois du passage','TC • Seuils du passage')):
        sub[o]=None
    elif any(x.name.startswith(tuple('TC • 0%d'%i for i in [4,5,6,7])) for x in o.users_collection) or (o.type=='LIGHT' and o.name[5:] not in ['Soupirail du cloître','Pierre du vestibule','Rasant sur la corbeille']):
        n=Vector((0,DN,DZ))
        if o.name.endswith('Retour de l’arc'):n=Vector((0,.722,.431))
        sub[o]=translate(o,fixe(T).to_3x3()@n)
assert sum(1 for o in sub if o.parent==T and o.type=='MESH' and sub[o])==11
# Rentrer les trois bancs nord sous le jour latéral. Le premier dossier se trouvait dans
# l'axe de vue du degré. La sélection porte sur les seules pièces de bois des trois bancs.
banc=scene(0).objects['TC • Autel et mobilier liturgique']
tb=sub[banc];tb.data=banc.data.copy()
A=fixe(T).inverted()@fixe(banc)
bm=bmesh.new();bm.from_mesh(tb.data);bm.transform(A)
choix=[v for v in bm.verts if 7.62<v.co.x<10 and .10<v.co.y<1.88 and -.01<v.co.z<.97]
ensemble=set(choix)
assert len(choix)>25 and all(e.other_vert(v) in ensemble for v in choix for e in v.link_edges)
bmesh.ops.translate(bm,verts=choix,vec=(0,.24,0))
bm.transform(A.inverted());bm.to_mesh(tb.data);bm.free();tb.data.update()
for j in [24,28]:
    P=parcours(j)
    for k in ([28] if j==28 else DEC):
        sub[scene(k).camera]=mouvement(k,P)
ajouts={}
for r,nom,li in [(C,'Sud • deux paliers',sud()),(T,'Nord • escalier rampant',[degre()])]:
    c=bpy.data.collections.new('V • '+nom)
    for o in li:c.objects.link(o)
    ajouts[r]=c
def contenu(n):
    for o in list(n.objects):
        if o in sub:
            n.objects.unlink(o)
            if sub[o]:n.objects.link(sub[o])
    for child in list(n.children):
        v=remplace(child)
        if child!=v:
            n.children.unlink(child);n.children.link(v)
@lru_cache(None)
def remplace(c):
    if not any(o in sub for o in c.all_objects):return c
    n=c.copy();n.name='V • '+c.name;contenu(n);return n
for s in bpy.data.scenes:
    objets=set(s.objects)
    if not objets.intersection(sub):continue
    cam=s.camera
    print(s.name,len(s.objects),end=' → ')
    contenu(s.collection)
    for r,k in ajouts.items():
        if r in objets:s.collection.children.link(k)
    s.camera=sub.get(cam,cam)
    for m in s.timeline_markers:
        if m.camera in sub:m.camera=sub[m.camera]
    s['Variante']='Cryptes • plan G392 et écart de niveaux T478 • hypothèse'
    print(len(s.objects))
    assert not set(s.objects).intersection(sub) and s.camera in set(s.objects)
for j in [24,25,26,27,28]:scene(j).frame_set(275 if j==28 else DEC[j]+568)
bpy.context.window.scene=scene(28)
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
print(dst.name,dst.stat().st_size)
