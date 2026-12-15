"""Éclairage indirect des baies dans le Mont. Raccords réservés aux scènes en contexte."""
from pathlib import Path
import sys,math,bpy
from mathutils import Vector as V
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'Saint-Martin'/'Atelier'))
from tailleur import Pierres,assises,rect,murx,mury
def amenager(s):
    rep=s.objects['SM • Repère du transept sud']
    c=bpy.data.collections.new('Saint-Martin • arrière des baies et retour ouest')
    bpy.data.collections['Intérieurs • quatre salles intégrées'].children.link(c)
    mats={'granit':bpy.data.materials['SM • Granit blond et gris'],
        'chaux':bpy.data.materials['SM • Chaux du berceau'],
        'arc':bpy.data.materials['SM • Claveaux de granit taillé'],
        'joint':bpy.data.materials['SM • Mortier de chaux et sable']}
    def jour(n,x,d,p,w,h,couleur):
        m=bpy.data.lights.new('SM • Jour réfléchi • '+n,'AREA')
        m.energy=p;m.shape='RECTANGLE';m.size=w;m.size_y=h;m.color=couleur
        m.spread=math.radians(115)
        o=bpy.data.objects.new(m.name,m);c.objects.link(o);o.parent=rep
        o.location=x;o.rotation_euler=V(d).to_track_quat('-Z','Y').to_euler()
        o.visible_transmission=False;o.visible_glossy=False;o.visible_camera=False
    # Un retour de maçonnerie suit la largeur de chaque embrasure. L'éclairage
    # est orienté vers la chaux. Le verre garde sa réfraction et sa transmission.
    p=Pierres('Retours à la chaux derrière les cinq baies')
    froid=(.378,.628,1.)
    for nom,mp,ctr,z,Z,r,flux,couleur in [
        ('Est',murx(7.745),-.32,2.493,4.064,.391,14,froid),
        ('Ouest',murx(-5.427,-1),.023,3.614,6.122,.321,19,(.722,.82,1.)),
        ('Sud ouest',mury(-5.309,-1),-2.614,1.907,2.995,.297,11,froid),
        ('Sud est',mury(-5.309,-1),1.619,1.973,3.027,.297,11,froid),
        ('Passage',murx(6.718),3.105,2.093,2.946,.254,6.5,(.475,.652,1.))]:
        demi=r+.62
        def surface(t,h,d):
            # Légère courbure des retours du tableau.
            return mp(t,h,.671-.225*((t-ctr)/demi)**2+d)
        assises(p,p,surface,rect(ctr-demi,z-.38,ctr+demi,Z+.46),.278,.502,'chaux',couche=.114,jeu=.004)
        jour(nom,mp(ctr,Z*.55+z*.45,.117),V(mp(ctr,0,1))-V(mp(ctr,.13,0)),flux,2*r+.26,Z-z+.27,couleur)
    p.finir(c,mats,rep)
    # Le seuil est prolongé par une joue et le retour du palier. Ce retour
    # empêche de voir le revers non texturé du relevé du Saut-Gaultier.
    o=Pierres('Escalier ouest • retour du palier')
    assises(o,o,mury(-3.133,-1),rect(-7.69,.419,-6.111,4.07),.285,.54)
    assises(o,o,murx(-7.532,-1),rect(-3.21,.495,-.873,4.58),.286,.522)
    o.bloc(-7.534,-7.207,-3.11,-.98,.741,.968,'arc')
    o.finir(c,mats,rep)
    jour('Palier',(-6.756,-1.756,3.65),(-.68,-.88,-.86),8,1.33,1.21,(.699,.787,1.))
    s['Jours de Saint-Martin']='Évocation du jour par rebond sur cinq retours de chaux. Les baies restent traversantes.'
    bpy.context.view_layer.update()

