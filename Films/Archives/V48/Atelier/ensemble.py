"""Reprise locale et réversible de la V47. Ne pas modifier les modificateurs antérieurs."""
from galerie import *
from logis import *
from poulain import *
from collections import Counter
NOMS=('Mur percé de la galerie','Dalles des deux travées','Berceaux et piédroits','Fermetures et petits jours',
      'Logis • maçonnerie à neuf baies','Logis • retour du contrefort','Logis • talons et liaisons','Logis • jours en retrait',
      'Logis • couverture à deux versants','Logis • faîtage et solins','Logis • souche et mitre',
      'Saut-Gaultier • fond des trois arches','Saut-Gaultier • baies et cordons','Saut-Gaultier • barreaudages',
      'Poulain • raccord du glacis','Poulain • traverses et traîneau','Poulain • rails et ferrures')
M='V48 • Remplacement des pans du relevé'
SUPPORTS=['Tribunes et bâtiments monastiques','Châtelet et logis','Abbatiale','V47 • 01 · Massif sous les deux arcades']
def monde(o,verts):
    v=np.empty(len(verts)*3,'f');verts.foreach_get('co',v)
    m=np.asarray(o.matrix_world);return v.reshape(-1,3)@m[:3,:3].T+m[:3,3]
def emprise(n,x,y,z):
    if n==SUPPORTS[0]:
        u,d=B.uv(x,y)
        k=(u>-4.812)&(u<8.742)&(d> -3.619)&(d<.963)&(z<68.94)&(z>62.71)
        u,d=G.uv(x,y)
        k|=(u>-22.73)&(u< -7.53)&(d>-1.401)&(d<3.62)&(z>66.83)&(z<81.13)
        k|=(u>-17.305)&(u<-7.913)&(d>-.613)&(d<1.963)&(z>65.587)&(z<=66.88)
        k|=(u>-22.411)&(u< -17.828)&(d> -1.35)&(d<3.48)&(z>60.41)&(z<70.71)
        k|=(u>-19.81)&(u< -17.921)&(d> -3.768)&(d<1.39)&(z>70.432)&(z<75.157)
        # Les facettes de rive du relevé dépassent le nu à l'ouest et au pied du Gaultier.
        k|=(u>-24.079)&(u<-22.467)&(d>-.502)&(d<2.42)&(z>60.349)&(z<81.086)
        u,d=B.uv(x,y)
        k|=(u>-8.483)&(u<-4.315)&(d>-1.53)&(d<2.057)&(z>62.743)&(z<70.061)
        return k
    if n==SUPPORTS[3]:
        # Remplacer les seules quatre joues provisoires de la V47 par les berceaux entiers.
        return (abs(z-62.379)<.0002)|(abs(z-65.058)<.0002)
    u,d=L.uv(x,y)
    hot=(u>8.985)&(u<10.587)&(d> -4.52)&(d< -1.884)&(z>80)&(z<85.43)
    if n==SUPPORTS[2]:return hot
    k=(u>-.528)&(u<13.298)&(d> -1.232)&(d<2.933)&(z>65.961)&(z<78.044)
    k|=(u>-.58)&(u<13.563)&(d> -6.796)&(d<.325)&(z>77.069)&(z<81.739)
    return k|hot
SOCLE='V47 • 13 · Rochers sous le Poulain et le parvis'
RETRAIT='V48 • Assise sous le fruit du Gaultier'
def retrait(o):
    # Sommets du seul bloc de fondation V47 sous le Saut-Gaultier.
    # À Z 67,79 m le nouveau talus avance de 56 cm. L'ancien bord vient 13 cm en retrait.
    assert not o.data.shape_keys and np.allclose(o.matrix_world,np.eye(4))
    v=monde(o,o.data.vertices);x,y,z=v.T
    k=(abs(z-67.79)<.0001)&(x>-17.27)&(x<-5.71)&(y<-30.8)&(y>-31.4)
    assert k.sum()==6,(k.sum(),v[k])
    o.shape_key_add(name='Basis',from_mix=False)
    cle=o.shape_key_add(name=RETRAIT,from_mix=False)
    v[k,1]=-30.045+.055*(x[k]+15)-.43
    cle.data.foreach_set('co',v.astype('f').ravel());cle.value=1.
    return int(k.sum())
SOCLE_EST='V47 • 06 · Soubassement sous les logis'
COIN='V48 • Retrait sous le pignon méridional'
def pignon(o):
    # Coin V47 traversant le front méridional, repéré dans les vues du jardin.
    assert not o.data.shape_keys and np.allclose(o.matrix_world,np.eye(4))
    v=monde(o,o.data.vertices);x,y,z=v.T
    k=(abs(x-36.997)<.003)&(abs(y+22.482)<.003)&((abs(z-66.201)<.003)|(abs(z-38.211)<.003))
    assert k.sum()==6,(k.sum(),v[k])
    o.shape_key_add(name='Basis',from_mix=False)
    cle=o.shape_key_add(name=COIN,from_mix=False)
    for j in np.flatnonzero(k):
        v[j]=E(-.204,-.643,z[j])
    cle.data.foreach_set('co',v.astype('f').ravel());cle.value=1.
    return int(k.sum())
def construire(sc):
    assert not sc.collection.children.get(COL)
    col=bpy.data.collections.new(COL);sc.collection.children.link(col)
    ma=[Maille('V48 • %02d · %s'%(i+1,n))for i,n in enumerate(NOMS)]
    galerie(*ma[:4]);logis(*ma[4:8]);couverture(*ma[8:11]);facade(*ma[11:14]);mecanisme(*ma[14:17])
    res=terminer(col,ma);reprises={}
    for n in SUPPORTS:
        o=sc.objects[n];assert not o.data.library and M not in o.modifiers
        p=monde(o,o.data.vertices)
        ids=np.flatnonzero(emprise(n,*p.T)).tolist()
        assert 0<len(ids)<.6*len(p),(n,len(ids),len(p))
        g=o.vertex_groups.new(name=M);g.add(ids,1.,'REPLACE')
        mod=o.modifiers.new(M,'MASK');mod.vertex_group=M;mod.invert_vertex_group=True
        reprises[n]=len(ids)
    reprises[SOCLE_EST]=pignon(sc.objects[SOCLE_EST])
    reprises[SOCLE]=retrait(sc.objects[SOCLE])
    bpy.context.view_layer.update();print('Reprises',reprises,'faces',sum(r[2]for r in res))
    return res,reprises

