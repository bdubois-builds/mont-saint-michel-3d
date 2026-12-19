"""Retrait progressif des rameaux du côté du passage, après déformation au vent.

La géométrie du modèle planté, ses matériaux et les clés de brise restent
partagés. Une collection privée porte le modificateur du seul sujet concerné.
"""
import bpy
from mathutils import Matrix,Vector


def guider(enfant,mat,centre,n,depart,garde,haut,relever=0):
    """Monter un champ de réduction continue à dérivée positive.

    u est l'avancée d'un rameau au-delà du plan de taille, du tronc vers
    le passage. La nouvelle avancée u / sqrt(1 + (u/k)²) reste inférieure
    à k et tend vers u à la naissance de la branche. Le profil s'efface
    progressivement au-dessus de la hauteur de passage.
    """
    t=bpy.data.node_groups.new('V62 • Relèvement des branches basses','GeometryNodeTree')
    for sens in ('INPUT','OUTPUT'):
        t.interface.new_socket(name='Géométrie',in_out=sens,socket_type='NodeSocketGeometry')
    def ajouter(code,x,y,nom):
        q=t.nodes.new(code)
        q.location=(x,y);q.label=nom
        return q
    def connecter(entree,val):
        if isinstance(val,bpy.types.NodeSocket):t.links.new(val,entree)
        else:entree.default_value=val
    geo=ajouter('NodeGroupInput',1240,290,'Brise et feuillage')
    pos=ajouter('GeometryNodeInputPosition',-1140,0,'Position locale').outputs[0]
    def calc(op,x,y,a,b,label):
        q=ajouter('ShaderNodeMath',x,y,label);q.operation=op
        connecter(q.inputs[0],a);connecter(q.inputs[1],b)
        return q.outputs[0]
    def mes(v,y,label):
        q=ajouter('ShaderNodeVectorMath',-915,y,label);q.operation='DOT_PRODUCT'
        connecter(q.inputs[0],pos);connecter(q.inputs[1],mat.to_3x3().transposed()@v)
        return q.outputs['Value']
    n=Vector(n);origine=mat.translation-Vector(centre)
    d=mes(n,35,'Distance au passage')
    if relever:
        # Relever les houppiers surplombant la voie. Ils sont déjà séparés du sol.
        # La transition latérale s'annule avant le fût et la transition verticale
        # s'achève plus haut que la flèche maximale, sans inversion des faces.
        bord=ajouter('ShaderNodeMapRange',500,60,'Relèvement en rive')
        bord.interpolation_type='SMOOTHERSTEP'
        bord.clamp=True
        for i,val in enumerate([d,garde-origine.dot(n),depart-origine.dot(n),relever,0.]):connecter(bord.inputs[i],val)
        a=bord.outputs[0]
        if depart<1.:
            # Au rocher de l’Avancée, la souche jouxte le passage. Limiter
            # le relèvement aux branches qui ont quitté l’axe du tronc.
            x=mes(Vector((1,0,0)),570,'Est du tronc')
            y=mes(Vector((0,1,0)),355,'Nord du tronc')
            xx=calc('MULTIPLY',-700,570,x,x,'Écart est')
            yy=calc('MULTIPLY',-700,355,y,y,'Écart nord')
            rr=calc('ADD',-490,490,xx,yy,'Rayon au carré')
            r=calc('SQRT',-280,490,rr,0,'Rayon autour du tronc')
            bois=ajouter('ShaderNodeMapRange',-65,490,'Protection du fût')
            bois.interpolation_type='SMOOTHSTEP';bois.clamp=True
            for i,val in enumerate([r,.43,1.22,0.,1.]):connecter(bois.inputs[i],val)
            a=calc('MULTIPLY',785,375,a,bois.outputs[0],'Dégager la couronne')
    else:
        k=depart-garde
        assert k>0
        u=calc('SUBTRACT',-700,80,depart-origine.dot(n),d,'Avancée')
        u=calc('MAXIMUM',-485,80,u,0.,'Épargner le tronc')
        a=calc('DIVIDE',-270,80,u,k,'Distance disponible')
        a=calc('MULTIPLY',-55,80,a,a,'Profil')
        a=calc('ADD',160,80,a,1.,'Continuité')
        a=calc('SQRT',375,80,a,0.,'Courbure')
        a=calc('DIVIDE',590,80,u,a,'Avancée conservée')
        a=calc('SUBTRACT',805,80,u,a,'Réduction')
    d=mes(Vector((0,0,1)),-320,'Altitude du rameau')
    att=ajouter('ShaderNodeMapRange',790,-210,'Transition vers la cime')
    att.interpolation_type='SMOOTHERSTEP'
    att.clamp=True
    for i,val in enumerate([d,haut-origine.z,haut+max(1.28,2.1*relever)-origine.z,1.,0.]):connecter(att.inputs[i],val)
    a=calc('MULTIPLY',1025,80,a,att.outputs[0],'Retrait')
    vec=ajouter('ShaderNodeVectorMath',1240,20,'Retour au repère local');vec.operation='SCALE'
    connecter(vec.inputs[0],mat.to_3x3().inverted()@(Vector((0,0,1)) if relever else n));connecter(vec.inputs['Scale'],a)
    q=ajouter('GeometryNodeSetPosition',1460,240,'Port des branches')
    connecter(q.inputs['Geometry'],geo.outputs[0]);connecter(q.inputs['Offset'],vec.outputs[0])
    sortie=ajouter('NodeGroupOutput',1660,240,'Arbre')
    connecter(sortie.inputs[0],q.outputs[0])
    mod=enfant.modifiers.new(name='V62 • Dégagement piéton',type='NODES')
    mod.node_group=t

# Origine de la coupe sur la voie, normale vers le sujet, plan de reprise,
# limite en rive, hauteur de transition et relèvement éventuel (m).
SECTEURS={
    'Arbre • terrasses du sud-est • 003':('w35969720',(16.467,-73.628,34.6467),(.390,-.921,0),2.32,.70,2.30,0),
    'Feuillu • port bas 075':('w41669745',(-31.155,-63.0727,38.055),(-.137,.991,0),2.54,.76,2.40,0),
    'Arbre • rocher au-dessus de l’Avancée • 009':('w948335745',(3.0179,-88.3753,29.1894),(.336,-.942,0),.98,.47,2.19,.78),
    'Arbre • terrasses du sud-est • 007':('w948342896',(40.492,-62.2277,35.0313),(-.957,-.29,0),1.98,.88,2.28,1.09),
    'Feuillu • port bas 205':('w949712906',(-83.0751,9.0977,56.8036),(.386,.922,0),1.84,.66,2.38,0),
}

def construire(a):
    fiche={}
    for i,(nom,(voie,centre,n,depart,garde,haut,relever)) in enumerate(SECTEURS.items()):
        o=a.local(nom)
        source=o.instance_collection
        assert not source.children and len(source.objects)==1
        original=source.objects[0]
        assert original.type=='MESH' and not original.modifiers and not original.parent
        col=bpy.data.collections.new('V62 • Surplomb '+voie)
        col.instance_offset=source.instance_offset
        copie=original.copy()
        copie.name='V62 • '+original.name+' • '+str(i+1)
        col.objects.link(copie)
        o.instance_collection=col
        m=o.matrix_world@Matrix.Translation(-col.instance_offset)@copie.matrix_world
        guider(copie,m,centre,Vector(n).normalized(),depart,garde,haut,relever)
        assert copie.data==original.data
        fiche[voie]=dict(sujet=nom,origine=list(m.translation),coupe=centre,
                          mode='relèvement' if relever else 'retrait latéral',
                          relèvement_m=relever,retrait_limite_m=None if relever else garde)
    return dict(points=[q['coupe'] for q in fiche.values()],sujets=fiche)
