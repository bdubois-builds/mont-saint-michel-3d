"""Faire disparaître les triangles de sable tranchés dans les deux talus à gauche de la rue."""
import bpy,numpy as np

def copier(s,t):
    """Dupliquer dans un arbre local les bruits et le relief du stabilisé du projet."""
    nodes={}
    for n in s.nodes:
        if n.type=='OUTPUT_MATERIAL':continue
        q=t.nodes.new(n.bl_idname)
        nodes[n]=q
        q.location=(n.location.x,n.location.y-2650)
        q.label=n.label
        for champ in ('operation','blend_type','noise_dimensions','voronoi_dimensions',
                      'distance','feature','normalize','data_type','interpolation_type',
                      'use_clamp','clamp','invert','noise_type'):
            if hasattr(n,champ) and not n.is_property_readonly(champ):
                setattr(q,champ,getattr(n,champ))
        for x,y in zip(n.inputs,q.inputs):
            if hasattr(x,'default_value'):y.default_value=x.default_value
    for l in s.links:
        u=nodes[l.from_node].outputs[list(l.from_node.outputs).index(l.from_socket)]
        if l.to_node not in nodes:
            sh=u
        else:
            t.links.new(u,nodes[l.to_node].inputs[list(l.to_node.inputs).index(l.to_socket)])
    return sh

def appliquer():
    o=bpy.data.objects['Versants et grève du Mont']
    m=o.data
    # Une valeur par sommet commune aux faces contiguës évite une nouvelle
    # limite franche sur l'ancienne arête. Ne pas lisser la géométrie du sol.
    def read(a,prop,n=1,typ='i'):
        f=np.empty((len(a),n),typ)
        a.foreach_get(prop,f.ravel())
        return f.squeeze()
    ids=read(m.polygons,'material_index')
    pos=read(m.vertices,'co',3,'f')
    c=read(m.polygons,'center',3,'f')
    v=read(m.loops,'vertex_index')
    f=np.repeat(np.arange(len(ids)),read(m.polygons,'loop_total'))
    a=np.bincount(v,minlength=len(pos))
    def aux_sommets(b):return np.bincount(v,b[f],minlength=len(pos))/np.maximum(a,1)
    poids=aux_sommets((ids==1).astype(float))
    start=read(m.polygons,'loop_start')
    p=np.add.reduceat(poids[v],start)/read(m.polygons,'loop_total')
    poids=.62*poids+.38*aux_sommets(p)
    x,y,z=c.T
    sel=(ids!=3)&(z>18)&(z<36)&(((x>91)&(x<107)&(y>11)&(y<34))|((x>77)&(x<88)&(y>39)&(y<53)))
    # Éviter de remplacer le dallage plat loin de ses limites.
    sel&=(p>0.0001)&(p<.9999)
    cle='Montée • gravier du talus'
    m.attributes.new(cle,'FLOAT','POINT').data.foreach_set('value',poids.astype('f'))
    base=m.materials[0].copy()
    base.name='Montée • lisière du sentier'
    nt=base.node_tree
    stabilise=copier(m.materials[1].node_tree,nt)
    out=next(q for q in nt.nodes if q.type=='OUTPUT_MATERIAL')
    naturel=out.inputs['Surface'].links[0].from_socket
    def node(kind,a,b):
        q=nt.nodes.new('ShaderNode'+kind)
        q.location=(out.location.x+a,out.location.y+b)
        return q
    mix=node('MixShader',450,-500)
    poids=node('Attribute',-590,-680)
    poids.attribute_name=cle
    geo=node('NewGeometry',-1000,-1140)
    bruit=node('TexNoise',-764,-1180)
    bruit.inputs['Scale'].default_value=6.
    bruit.inputs['Detail'].default_value=4.
    nt.links.new(geo.outputs['Position'],bruit.inputs[0])
    ecart=node('Math',-340,-985)
    ecart.operation='MULTIPLY_ADD'
    ecart.inputs[1].default_value=1.29
    ecart.inputs[2].default_value=-.645
    nt.links.new(bruit.outputs[0],ecart.inputs[0])
    somme=node('Math',-105,-682)
    somme.operation='ADD'
    nt.links.new(poids.outputs['Fac'],somme.inputs[0])
    nt.links.new(ecart.outputs[0],somme.inputs[1])
    bande=node('MapRange',117,-707)
    bande.interpolation_type='SMOOTHSTEP'
    bande.inputs[1].default_value=.29
    bande.inputs[2].default_value=.81
    nt.links.new(somme.outputs[0],bande.inputs[0])
    for k,prise in enumerate([bande.outputs[0],naturel,stabilise]):nt.links.new(prise,mix.inputs[k])
    out.location.x+=688.
    nt.links.new(mix.outputs[0],out.inputs['Surface'])
    assert all(l.is_valid for l in nt.links)
    ids[sel]=len(m.materials)
    m.materials.append(base)
    m.polygons.foreach_set('material_index',ids)
    m.update()
    return dict(terrain=o.name,faces=int(sel.sum()),matiere=base.name)
