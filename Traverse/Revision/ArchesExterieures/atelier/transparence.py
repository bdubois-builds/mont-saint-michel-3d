"""Réouvrir la scène, contrôler UV et dépendances, puis isoler les transparences dans l'abbaye."""
from pathlib import Path
import json,sys,collections
import bpy,numpy as np
ICI=Path(__file__).resolve().parent
sys.path[:0]=[str(ICI),str(ICI.parent)]
import controle

ZONES=('Abbatiale','Abbaye','Berceau en bois','Bras nord et sud','Chapelles du chevet','Chœur •','Contre-mur nord',
       'Déambulatoire','Frise et écoinçons','Galerie •','Galeries •','Grandes arcades','Les trois baies',
       'L’abbaye vue','Nef • nef','Piles et faisceaux','Portails et passage du cloître','Réfectoire',
       'Sols • granit et terre vernissée','Toitures du cloître','Tour centrale','Transept')
def parcours(n,visites):
    if n in visites:return
    visites.add(n)
    if n.type=='GROUP' and n.node_tree:
        for out in n.node_tree.nodes:
            if out.type=='GROUP_OUTPUT' and out.is_active_output:
                parcours(out,visites)
    for prise in n.inputs:
        if prise.enabled:
            for l in prise.links:
                if l.is_valid:parcours(l.from_node,visites)

def transmission(m):
    types=set()
    if m.use_backface_culling:types.add('masquage du revers')
    if not m.use_nodes:
        if m.diffuse_color[3]<.99999:types.add('alpha')
        return sorted(types)
    actifs=set()
    for n in m.node_tree.nodes:
        if n.type=='OUTPUT_MATERIAL' and n.is_active_output:
            parcours(n,actifs)
    for n in actifs:
        if n.type in ('BSDF_TRANSPARENT','BSDF_GLASS','BSDF_REFRACTION','HOLDOUT','BSDF_TRANSLUCENT'):
            types.add(n.type)
        elif n.type=='BSDF_PRINCIPLED':
            for nom,lim in [('Alpha',1.),('Transmission Weight',0.)]:
                p=n.inputs[nom]
                if p.is_linked or abs(p.default_value-lim)>1.e-6:
                    types.add(nom+(' piloté' if p.is_linked else ' '+str(round(p.default_value,4))))
    return sorted(types)
def audit(zones_supplementaires=()):
    # Répartition des matériaux réellement utilisés après application des modificateurs.
    dg=bpy.context.evaluated_depsgraph_get()
    inventaire=collections.defaultdict(list)
    memo={}
    alertes=[]
    nb=0
    zones=[]
    for o in bpy.context.scene.objects:
        if o.type!='MESH' or o.hide_render or (o.name not in zones_supplementaires and not any(c.name.startswith(ZONES) for c in o.users_collection)):continue
        e=o.evaluated_get(dg)
        m=e.data
        if not len(m.polygons):continue
        if not o.visible_camera:alertes.append((o.name,'invisible caméra'))
        nb+=len(m.polygons)
        zones.append(o.name)
        pol=controle.tableau(m.polygons,'material_index')
        for i,n in zip(*np.unique(pol,return_counts=True)):
            mat=e.material_slots[i].material if i<len(e.material_slots) else None
            if mat is None:
                alertes.append([o.name,'matériau absent après modificateur',int(i)])
                continue
            inventaire[mat.name].append([o.name,int(n)])
            if mat.name not in memo:memo[mat.name]=transmission(mat)
    liste={k:dict(raisons=v,usages=inventaire[k]) for k,v in sorted(memo.items()) if v}
    return dict(objets=len(zones),faces_evaluees=nb,materiaux=len(memo),doubles_faces_et_transmission=liste,
                alertes=alertes,collections_prefixes=ZONES,film_transparent=bpy.context.scene.render.film_transparent)
