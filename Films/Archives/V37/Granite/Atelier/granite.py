"""V37. Accorder le granite de la Dentelle et des pinacles sans toucher à la façade occidentale."""
import bpy,json
import numpy as np
CLE='Chevet • raccords V37'
SOURCE='Arcs-boutants • pierre grise et lichens des glacis'
IDENT='Dentelle V37 • granite et patine de versant'
def pierre(s):
    o=s.objects['Pinacle • E03']
    ref=o.material_slots[0].material
    assert ref.name==SOURCE
    m=ref.copy()
    m.name=IDENT
    assert m.node_tree!=ref.node_tree and not m.library
    q={n.label:n for n in m.node_tree.nodes if n.label}
    # La même position 3D pilote les dépôts à cheval sur plusieurs pierres.
    # Conserver le granite, son relief et la patine V36 des fûts. Adoucir l'ocre
    # sur le dessous des crochets et préserver les méplats exposés à la pluie.
    pente=q['Lichen sur les couronnements']
    pente.inputs['To Min'].default_value=.19
    pente.inputs['To Max'].default_value=.76
    q['Ocres'].inputs[2].default_value=(.437,.255,.059,1.)
    q['Lichen ocre'].inputs['From Min'].default_value=.414
    q['Lichen clair'].inputs['From Min'].default_value=.582
    q['Colonies de lichens'].inputs['Scale'].default_value=6.25
    assert all(l.is_valid for l in m.node_tree.links)
    pin=sorted([o for o in s.objects if o.name.startswith('Pinacle • ')],key=lambda o:o.name)
    assert len(pin)==40
    appuis=sorted(set(o['Siège'] for o in pin))
    bilan={}
    for o in pin+[s.objects[n]for n in appuis]:
        assert o.type=='MESH' and not o.library
        me=o.data
        assert not o.library
        idx=list(range(len(me.materials)))if o.name.startswith('Pinacle • ')else [0]
        avant={str(i):o.material_slots[i].material.name for i in idx}
        for j in idx:
            old=o.material_slots[j].material
            assert old.name.startswith(('Pinacles • ',SOURCE,'Chevet • oxydes et lichen doré','Abbatiale  •  Granit de la façade occidentale')),old.name
            assert old.node_tree.nodes['Image Texture'].image==ref.node_tree.nodes['Image Texture'].image
            assert tuple(old['msm_motif_metres'])[:2]==(1,1)
            # Les affectations propres aux objets passent avant les slots du maillage.
            slot=o.material_slots[j]
            slot.link='OBJECT'
            slot.material=m
            assert slot.material==m
        bilan[o.name]=avant
    bpy.context.view_layer.update()
    verifier(s,bilan)
    return bilan
def verifier(s,bilan):
    dg=bpy.context.evaluated_depsgraph_get()
    for nom,indices in bilan.items():
        o=s.objects[nom].evaluated_get(dg)
        assert all(o.material_slots[int(k)].material.name==IDENT for k in indices),nom
def appliquer(s):
    if CLE in s:return json.loads(s[CLE])
    assert 'Chevet • accords V36' in s
    import ardoises
    bilan={'pierre':pierre(s),'ardoises':ardoises.appliquer(s)}
    s[CLE]=json.dumps(bilan,ensure_ascii=False,sort_keys=True)
    return bilan
