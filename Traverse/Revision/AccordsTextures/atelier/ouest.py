"""Façade de la Merveille. Harmonisation locale du granit, sans reprise des volumes."""
import bpy
from mathutils import Vector

FACADE = "Merveille ouest • Chevaliers et arcades sur la mer"
DETAILS = tuple("Merveille occidentale • "+n for n in (
    "Triplet sur la baie", "Grande verrière des Chevaliers", "Assises du cloître"))
TAILLE = "Croisée • granite gris brun et lichens"
MUR = "Village  •  Moellons de granit"
MARQUE = "msm_accord_occident_v1"


def _noeud(mat, genre, etiquette):
    return next(n for n in mat.node_tree.nodes if n.type == genre and n.label == etiquette)


def _gamme(mat, nom, teintes):
    rampe = _noeud(mat, 'VALTORGB', nom).color_ramp
    assert len(rampe.elements) == len(teintes)
    for point, rgb in zip(rampe.elements, teintes):
        point.color = (*rgb, 1.)


def _granit(source, taille):
    mat = source.copy()
    mat.name = "Merveille occidentale • " + ("Granit des baies et assises" if taille else
                                            "Moellons de la salle des Chevaliers")
    module = .84 if taille else 2.72
    mat['msm_motif_metres'] = [module, module]
    # Les deux matières du maître emploient les mêmes bruits de pluie en
    # coordonnées mondiales. Unifier la courbe sans changer les cartes de relief.
    _gamme(mat, "Zones sombres sous la pluie", (
        (.402,.409,.390),(.632,.636,.606),(.948,.946,.919),(1.062,1.055,1.033)))
    for nom, quantite in (("Lichen clair",.363),("Lichen ocre",.227)):
        _noeud(mat,'MAP_RANGE',nom).inputs['To Max'].default_value = quantite
    _noeud(mat,'MIX_RGB','Ocres').inputs[2].default_value = (.328,.232,.102,1.)
    if taille:
        # Différences de bloc à bloc. L'ancien nuage ocre traversait plusieurs
        # fois chaque assise. Conserver le mica et la rugosité photographiés.
        _noeud(mat,'TEX_NOISE','Veines et dépôts').inputs['Scale'].default_value = .79
        _gamme(mat, "Gris et ocres du parement", (
            (.55,.554,.557),(.835,.841,.856),(.965,.955,.962),
            (.90,.837,.765),(.61,.537,.474)))
        _gamme(mat, "Patine irrégulière", (
            (.532,.539,.554),(.769,.784,.836),(.849,.833,.814),(.957,.952,.94)))
    else:
        # La pluie a la même phase sur les moellons, avec une atténuation
        # moins forte. Le relief des joints de mortier reste propre à ce mur.
        nt = mat.node_tree
        position = next(n for n in nt.nodes if n.type == 'NEW_GEOMETRY')
        humidite = nt.nodes.new('ShaderNodeTexNoise')
        humidite.label = 'Humidité du parement'
        humidite.location = (-425,-1220)
        humidite.inputs['Scale'].default_value = 1.32
        humidite.inputs['Detail'].default_value = 4.3
        humidite.inputs['Roughness'].default_value = .66
        patine = nt.nodes.new('ShaderNodeValToRGB')
        patine.label = 'Patine des moellons'
        patine.location = (-179,-1220)
        a,b = patine.color_ramp.elements
        a.position,b.position = .25,.73
        a.color,b.color = (.747,.756,.765,1),(.987,.981,.982,1)
        facteur = nt.nodes.new('ShaderNodeMixRGB')
        facteur.location = (129,-1220)
        facteur.blend_type = 'MULTIPLY'
        facteur.inputs[0].default_value = 1.
        cible = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color']
        nt.links.new(position.outputs['Position'],humidite.inputs['Vector'])
        nt.links.new(humidite.outputs['Fac'],patine.inputs['Fac'])
        nt.links.new(cible.links[0].from_socket,facteur.inputs[1])
        nt.links.new(patine.outputs['Color'],facteur.inputs[2])
        nt.links.new(facteur.outputs[0],cible)
    return mat


def _raccords(me, couche, mat_taille, mat_mur):
    # Les pierres d'angle tournent sur la face avant des deux contreforts.
    # Conserver l'abscisse de l'arête commune puis développer chaque retour.
    axe = Vector((.102,-.994,0.)).normalized()
    mer = Vector((axe.y,-axe.x,0.))
    origine = Vector((-14.,26.96,0.))
    retours = glacis = 0
    for p in me.polygons:
        if p.index < 8511:
            continue
        m = me.materials[p.material_index]
        if m == mat_mur and abs(p.normal.dot(axe)) > .999:
            module = m['msm_motif_metres'][0]
            signe = 1 if p.normal.dot(axe)>0 else -1
            front = max((me.vertices[i].co-origine).dot(mer) for i in p.vertices)
            for j in p.loop_indices:
                q = me.vertices[me.loops[j].vertex_index].co - origine
                couche[j].uv = ((q.dot(axe)+signe*(front-q.dot(mer)))/module,q.z/module)
            retours += 1
        if m == mat_taille and .80 < p.normal.z < .95:
            # Vraie longueur du rampant, au lieu de sa projection horizontale.
            module = m['msm_motif_metres'][0]
            pente = p.normal.cross(axe).normalized()
            for j in p.loop_indices:
                q = me.vertices[me.loops[j].vertex_index].co - origine
                couche[j].uv = (q.dot(axe)/module,q.dot(pente)/module)
            glacis += 1
    assert (retours,glacis) == (4,2)
    return retours,glacis


def appliquer():
    scene = bpy.context.scene
    facade = scene.objects[FACADE]
    if facade.get(MARQUE):
        return {'deja_applique': True}
    objets = [facade, *(scene.objects[n] for n in DETAILS)]
    assert len(facade.data.polygons) == 8529
    assert all(o.data.users == 1 and o.data.uv_layers.active for o in objets)
    taille,mur = (facade.data.materials[n] for n in (TAILLE,MUR))
    copies = {taille:_granit(taille,True),mur:_granit(mur,False)}
    compte = {m.name:0 for m in copies.values()}
    for ob in objets:
        me = ob.data
        couche = me.uv_layers.active.data
        rapports = {}
        for i,mat in enumerate(me.materials):
            if mat in copies:
                copie = copies[mat]
                rapports[i] = mat['msm_motif_metres'][0] / copie['msm_motif_metres'][0]
                me.materials[i] = copie
        for p in me.polygons:
            if p.material_index not in rapports:
                continue
            facteur = rapports[p.material_index]
            for j in p.loop_indices:
                couche[j].uv *= facteur
            compte[me.materials[p.material_index].name] += 1
        if ob == facade:
            retours,glacis = _raccords(me,couche,copies[taille],copies[mur])
        me.update()
    facade[MARQUE] = True
    return dict(faces=compte, retours=retours, glacis=glacis, objets=len(objets))
