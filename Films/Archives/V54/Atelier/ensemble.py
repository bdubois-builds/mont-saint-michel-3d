"""Retour sud-ouest de la terrasse occidentale du Mont."""
from baies import *
from palier import couverture,feuillage
from matieres import atlas_mat
from vues import soutiens,hist
from atlas import array
import json,bpy
COL='V54 • Les éperons de la terrasse occidentale'
MASQUE='V54 • Réserve du front occidental'
TERRAIN='V54 • Assise du rocher occidental'
MUR="V48 • 01 · Mur percé de la galerie"
MODIF=[soutiens[i] for i in (0,4,5,6,7)]+[MUR]
SOLS=[hist[i][0]for i in (8,70)]+["V47 • 01 · Massif sous les deux arcades"]
def selection(o):
    m=o.data;mat=np.array(o.matrix_world)
    if o.name in [MODIF[0],MUR]:
        q=local(array(m.polygons,'center',3,'f')@mat[:3,:3].T+mat[:3,3])
        u,v,z=repere(q).T
        t=.945*(u-62.305)+.327*(v+14.515)
        g=.945*(v+14.515)-.327*(u-62.305)
        if o.name==MUR:
            # Les deux pans plans sont remplacés par le retour percé du volet.
            uv=repere(local(array(m.vertices,'co',3,'f')@mat[:3,:3].T+mat[:3,3]))
            resultat=np.zeros(len(m.polygons),bool)
            for p in m.polygons:
                U,V,Z=uv[list(p.vertices)].T
                T=.945*(U-62.305)+.327*(V+14.515)
                G=.945*(V+14.515)-.327*(U-62.305)
                if T.min()>-5.24 and T.max()>-.6 and T.max()<0 and T.min()<-5.08 and G.max()<2.83:
                    resultat[p.index]=True
            assert resultat.sum()==2,resultat.sum()
            return resultat
        massif=(u>62.505)&(v<-2.15)&(v>-13.986)&(z>51.02)&(z<80.73)
        sud=(t>-4.154)&(t<3.25)&(g>-.725)&(g<5.37)&(z>63.43)&(z<80.86)
        rive=(u>64.14)&(v>-9.36)&(v<-1.816)&(z>55)&(z<79.43)
        return massif|sud|rive
    a=array(m.edges,'vertices',2)
    ids=np.arange(len(m.vertices))
    while True:
        h=ids.copy()
        np.minimum.at(h,a[:,0],ids[a[:,1]])
        np.minimum.at(h,a[:,1],ids[a[:,0]])
        if np.array_equal(h,ids):break
        ids=h[h]
    _,id=np.unique(ids,return_inverse=True)
    bas=np.full((id.max()+1,3),999.);haut=-bas.copy()
    p=repere(local(array(m.vertices,'co',3,'f')@mat[:3,:3].T+mat[:3,3]))
    np.minimum.at(bas,id,p);np.maximum.at(haut,id,p)
    # Déposer les pierres par élément entier, avant le chanfrein de la V27.
    # Le belvédère, le garde-corps et sa volée sont indépendants.
    retenir=(haut[:,1]<-2.068)&(haut[:,0]>60.555)&(bas[:,1]>-15.02)
    return retenir[id[array(m.loops,'vertex_index')[array(m.polygons,'loop_start')]]]

def ajuster(o):
    if o.data.library:
        o['V54 • origine']=o.data.name
        o.data=o.data.copy()
    assert not o.library and not o.data.library and o.data.users==1
    if not o.data.shape_keys:o.shape_key_add(name='Base',from_mix=False)
    mat=np.asarray(o.matrix_world)
    cle=o.shape_key_add(name=TERRAIN,from_mix=True)
    xy=array(cle.data,'co',3,'f')
    p=local(xy@mat[:3,:3].T+mat[:3,3])
    u,v,z=repere(p).T
    def fondu(q):
        f=np.clip(q,0.,1.)
        return f*f*(3-2*f)
    def limite(a):return np.interp(v,*zip(*a))
    if o.name==SOLS[1]:
        # Les échos sol sur les corniches ne sont pas utilisés comme relief.
        # La limite extérieure suit les coupes IGN entre les deux renforts.
        cible=limite([(-13.85,49.6),(-10.,52.45),(-9.,55.),(-8.,55.5),(-6.,56.25),(-4.,57.4),(-2.4,58.66),(-1.27,61.56)])
        cible-=np.maximum(0.,u-65.)*.48
        w=fondu((u-62.06)/1.32)*fondu((72.24-u)/3.4)*fondu((v+14.14)/2.5)*fondu((-v-.47)/1.58)
        dz=-w*fondu((z-57.15)/1.85)*np.maximum(z-cible,0.)
    elif o.name==SOLS[2]:
        # Deux aplats du massif ancien masquaient le petit volet et la couverture.
        t=.945*(u-62.305)+.327*(v+14.515)
        g=.945*(v+14.515)-.327*(u-62.305)
        choix=(t>-5.12)&(t<1.96)&(g>.49)&(g<4.37)&((abs(z-65.072)<.004)|(abs(z-65.19)<.004))
        assert choix.sum()==24,choix.sum()
        dz=np.where(choix,63.155-z,0.)
    else:
        # Ancien noyau de la terrasse qui affleurait entre les piles.
        w=(u>63.315)&(u<67.8)&(v<-2.05)&(v>-8.95)&(z>56)
        dz=-w.astype(float)*np.maximum(z-56.61,0.)
    k=abs(dz)>.0001
    assert 0<k.sum()<1200,(o.name,k.sum())
    # Décalage relatif à la base, sans appliquer deux fois les autres clés.
    ref=array(cle.relative_key.data,'co',3,'f')
    ref[k]+=dz[k,None]*np.linalg.inv(mat[:3,:3])[:,2]
    cle.data.foreach_set('co',ref.ravel());cle.value=1.;o.data.update()
    return [int(k.sum()),round(float(abs(dz).max()),3)]

def construire(s):
    assert not bpy.data.collections.get(COL)
    R.seed(540915)
    lots={}
    def lot(n):
        lots[n]=Ouvrage();return lots[n]
    appuis(lot('Blocage des éperons'),lot('Grand contrefort'),lot('Glacis et larmiers'),
           lot('Nervure de crête'),lot('Petit contrefort'),lot('Renfort oblique'),lot('Laves du renfort'))
    appui,verre,bois,fer=[lot(n)for n in ('Appuis, tableaux et claveaux','Verres','Croisées et volet','Barreaux et ferrures')]
    mur_ouest(lot('Assises de la courtine'),appui,verre,bois,fer,lot('Rejets d’eau et corniche'))
    retour(lot('Retour vers les arcades'),lot('Tables de couverture'),appui,verre,bois,fer)
    couverture(lot('Couverture du palier'),lot('Agrafes et rives de métal'))
    feuillage(lot('Lierre • rameaux'),lot('Lierre • feuillage'))
    mats=atlas_mat()
    col=bpy.data.collections.new(COL);s.collection.children.link(col)
    items=[t.shader(col,f'V54 • {i:02d} · {k}',mats)for i,(k,t)in enumerate(lots.items(),1)]
    travaux={}
    for n in MODIF:
        o=s.objects[n];sel=selection(o)
        assert sel.any(),n
        liberer(o,sel)
        travaux[n]=int(sel.sum())
    for n in SOLS:travaux[n]=ajuster(s.objects[n])
    print('Reprises',travaux,'pièces',sum(i[3]for i in items))
    from solides import controle
    for o in col.objects:controle(o,o.data)
    return items,travaux
NOMS=19

def liberer(o,selection):
    """Attribut de face réversible, conservé dans les branches du graphe existant."""
    # Certains éléments anciens peuvent être liés à la bibliothèque commune.
    # Une copie locale conserve leurs faces originales et autorise l'attribut local.
    if o.data.library:
        o['V54 • origine']=o.data.name
        o.data=o.data.copy()
    m=o.data
    assert m.users==1 and not o.library and not m.library and MASQUE not in m.attributes
    a=m.attributes.new(MASQUE,'BOOLEAN','FACE')
    a.data.foreach_set('value',np.ascontiguousarray(selection,dtype=bool));m.update()
    arbre=bpy.data.node_groups.get(MASQUE)
    if arbre is None:
        arbre=bpy.data.node_groups.new(MASQUE,'GeometryNodeTree')
        for nom,sens in [('Entrée','INPUT'),('Parement conservé','OUTPUT')]:
            arbre.interface.new_socket(name=nom,in_out=sens,socket_type='NodeSocketGeometry')
        entree=arbre.nodes.new('NodeGroupInput');entree.location=(-530,70)
        sortie=arbre.nodes.new('NodeGroupOutput');sortie.location=(170,70)
        nom=arbre.nodes.new('GeometryNodeInputNamedAttribute');nom.location=(-510,-80)
        nom.data_type='BOOLEAN';nom.inputs['Name'].default_value=MASQUE
        retire=arbre.nodes.new('GeometryNodeDeleteGeometry');retire.location=(-155,60);retire.domain='FACE'
        l=arbre.links.new;l(entree.outputs[0],retire.inputs['Geometry']);l(nom.outputs[0],retire.inputs['Selection']);l(retire.outputs[0],sortie.inputs[0])
    o.modifiers.new(MASQUE,'NODES').node_group=arbre
    if o.name!=MODIF[0]:o.modifiers.move(len(o.modifiers)-1,0)
