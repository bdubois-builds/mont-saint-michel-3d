"""Raccords d'atlas vus depuis le nord et l'ouest. Affectations seules, sans toucher aux UV."""
import bpy
import math
import numpy as np
from mathutils import Vector

BAIES = 'Les trois baies • banquettes, embrasures et pierres de taille'
SCAN = 'Merveille'
ABB = 'Abbatiale'
TRIB = 'Tribunes et bâtiments monastiques'
MARQUE = 'msm_drone_fin_atlas'


def _matiere(source,nom,ardoise=False):
    """Réutiliser les cartes incorporées avec une projection métrique en boîte.

    Le dépliage d'origine renvoie à la photo du drone. Il doit rester intact.
    La projection ne dépend donc ni des îlots de l'atlas ni de leurs tangentes.
    """
    m = bpy.data.materials[source].copy()
    m.name = nom
    nodes,liens = m.node_tree.nodes,m.node_tree.links
    tc = next(n for n in nodes if n.type=='TEX_COORD' and n.outputs['UV'].is_linked)
    bs = next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    def noeud(typ,ref,x,y):
        n = nodes.new('ShaderNode'+typ)
        n.location = ref.location+Vector((x,y))
        return n
    pos = noeud('NewGeometry',tc,-695,0)
    centre = noeud('VectorMath',tc,-490,0)
    centre.operation = 'SUBTRACT'
    centre.inputs[1].default_value = (-14.,26.96,78.36)
    tourner = noeud('VectorRotate',tc,-285,0)
    tourner.rotation_type = 'Z_AXIS'
    tourner.inputs['Angle'].default_value = -math.atan2(.102,.994)
    echelle = noeud('VectorMath',tc,-72,0)
    echelle.operation = 'MULTIPLY'
    w,h = m['msm_motif_metres']
    echelle.inputs[1].default_value = (1/w,1/w,1/h)
    liens.new(pos.outputs['Position'],centre.inputs[0])
    liens.new(centre.outputs[0],tourner.inputs['Vector'])
    liens.new(tourner.outputs[0],echelle.inputs[0])
    for cible in [l.to_socket for l in tc.outputs['UV'].links]:
        liens.new(echelle.outputs[0],cible)
    nodes.remove(tc)
    for n in nodes:
        if n.type=='TEX_IMAGE':
            n.projection='BOX'
            n.projection_blend=.09
    # Ne pas interpréter une normale tangente dans le repère des anciens UV.
    # Le granit emploie sa profondeur incorporée, le schiste sa luminance.
    normal = next(n for n in nodes if n.type=='NORMAL_MAP')
    normale = normal.inputs['Color'].links[0].from_node
    nodes.remove(normal)
    if not any(p.is_linked for p in normale.outputs):
        nodes.remove(normale)
    motif = 'ardoise_couleur' if ardoise else 'Mont • profondeur relative'
    carte = next(n for n in nodes if n.type=='TEX_IMAGE' and n.image.name.startswith(motif))
    relief = noeud('Bump',bs,-285,-820)
    relief.inputs['Strength'].default_value = .38
    relief.inputs['Distance'].default_value = .012 if ardoise else .023
    liens.new(carte.outputs['Color'],relief.inputs['Height'])
    liens.new(relief.outputs['Normal'],bs.inputs['Normal'])
    return m


def _indices(me):
    mi = np.empty(len(me.polygons),'i4')
    me.polygons.foreach_get('material_index',mi)
    return mi


def _zones(o,repere):
    me = o.data
    t = np.array(repere.inverted() @ o.matrix_world)
    a = np.empty((len(me.polygons),3),'f4')
    me.polygons.foreach_get('center',a.ravel())
    x,y,z = (a @ t[:3,:3].T+t[:3,3]).T
    mi = _indices(me)
    atlas = np.isin(mi,[i for i,m in enumerate(me.materials) if m and
                        m.name.startswith('Granite, ardoise et jardins')])
    # Ne pas retoucher les versants déjà repris, ni les zones exclues par
    # les modificateurs du relevé. Les masques du projet sont par face.
    for att in me.attributes:
        if att.domain=='FACE' and att.data_type=='BOOLEAN' and not att.name.startswith('.'):
            v = np.empty(len(mi),'?')
            att.data.foreach_get('value',v)
            atlas &= ~v
    if o.name==SCAN:
        # Merlons et allège, raccord sous la poivrière, extrémité du
        # contre-mur du cloître, puis retour du côté de la terrasse.
        return {
            'créneaux':atlas&(x>=16.96)&(x<51.56)&(y>9.30)&(y<11.18)&(z>6.23)&(z<9.19),
            'sous la tourelle':atlas&(x>14.265)&(x<16.96)&(y>9.6)&(y<12.17)&(z>-.25)&(z<11.46),
            'angle nord-ouest':atlas&(x>-13.62)&(x< -11.05)&(y>10.75)&(y<11.65)&(z>3.61)&(z<6.81),
            'retour ouest':atlas&(x> -14.52)&(x< -13.18)&(y> -9.75)&(y< -7.26)&(z>4.26)&(z<7.88)
        }
    if o.name==BAIES:
        # Seul le plan de mortier donnant sur ce retour est apparent. Les
        # vitrages, colonnes et parois côté jardin gardent leur matériau.
        me.polygons.foreach_get('normal',a.ravel())
        face = (mi==me.materials.find('Mortier de pose à la chaux'))
        return {'fond du retour':face&(a[:,0]<-.99)&(x< -13.69)&(y< -6.99)&(y> -7.14)}
    # Reste d'atlas à la jonction des versants derrière le pignon sud.
    raccord = atlas&(x> -19.53)&(x< -9.29)&(y> -12.69)&(y< -9.55)&(z>4.94)&(z<7.99)
    me.polygons.foreach_get('normal',a.ravel())
    pente = (a[:,2]>.35)
    return {'pente':raccord&pente, 'flanc':raccord&~pente}


def appliquer():
    d = bpy.context.scene.objects
    if d[SCAN].get(MARQUE):
        return {}
    repere = d[BAIES].matrix_world
    pierre = _matiere('Village  •  Moellons de granit','Merveille • granit des raccords nord et ouest')
    ardoise = _matiere('Village  •  Ardoises bleu foncé','Merveille • ardoises derrière le pignon sud',True)
    bilan = {}
    for nom in (SCAN,BAIES,ABB,TRIB):
        me = d[nom].data
        mi = _indices(me)
        compte = bilan[nom] = {}
        for cle,sel in _zones(d[nom],repere).items():
            compte[cle] = int(sel.sum())
            if not compte[cle]:
                continue
            mat = ardoise if cle=='pente' else pierre
            if mat.name not in me.materials:
                me.materials.append(mat)
            mi[sel] = me.materials.find(mat.name)
        me.polygons.foreach_set('material_index',mi)
        me.update()
    d[SCAN][MARQUE] = True
    return bilan
