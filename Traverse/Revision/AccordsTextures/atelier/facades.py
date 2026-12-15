"""Merveille, toit du réfectoire et haut des arcs-boutants. Changements locaux."""
from mathutils import Vector
import bpy,numpy as np
import controle

ID='msm_accords_merveille'
MER=['Merveille','Merveille • réfectoire et salle des Hôtes','Merveille • salle des Chevaliers',
     'Merveille ouest • Pignon nord','Merveille ouest • Pignon sud']
PIGNON='Pignon du réfectoire • oculus, tourelle et cheminées'
GRIS='Chevet • oxydes et lichen doré'
BOIS='Bardeaux gris • efflorescences et lichens'

def reperer(m):
    return {n.label:n for n in m.node_tree.nodes if n.label}
def local(source,nom):
    copie=source.copy()
    copie.name=nom
    return copie
def sortie(m,saturation,valeur,nom):
    nt=m.node_tree
    b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    a=b.inputs['Base Color']
    n=nt.nodes.new('ShaderNodeHueSaturation')
    n.label=nom
    n.location=(b.location.x,b.location.y+220)
    b.location.x+=230
    n.inputs['Saturation'].default_value=saturation
    n.inputs['Value'].default_value=valeur
    nt.links.new(a.links[0].from_socket,n.inputs['Color'])
    nt.links.new(n.outputs[0],a)
    return n

def triangles(m):
    # Préserver les deux bords qui rejoignent les faces 192790 et 192794.
    # Développer la pointe commune 94042 dans la même orientation que l'atlas.
    uv=m.uv_layers.active
    faces=[m.polygons[k] for k in (39957,39964)]
    assert [p.vertices[:] for p in faces]==[(103512,103504,94042),(103512,94042,103498)]
    u={v:np.array(uv.data[l].uv)for p in faces for v,l in zip(p.vertices,p.loop_indices)}
    origine=u[103512]
    A=np.array([u[i]-origine for i in [103504,103498]])
    ancienne=u[94042]-origine
    def doubles(p):
        return np.array([A[0,0]*p[1]-A[0,1]*p[0],p[0]*A[1,1]-p[1]*A[1,0]])
    avant=doubles(ancienne)
    assert np.sign(avant[0])==np.sign(avant[1])
    # Conserver la direction du bord partagé. Agrandir uniquement la très
    # petite composante écrasée par la quantification du relevé d'origine.
    but=np.maximum(3.6e-11,np.abs(avant))*np.sign(avant)
    inv=np.array([[-A[0,1],A[0,0]],[A[1,1],-A[1,0]]])
    nouvelle=np.linalg.solve(inv,but)
    decal=float(np.linalg.norm(nouvelle-ancienne))
    echelle=max(m.materials[1].node_tree.nodes.get('Image Texture').image.size) if m.materials[1].node_tree.nodes.get('Image Texture') else max(next(n.image for n in m.materials[1].node_tree.nodes if n.type=='TEX_IMAGE').size)
    assert decal*echelle<.35
    for p in faces:
        for l,i in zip(p.loop_indices,p.vertices):
            if i==94042:uv.data[l].uv=origine+nouvelle
    m.update()
    apres=doubles(np.array(uv.data[faces[0].loop_indices[2]].uv)-origine)
    assert (np.sign(avant)==np.sign(apres)).all()and min(abs(apres))>2.e-11
    return dict(faces=[p.index for p in faces],aire_m2=sum(p.area for p in faces),
        decalage_pixel=decal*echelle,avant_uv=(abs(avant)*.5).tolist(),apres_uv=(abs(apres)*.5).tolist())

def parements(s):
    copies={}
    bilan={}
    for nom in MER:
        o=s.objects[nom]
        for slot in o.material_slots:
            mat=slot.material
            if not mat or mat.name not in ('Village  •  Moellons de granit','Village  •  Moellons et joints de sable',
                              'Merveille • granit des raccords nord et ouest','Village  •  Pierre taillée'):continue
            if mat.name not in copies:
                taille=mat.name.endswith('Pierre taillée')
                m=local(mat,'Accord nord • '+mat.name.split('•')[-1].strip())
                labels=reperer(m)
                # Redonner de la lisibilité aux assises au nord sans effacer les coulures.
                if 'Zones sombres sous la pluie' in labels:
                    ramp=labels['Zones sombres sous la pluie'].color_ramp
                    for pt in ramp.elements:
                        pt.color=tuple(.84*v+.16 for v in pt.color[:3])+(1.,)
                if 'Lichen ocre'in labels:labels['Lichen ocre'].inputs['To Max'].default_value*=.82
                touche=sortie(m,.90 if taille else .93,1.055 if taille else 1.09,'Nuance des façades sur la baie')
                if not taille:
                    nt=m.node_tree
                    gain=nt.nodes.new('ShaderNodeGamma')
                    gain.label='Contraste des joints à distance'
                    gain.location=(touche.location.x-212,touche.location.y+152)
                    gain.inputs[1].default_value=.95
                    nt.links.new(touche.inputs['Color'].links[0].from_socket,gain.inputs[0])
                    nt.links.new(gain.outputs[0],touche.inputs['Color'])
                copies[mat.name]=m
            slot.link='OBJECT'
            slot.material=copies[mat.name]
            bilan.setdefault(nom,[]).append(slot.material.name)
    return bilan

def baies_basses(s):
    # Les baies devant un fond sans salle visible utilisent le même verre
    # de représentation que le retour ouest. Les grisailles sont distinctes.
    vitre=bpy.data.materials['Cloître • reflets des vitrages côté mer']
    ancien=bpy.data.materials['L’atelier • vitre']
    def etat(mat):
        bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        return {k:round(bs.inputs[k].default_value,4)for k in ('Metallic','Roughness','Transmission Weight','Alpha','Emission Strength')}
    m=etat(vitre)
    assert m['Emission Strength']==m['Transmission Weight']==0 and m['Alpha']==1
    modifie={}
    for nom,nb in zip(MER[1:3],(306,516)):
        o=s.objects[nom]
        i=next(i for i,v in enumerate(o.material_slots)if v.material==ancien)
        compte=sum(f.material_index==i for f in o.data.polygons)
        assert compte==nb
        o.material_slots[i].link='OBJECT'
        o.material_slots[i].material=vitre
        modifie[nom]=compte
    return dict(source=ancien.name,cible=vitre.name,avant=etat(ancien),apres=m,faces=modifie)

def couvertures(s):
    p=s.objects[PIGNON]
    slot=p.material_slots['Réfectoire • ardoises à pureau décalé']
    m=local(slot.material,'Accord nord • ardoises du réfectoire')
    labels=reperer(m)
    b=labels['Ardoise • 22 cm, pureau 15 cm']
    b.inputs['Color1'].default_value=(.058,.068,.084,1)
    b.inputs['Color2'].default_value=(.110,.117,.135,1)
    b.inputs['Mortar'].default_value=(.030,.038,.048,1)
    b.inputs['Mortar Size'].default_value=.0034
    labels['Nuances d’ardoise'].inputs[0].default_value=.58
    labels['Patine et efflorescences'].inputs['Scale'].default_value=.61
    slot.link='OBJECT'
    slot.material=m
    bois=local(bpy.data.materials[BOIS],'Accord du préau • bardeaux exposés')
    for n in bois.node_tree.nodes:
        if n.type!='VALTORGB':continue
        ramp=n.color_ramp.elements
        if len(ramp)==2 and abs(ramp[0].position-.334)<.01:
            ramp[1].position=.375
            ramp[1].color=(.67,.67,.67,1.)
        if len(ramp)==3:
            for k in ramp:
                r,g,b,_=k.color
                k.color=(r*.98,g*.996,b*1.18,1)
    for face in ('nord','sud','est','ouest'):
        o=s.objects['Essentes, noue et rive • '+face]
        t=o.material_slots[BOIS]
        t.link='OBJECT'
        t.material=bois
    return dict(ardoise_m=[.22,.15],toitures_galerie=4,ardoises=m.name,bois=bois.name)

def chevet(s):
    # Le lichen jaune est localement marqué sur les glacis et les parties
    # saillantes. Ne pas appliquer la même intensité aux parements verticaux.
    source=bpy.data.materials[GRIS]
    mat=local(source,'Arcs-boutants • pierre grise et lichens des glacis')
    nt=mat.node_tree
    labels=reperer(mat)
    cal=labels['Humidité du parement']
    cal.inputs[0].default_value=.56
    pt=labels['Gris et ocres du parement'].color_ramp.elements
    pt[3].color=(.915,.817,.702,1.);pt[4].color=(.562,.477,.395,1.)
    pt=labels['Patine irrégulière'].color_ramp.elements
    pt[2].color=(.78,.746,.677,1.)
    l=labels['Lichen ocre']
    def node(k,t,x,y):
        n=nt.nodes.new('ShaderNode'+k)
        n.location=(l.location.x+x,l.location.y+y)
        n.label=t
        return n
    geo=node('NewGeometry','Pente locale',-885,-1060)
    split=node('SeparateXYZ','Vers le ciel',-665,-1060)
    nt.links.new(geo.outputs['True Normal'],split.inputs[0])
    rampe=node('MapRange','Lichen sur les couronnements',-439,-1060)
    rampe.interpolation_type='SMOOTHSTEP'
    for i,v in enumerate([-.10,.66,.24,.84],1):rampe.inputs[i].default_value=v
    nt.links.new(split.outputs['Z'],rampe.inputs[0])
    nt.links.new(rampe.outputs[0],l.inputs['To Max'])
    l.inputs['From Min'].default_value=.411
    sortie(mat,.83,1.035,'Granite du chevet')
    assert all(l.is_valid for l in nt.links)
    cibles=[]
    for o in s.objects:
        if not o.name.startswith(('Arcs-boutants •','Clair-étage •','Chevet •')):continue
        for slot in o.material_slots:
            if slot.material==source:
                slot.link='OBJECT';slot.material=mat
                cibles.append(o.name)
    assert len(cibles)==23
    return dict(objets=sorted(cibles),materiau=mat.name)
def appliquer():
    s=bpy.context.scene
    if s.get(ID):return dict(deja_fait=True)
    result=dict(uv=triangles(s.objects['Merveille'].data),moellons=parements(s),
                couvertures=couvertures(s),chevet=chevet(s),verre=baies_basses(s))
    s[ID]=True
    return result
