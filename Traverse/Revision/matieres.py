"""Corrections locales des surfaces du Mont, après les compléments de la rue et des toitures."""
import bpy
import numpy as np
from controle import tableau, uv_plats

PIERRE='Abbatiale  •  Granit de la façade occidentale'
VERSION='msm_matieres_photo_1'


def depliages():
    """Conserver tous les îlots valides. Les chants des affiches restent dans leur atlas."""
    bilan={}
    for m in bpy.data.meshes:
        roche=m.name.startswith(('Assise • flancs du Mont','Assise • Saint-Aubert','Granite • éclat '))
        if not roche and not m.name.startswith(('Talus de raccordement •','Plancher • chêne posé',
                'Seuil et quincaillerie','Terrasse • dallage','Pavés et marches • réseau public',
                'Fanils • souches de cheminée','Marées • etendoir','Poulain • glacis et rampants',
                'Essentage   ·   011','Tourelle d’escalier • fût')):
            continue
        filtres=('Dallages •','Bas-côtés • granite','Village  •  ','Estampe • ',
                 'Poulain • rampants','Rue • lambrequin ',PIERRE)
        ids=[i for i,mat in enumerate(m.materials) if mat and mat.name.startswith(filtres)
             and mat.use_nodes and any(n.type=='TEX_IMAGE' for n in mat.node_tree.nodes)]
        if not ids:
            continue
        selection=np.isin(tableau(m.polygons,'material_index'),ids)
        plats=uv_plats(m,selection)
        if plats is None:
            couche=m.uv_layers.new(name='Projection métrique',do_init=False)
            plats=selection
        else:
            couche=next((l for l in m.uv_layers if l.active_render),m.uv_layers.active)
        plats &= tableau(m.polygons,'area',1,'f4')>1.e-7
        if not plats.any():
            continue
        # L'axe dominant donne une projection non dégénérée, y compris sur les rives verticales.
        co=tableau(m.vertices,'co',3,'f4')
        index=tableau(m.loops,'vertex_index')
        uv=tableau(couche.data,'uv',2,'f4')
        for j in np.flatnonzero(plats):
            f=m.polygons[int(j)]
            t=slice(f.loop_start,f.loop_start+f.loop_total)
            axe=int(np.argmax(np.abs(f.normal)))
            u,v=((1,2),(0,2),(0,1))[axe]
            materiau=m.materials[f.material_index]
            motif=materiau.get('msm_motif_metres',(1.4,2.) if 'Chêne' in materiau.name else (1.,1.))
            xy=co[index[t]][:,[u,v]]
            if materiau.name.startswith('Estampe • '):
                # Une estampe entière par feuille, redressée sur son axe vertical.
                uv[t]=(xy-xy.min(0))/np.maximum(np.ptp(xy,axis=0),1e-7)
            else:
                uv[t]=xy/motif
        couche.data.foreach_set('uv',uv.ravel())
        m.update()
        bilan[m.name]=int(plats.sum())
    return bilan


def noeud(a, typ, x, y, label):
    n=a.nodes.new('ShaderNode'+typ)
    n.location=(x,y)
    n.label=label
    return n


def multiplier(a, prise, gains, nom, fac=1.):
    bs=prise.node
    n=noeud(a,'MixRGB',bs.location.x-245,bs.location.y+295,nom)
    n.blend_type='MULTIPLY'
    if prise.is_linked:
        a.links.new(prise.links[0].from_socket,n.inputs[1])
    else:
        n.inputs[1].default_value=prise.default_value
    if isinstance(gains,tuple):
        n.inputs[2].default_value=(*gains,1)
    else:
        a.links.new(gains,n.inputs[2])
    n.inputs[0].default_value=fac
    a.links.new(n.outputs[0],prise)
    return n


def patine(m, tons, freq, nom, fil=False):
    """Variation en coordonnées réelles. Le fil des poutres suit le dépliage du charpentier."""
    a=m.node_tree
    bs=next((n for n in a.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not bs:
        return
    x,y=bs.location
    if fil:
        uv=noeud(a,'TexCoord',x-1470,y+760,'UV des poutres')
        s=noeud(a,'VectorMath',x-1250,y+760,'Fil longitudinal')
        s.operation='MULTIPLY'
        s.inputs[1].default_value=(14.,1.45,1.)
        a.links.new(uv.outputs['UV'],s.inputs[0])
        origine=s.outputs[0]
    else:
        origine=noeud(a,'NewGeometry',x-1280,y+760,'Position sur le Mont').outputs['Position']
    bru=noeud(a,'TexNoise',x-1010,y+760,nom)
    a.links.new(origine,bru.inputs['Vector'])
    bru.inputs['Scale'].default_value=freq
    bru.inputs['Detail'].default_value=4.3
    bru.inputs['Roughness'].default_value=.66
    r=noeud(a,'ValToRGB',x-725,y+760,'Patine irrégulière')
    a.links.new(bru.outputs['Fac'],r.inputs[0])
    ramp=r.color_ramp
    for i,(pos,c) in enumerate(tons):
        el=ramp.elements[i] if i<2 else ramp.elements.new(pos)
        el.position=pos
        el.color=(*c,1.)
    multiplier(a,bs.inputs['Base Color'],r.outputs[0],nom)


def vitraux():
    """Distinguer le reflet côté baie de l'éclairement côté chœur.
    La normale géométrique orientée vers l’observateur est comparée au rayon horizontal.
    La normale des losanges peut varier d'une travée à l'autre.
    """
    from mathutils import Vector
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Construction'))
    from espace import nef
    base=bpy.data.materials.get('Verre en losange • reflets ambrés et bleutés')
    if base is None:
        return []
    a=base.node_tree
    out=next(n for n in a.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
    ancien=out.inputs['Surface'].links[0].from_socket
    x,y=out.location
    out.location.x+=600
    g=noeud(a,'NewGeometry',x-1200,y-560,'Vers l’extérieur du chœur')
    def vec(op,X,Y,a1,a2):
        n=noeud(a,'VectorMath',X,Y,op)
        n.operation=op
        for idx,v in enumerate((a1,a2)):
            if isinstance(v,tuple):
                n.inputs[idx].default_value=v
            else:
                a.links.new(v,n.inputs[idx])
        return n.outputs['Value' if op=='DOT_PRODUCT' else 'Vector']
    rayon=vec('SUBTRACT',x-960,y-560,g.outputs['Position'],tuple(Vector(nef(8.61,0))))
    radial=vec('MULTIPLY',x-750,y-560,rayon,(1.,1.,0.))
    sens=vec('DOT_PRODUCT',x-530,y-560,radial,g.outputs['True Normal'])
    ex=noeud(a,'Math',x-290,y-560,'Face vue depuis la baie')
    ex.operation='GREATER_THAN'
    a.links.new(sens,ex.inputs[0])
    ex.inputs[1].default_value=.05
    path=noeud(a,'LightPath',x-260,y-930,'Conserver les rayons indirects et les ombres')
    masque=noeud(a,'Math',x-40,y-440,'Réflexion directe seule')
    masque.operation='MULTIPLY'
    a.links.new(ex.outputs[0],masque.inputs[0])
    a.links.new(path.outputs['Is Camera Ray'],masque.inputs[1])
    verre=noeud(a,'BsdfPrincipled',x-55,y-1320,'Reflet de la grisaille')
    verre.inputs['Base Color'].default_value=(.027,.057,.066,1.)
    verre.inputs['Roughness'].default_value=.29
    verre.inputs['Metallic'].default_value=.31
    mix=noeud(a,'MixShader',x+280,y,'Verrière • côtés extérieur et intérieur')
    for i,v in enumerate((masque.outputs[0],ancien,verre.outputs[0])):
        a.links.new(v,mix.inputs[i])
    a.links.new(mix.outputs[0],out.inputs['Surface'])
    return [base.name]


def appliquer():
    d=bpy.data
    scene=bpy.context.scene
    if scene.get(VERSION):
        return {}
    bilan={'uv':depliages(),'vitraux':vitraux(),'surfaces':[]}
    for m in list(d.materials):
        if not m.use_nodes:
            continue
        bs=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not bs:
            continue
        a=m.node_tree
        if m.name.startswith(('Rue • pan de bois ','Rue • lambrequin ','Fanils • chêne')):
            patine(m,[(.29,(.48,.44,.40)),(.68,(1.06,1.04,.99)),(.52,(.85,.82,.78))],3.15,'Bois exposé',True)
        elif m.name.startswith(('Rue • hourdis ','Fanils • granit de taille','Fanils • moellons')):
            patine(m,[(.31,(.57,.56,.55)),(.67,(1.,.98,.95)),(.5,(.89,.86,.81))],1.85,'Enduit et dépôts')
        elif m.name in ('Abbaye • ardoises du relevé','Toitures du bourg • ardoise et lichens','Village  •  Ardoises bleu foncé'):
            multiplier(a,bs.inputs['Base Color'],(1.07,1.01,.906),'Ardoises patinées')
        elif m.name in ('Estran • Murailles','Estran • Maçonnerie basse','Estran • Pierres de taille'):
            multiplier(a,bs.inputs['Base Color'],(1.19,1.20,1.16),'Parement de la grève')
        elif m.name in ('Sols • granit de chaussée','Village  •  Pavés de la rue'):
            multiplier(a,bs.inputs['Base Color'],(1.40,1.43,1.46),'Granite clair de la Grande Rue')
            r=bs.inputs['Roughness']
            if r.is_linked:
                ad=noeud(a,'Math',bs.location.x-260,bs.location.y-355,'Pierre ressuyée')
                ad.operation='MULTIPLY_ADD'
                ad.inputs[1].default_value=.45
                ad.inputs[2].default_value=.46
                ad.use_clamp=True
                a.links.new(r.links[0].from_socket,ad.inputs[0])
                a.links.new(ad.outputs[0],r)
        else:
            continue
        bilan['surfaces'].append(m.name)
    # Le film conserve sa couche de pluie en données. Rues sèches sur les vues de référence.
    pluie=next((o for o in scene.objects if o.name.startswith('Pluie • eau entre les pavés')),None)
    if pluie:
        pluie.hide_render=True
        pluie.hide_viewport=True
        bilan['pluie_masquee']=pluie.name
    # Seules les ouvertures de la tour reçoivent ce matériau sombre et mat.
    # Garder le noir de l'atelier inchangé pour les autres objets de la scène.
    ombre=d.materials.get('L’atelier • noir')
    if ombre and 'Tour de la croisée • registre inférieur' in scene.objects:
        fond=ombre.copy()
        fond.name='Croisée • profondeur des baies'
        bs=next(n for n in fond.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Roughness'].default_value=.89
        bs.inputs['Specular IOR Level'].default_value=.08
        bs.inputs['Base Color'].default_value=(.005,.0045,.004,1.)
        bilan['fonds']=[]
        for ob in scene.objects:
            if ob.name.startswith('Tour de la croisée •') and ombre.name in ob.material_slots:
                ob.material_slots[ombre.name].material=fond
                bilan['fonds'].append(ob.name)
    if PIERRE in d.materials:
        pierre=d.materials[PIERRE].copy()
        pierre.name='Croisée • granite gris brun et lichens'
        patine(pierre,[(.25,(.28,.27,.26)),(.73,(.95,.90,.82)),(.50,(.615,.60,.595)),(.655,(.78,.72,.50))],1.32,'Humidité du parement')
        calage=[]
        for o in scene.objects:
            if o.type=='MESH' and o.name.startswith(('Tour de la croisée •','Tourelle d’escalier •','Bras du transept •','Clair-étage •','Arcs-boutants •','Merveille ouest •')):
                for slot in o.material_slots:
                    if slot.name==PIERRE:
                        slot.material=pierre
                        calage.append(o.name)
        bilan['parements']=calage
        ob=d.objects.get('Tourelle d’escalier • fût, corniche et cône')
        if ob and pierre.name in ob.material_slots:
            bas=pierre.copy()
            bas.name='Tourelle • soubassement humide'
            bs=next(n for n in bas.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            multiplier(bas.node_tree,bs.inputs['Base Color'],(.67,.68,.71),'Sous le glacis')
            ob.data.materials.append(bas)
            k=ob.material_slots.find(pierre.name)
            n=0
            for f in ob.data.polygons:
                if f.material_index==k and (ob.matrix_world@f.center).z<92.2:
                    f.material_index=len(ob.material_slots)-1
                    n+=1
            bilan['faces_granit_bas']=n
    scene[VERSION]=True
    return bilan
