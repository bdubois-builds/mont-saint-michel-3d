"""Construire la restitution, en conservant le modèle source et les bibliothèques liées."""
from taille import *
from trajets import *
from plancher import *
from profils import regler
from functools import lru_cache
ouvre()
s=scene(0);T,S,C=[s.objects[n] for n in (TC,SM,CR)]
sub={}
for j in [24,28]:
    P=parcours(j)
    for k in ([28] if j==28 else DEC):
        sub[scene(k).camera]=mouvement(k,P)
def reprendre(o,n):
    assert not o.library
    if 'Retours et impostes' in o.name:
        me=o.data=o.data.copy()
        # Pierres identifiées par l'ordre de taille de la version figée et par leur emprise.
        assert len(me.vertices)==4464
        bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table()
        v=[bm.verts[i] for a,b in [(4040,4128),(4232,4344)] for i in range(a,b)]
        assert all((p.co.x>2.5 and p.co.y>2.1 or p.co.x<-3.9 and p.co.y<-.89) and p.co.z<1.5 for p in v)
        assert all(e.other_vert(p) in v for p in v for e in p.link_edges)
        bmesh.ops.delete(bm,geom=v,context='VERTS');bm.to_mesh(me);bm.free()
    M=ref()@fixe(o)
    assert abs(M[2][0])+abs(M[2][1])+abs(M[2][2]-1)<.00001
    assert abs(M[2][3]-(SOL_N if n else SOL_S))<.00003
    regler(o,n)
    o['Ouvrage']='Naissances reprises dans les assises basses, courbure haute inchangée'
# Le repère de Saint-Martin entraîne ses 15 caméras avec les meubles.
S.location.z+=HAUSSE
S['Sol restitué']=SOL_S
for o in set(o for sc in bpy.data.scenes for o in sc.objects if o.parent==S):
    if o.type=='MESH' and not any(x in o.name for x in ['Lit de sable','Dallage','Autel','Bancs','Croix','Garde-corps']):reprendre(o,False)
    elif o.type=='LIGHT':o.location.z-=float(retrait(position(o).z-SOL_S,False))
for o in list(s.objects):
    if o.parent!=T:continue
    if o.name.startswith('V • TC • ') and o.type in ('MESH','LIGHT'):
        assert not o.library
        o.location.z+=HAUSSE if not o.name.endswith('Retour de l’arc') else .5*HAUSSE
        if o.type=='MESH' and not any(x in o.name for x in ['Autel et mobilier','Vierge assise']):reprendre(o,True)
        if o.type=='LIGHT':o.location.z-=float(retrait(position(o).z-SOL_N,True))
    elif o.type=='CAMERA' and not o.animation_data and not o.library:
        x=position(o).x-position(T).x
        o.location.z+=float(rampe(x)-ancien(x))
D=s.objects[DALLE]
sub[D]=dallage(D)
sub[s.objects[ESC]]=degre()
def groupe(n,li):
    c=bpy.data.collections.new(n)
    for o in li:c.objects.link(o)
    return c
ouverture=groupe('VT • Raccords de Saint-Martin',[passage(S)])
maçonnerie={k:groupe('VT • Sous le transept '+k,[reins(k,S,T)]) for k in ['TC','SM']}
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
    n=c.copy();n.name='VT • '+c.name;contenu(n);return n
for s in bpy.data.scenes:
    objets=set(s.objects)
    if not objets.intersection(sub) and S not in objets:continue
    cam=s.camera
    print(s.name,len(s.objects),end=' → ')
    contenu(s.collection)
    if S in objets:s.collection.children.link(ouverture)
    if D in objets:
        if S in objets:s.collection.children.link(maçonnerie['SM'])
        if T in objets:s.collection.children.link(maçonnerie['TC'])
    s.camera=sub.get(cam,cam)
    for m in s.timeline_markers:
        if m.camera in sub:m.camera=sub[m.camera]
    s['Variante']='Voûtes sous le transept • hypothèse verticale T478'
    print(len(s.objects))
    assert not set(s.objects).intersection(sub) and s.camera in set(s.objects)
for j in [24,25,26,27,28]:scene(j).frame_set(525 if j==28 else DEC[j]+838)
bpy.context.window.scene=scene(28)
assert len(bpy.data.scenes)==32
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
print(dst.name,dst.stat().st_size)
