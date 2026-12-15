"""Teinte par carreau du verre roman, contrôle du jour direct dans la nef.

Les chemins diffus de la scène d'origine et la géométrie des ouvertures
sont indépendants de la lumière du jour présentée à l'observateur.
"""
import bpy

NOM='Verre soufflé • grisaille romane • '
MARQUE='msm_grisaille_soufflee_v1'


def affiner(m):
    if m.get(MARQUE):return {'déjà fait':True}
    t=m.node_tree
    def noeud(typ,nom,x,y):
        n=t.nodes.new('ShaderNode'+typ)
        n.label=nom;n.location=(x,y)
        return n
    def att(val,s):
        if isinstance(val,bpy.types.NodeSocket):t.links.new(val,s)
        else:s.default_value=val
    def cherche(s):return next(o for o in t.nodes if o.label==s)
    def calc(op,u,v,nom,x,y):
        n=noeud('Math',nom,x,y);n.operation=op
        att(u,n.inputs[0]);att(v,n.inputs[1]);return n.outputs[0]
    e=cherche('Jour diffus à travers les carreaux')
    jour=e.inputs['Strength'].links[0].from_socket
    assert jour.node==t.nodes['Math.015']
    # Le calcul des deux diagonales suit le repère local du vitrail.
    assert all(abs(t.nodes[k].inputs[1].default_value-7.65)<1.e-5 for k in ('Math.002','Math.007'))
    assert all(abs(t.nodes[k].inputs[1].default_value-.048)<1.e-5 for k in ('Math.004','Math.009'))
    x,y=e.location
    origine=cherche('Un échantillon par losange')
    objet=noeud('ObjectInfo','Variation entre travées',x-1770,y+1200)
    att(objet.outputs['Random'],origine.inputs[2])
    grain=cherche('Inclusions du verre soufflé').outputs['Value']
    ondulation=t.nodes.get('Noise Texture').outputs['Fac']
    # Couleurs du jour atténué. A056 et A093 montrent de légères
    # inflexions bleu-vert, avec de rares carreaux de teinte plus chaude.
    pal=noeud('ValToRGB','Verre grisé • jour de la nef',x-1080,y+1020)
    att(grain,pal.inputs[0])
    teintes=[(0.,(.49,.66,.74,1.)),(.15,(.55,.70,.76,1.)),
             (.48,(.685,.795,.814,1.)),(.73,(.84,.92,.985,1.)),
             (.90,(.81,.89,.90,1.)),(1.,(.858,.818,.70,1.))]
    cr=pal.color_ramp
    cr.elements[0].color=teintes[0][1]
    cr.elements[1].color=teintes[-1][1]
    for a,c in teintes[1:-1]:cr.elements.new(a).color=c
    att(pal.outputs[0],e.inputs[0])
    # Une modulation fine superposée au verre irrégulier. La différence
    # d'épaisseur module la lumière en gardant la coupure des plombs.
    air=calc('MULTIPLY',ondulation,.30,'Bulles et épaisseur',x-1020,y+610)
    dilution=calc('ADD',air,.724,'Lumière filtrée',x-792,y+633)
    flux=calc('MULTIPLY',jour,dilution,'Transmission visible côté nef',x-522,y+630)
    att(flux,e.inputs['Strength'])
    # Conserver le reflet et la transmission filtrée du projet. Une même
    # cellule de verre commande la nuance des deux côtés.
    patine=cherche('Verre fumé et reflets du ciel').color_ramp
    for i,v in enumerate([(.028,.04,.052,1.),(.057,.072,.081,1.),(.087,.091,.085,1.)]):
        patine.elements[i].color=v
    m[MARQUE]=True
    return {'jour':teintes,'amplitude_relative':[.724,1.024],'diagonales_par_m':7.65,
            'epaisseur_plomb_procedural_mm':round(.048/7.65/(1.+.84**2)**.5*1000,3)}


def appliquer():
    return {k:affiner(bpy.data.materials[NOM+k])for k in ('nord','sud','ouest')}
