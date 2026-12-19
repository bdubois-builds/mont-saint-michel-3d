"""Restitution de la façade des anciennes infirmeries et de son glacis."""
import bpy,json
from atlas import array
from vues import hist,voisins
from lancettes import *
from appui import *
from retour import loge
from verdure import racines
from retombees import raccord
from glacis import tapis,assise,cote,gauche,droite
from matieres import atlas_mat
COL='V55 • Les trois lancettes et le glacis du Poulain'
MASQUE='V55 • Dégagement des infirmeries'
TERRAIN='V55 • Lit des moellons de pente'
def lot47(j):return next(n for n in voisins if n.startswith(f'V47 • {j:02} ·'))
MODIF=[hist[7][0],hist[5][0]]+[lot47(i) for i in (1,2,13,14,15,16)]
SOLS=[hist[70][0]]
def coords(o,pts):
    m=np.asarray(o.matrix_world)
    return local(pts@m[:3,:3].T+m[:3,3])
def ilots(v,t):
    # Certaines pierres de V47 ont un jeu de sommets distinct pour chaque face.
    # Les souder par position uniquement pour sélectionner la pièce entière.
    _,c=np.unique(v,axis=0,return_inverse=True)
    c=c.ravel()
    a,b=c[t[:,:2]].T
    d=c[t[:,2]]
    n=c.max()+1;u=np.arange(n)
    i=np.r_[a,b];j=np.r_[b,d]
    while True:
        h=u.copy()
        np.minimum.at(u,i,h[j]);np.minimum.at(u,j,h[i]);u=u[u]
        if np.array_equal(u,h):break
    q,g=np.unique(u[c],return_inverse=True)
    g=g.ravel()
    A=np.full((len(q),3),np.inf);B=-A
    np.minimum.at(A,g,v);np.maximum.at(B,g,v)
    return A,B,g


def selection(o):
    m=o.data
    x,y,z=coords(o,array(m.polygons,'center',3,'f')).T
    d=-y
    if o.name==MODIF[0]:
        mur=(x>-44.944)&(x<-31.55)&(d>18.18)&(d<26.09)&(z>57.22)&(z<76.25)
        app=(x>-42.58)&(x<-28.66)&(d>19.31)&(d<27.37)&(z>54.43)&(z<64.178)
        loge=(x>-44.947)&(x<-41.52)&(z>75.647)&(z<86.88)&(d>14.94)&(d<20.24)
        liaison=(x>-31.893)&(x<-30.86)&(d>18.59)&(d<23.087)&(z>59.76)&(z<81.089)
        return mur|app|loge|liaison
    if o.name==MODIF[1]:
        return (x>-45.02)&(x<-41.59)&(z>83.41)&(z<86.97)&(d>15.328)&(d<18.899)
    if o.name in MODIF[2:4]:
        # L'état des masses V47 avant leur masque V48 est distinct du maillage évalué.
        # Chacune a six faces avec quatre sommets propres par face.
        v=coords(o,array(m.vertices,'co',3,'f')).reshape(-1,24,3)
        a=v.min(1);b=v.max(1)
        if o.name==lot47(1):
            choix=((b[:,0]>-37.5)&(b[:,2]<61.75)&(a[:,1]<-23.16))|((a[:,0]>-46.08)&(b[:,0]<-40.37)&(a[:,1]<-22.21)&(b[:,2]>64.8))
            assert np.array_equal(np.flatnonzero(choix),[7,8,19,20,21]),np.flatnonzero(choix)
        else:
            choix=(b[:,0]>-42.9)&(a[:,1]<-19.01)&(b[:,2]<60.97)
            assert choix.sum()==33,choix.sum()
        k=array(m.loops,'vertex_index')[array(m.polygons,'loop_start')]//24
        return choix[k]
    if o.name==lot47(13):
        A,B,g=ilots(coords(o,array(m.vertices,'co',3,'f')),array(m.loop_triangles,'vertices',3))
        u,v,h=((A+B)/2).T
        choix=(B[:,2]>49.78)&(A[:,2]<59.771)&(B[:,0]>gauche(h)-.11)&(A[:,0]<droite(h)+.139)&(abs(h-cote(u,-v))<1.92)
        print('Rochers remplacés',choix.sum())
        return choix[g[array(m.loops,'vertex_index')[array(m.polygons,'loop_start')]]]
    # Les feuillages et axes des deux groupes implantés sur les anciennes masses sont remplacés ensemble.
    if o.name in (lot47(14),lot47(15)):
        return (x>-43.29)&(x<-28.125)&(d>18.22)&(d<26.934)&(z>55.85)&(z<66.987)
    pied=(x>gauche(z)-.27)&(x<droite(z)+.27)&(z>49.98)&(z<60.34)&(abs(cote(x,d)-z)<2.12)
    return pied|((x>-42.0)&(x<-28.21)&(d>18.2)&(d<26.65)&(z>58.33)&(z<64.21))
def ajuster(o):
    if o.data.library:o.data=o.data.copy()
    assert o.data.users==1 and not o.data.library and not o.library
    cle=o.shape_key_add(name=TERRAIN,from_mix=True)
    p=coords(o,array(cle.data,'co',3,'f'))
    dz=assise(p);k=abs(dz)>.0001
    assert 0<k.sum()<1500,(o.name,k.sum())
    a=array(cle.relative_key.data,'co',3,'f')
    a[k]+=dz[k,None]*np.linalg.inv(np.asarray(o.matrix_world)[:3,:3])[:,2]
    cle.data.foreach_set('co',a.ravel());cle.value=1.;o.data.update()
    return [int(k.sum()),round(float(abs(dz).max()),3)]
def construire(s):
    assert not bpy.data.collections.get(COL)
    R.seed(551216)
    lots={}
    def lot(n):
        lots[n]=Sud();return lots[n]
    fond=lot('Mur des infirmeries');taille=lot('Arcs, piédroits et appuis')
    biais=lot('Tableaux ébrasés');verre=lot('Verres et fonds des baies')
    fer=lot('Plombs, grilles et descente d’eau');bois=lot('Châssis et menuiserie')
    elevation(fond,taille,biais,verre,fer,bois,lot('Cordon sous les grandes croisées'))
    loge(lot('Petite travée du couchant'),taille,fer,bois,lot('Ardoises du retour'),lot('Charpente et rives du rampant'))
    grand(lot('Noyau du renfort oblique'),lot('Appareil du talus et joues'),lot('Jour dans le fruit du renfort'),lot('Grille en retrait'))
    eperon(lot('Petit massif de la galerie'),lot('Tables en pente'),lot('Échelle métallique'))
    tapis(lot('Lit du glacis'),lot('Perré du Poulain'),lot('Éclats et lichens'))
    raccord(lot('Pignon et raccord du Saut-Gaultier'))
    racines(lot('Branches de la cour et du rocher'),lot('Feuilles des arbustes'),lot('Lierre entre les deux contreforts'),lot('Petites graminées du perré'),lot('Buissons de l’éperon ouest'))
    mats=atlas_mat()
    col=bpy.data.collections.new(COL);s.collection.children.link(col)
    items=[t.shader(col,f'V55 • {i:02d} · {k}',mats)for i,(k,t)in enumerate(lots.items(),1)]
    assert len(items)==NOMS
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
NOMS=26

def liberer(o,selection):
    """Attribut de face réversible, conservé dans les branches du graphe existant."""
    # Certains éléments anciens peuvent être liés à la bibliothèque commune.
    # Une copie locale conserve leurs faces originales et autorise l'attribut local.
    if o.data.library:
        o['V55 • origine']=o.data.name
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
    if o.name not in MODIF[:2]:o.modifiers.move(len(o.modifiers)-1,0)
