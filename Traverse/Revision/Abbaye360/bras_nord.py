"""Paroi sur le cloître, appui des lancettes, contreforts et porte du chemin de ronde."""
from pathlib import Path
from random import Random
import sys

import bpy
from mathutils import Vector
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from arcs_boutants import Ouvrage, R, ORIGINE, C, S

NOM = 'Transept nord • parement et porte du chemin de ronde'


class Parement(Ouvrage):
    def __init__(self):
        super().__init__()
        self.aleatoire = Random(1843)
        self.pierres = 0

    def bloc(self,x,X,y,Y,z,Z,mat=0,talus=0.,retrait=0.):
        self.prisme([(x,y),(X,y),(X,Y),(x,Y)],z,Z,mat)
        for i in (-1,-2):
            a,b,c = self.v[i]
            self.v[i] = a,b-retrait,c-talus

    def mur(self,x,X,y,Y,z,Z,n):
        # Le cœur continu garnit les joints en retrait. Les assises alternent
        # pierres longues et courtes avec de légers désaffleurements de pose.
        self.bloc(x,X,y,Y-.021,z,Z,1)
        h = (Z-z)/n
        for k in range(n):
            p = x
            while p<X:
                q = p+self.aleatoire.uniform(.47,.84)
                if p==x and k%2:
                    q = p+.33
                if q>X-.25:
                    q = X
                avant = Y+self.aleatoire.uniform(-.005,.006)
                mat = self.aleatoire.choice([0,0,0,0,2])
                self.bloc(p+.005,q-.005,Y-.044,avant,z+k*h+.006,z+(k+1)*h-.006,mat)
                self.pierres += 1
                p = q

    def paroi(self):
        # Appui incliné. Le bord nord plonge pour laisser voir les premiers
        # plombs depuis le versant du toit de la galerie.
        self.mur(-11.47,-1.63,18.94,19.97,84.54,86.83,8)
        self.bloc(-11.50,-1.61,19.56,20.022,86.79,86.93,2)
        self.bloc(-11.51,-1.60,19.45,20.107,86.909,87.276,0,.244)

        # Les ailes emprisonnent les abouts des arcatures et du relevé.
        # Les ressauts supérieurs viennent mourir contre les rives du pignon.
        for x,X in [(-13.52,-11.14),(-1.96,-.36)]:
            self.mur(x,X,17.94,19.52,84.45,93.32,27)
            self.bloc(x-.06,X+.06,17.93,19.655,93.30,93.53,2)
            self.bloc(x-.04,X+.04,17.96,19.61,93.51,94.01,0,.28)
        for x,X in [(-13.36,-11.08),(-2.02,-1.04)]:
            self.mur(x,X,18.28,20.046,84.57,92.83,26)
            self.bloc(x-.05,X+.05,18.25,20.158,92.81,93.05,2)
            self.bloc(x-.025,X+.025,18.34,20.084,93.02,93.29)
            self.bloc(x-.095,X+.095,18.32,20.254,93.28,93.52,2)
            self.bloc(x-.06,X+.06,18.30,20.202,93.50,94.08,0,.34)
        self.bloc(-13.411,-11.48,18.42,19.49,93.76,94.69,0,.33,.14)
        self.bloc(-13.44,-11.43,18.39,19.37,94.39,94.76,0,.05)
        for x,X in [(-11.85,-10.89),(-2.21,-1.25)]:
            self.mur(x,X,19.21,20.14,84.48,92.57,25)
            self.bloc(x-.075,X+.075,19.2,20.24,85.02,85.28,2,.071)
            self.bloc(x-.04,X+.04,19.2,20.199,87.08,87.29,2,.05)
            for i in range(3):
                z = 92.55+.34*i
                self.bloc(x-.07,X+.07,19.2,20.27,z,z+.161,2)
                self.bloc(x-.03,X+.03,19.24,20.21,z+.15,z+.36,0,.05)

    def archivolte(self):
        # Profil de l'arc de décharge à deux rouleaux (photos 030 et 033).
        # Ellipse légèrement surhaussée, calée sur l'oculus et sous le rampant.
        for j,(ri,re,Y,n) in enumerate(((3.930,4.056,20.065,48),(4.062,4.19,20.117,53))):
            for sens in (-1,1):
                a,b = sorted((-6.55+sens*ri,-6.55+sens*re))
                self.mur(a,b,19.775+.01*j,Y,87.013,92.005,15)
                self.bloc(a-.03,b+.03,19.8+.01*j,Y+.047,91.87-.012*j,92.016+.012*j,2)
            for i in range(n):
                def arc(r,a):
                    return -6.55+r*np.cos(a),92+(r+.233)*np.sin(a)
                a,b = np.pi*i/n,np.pi*(i+1)/n
                for delta,y0,y1,mat in [(0,19.717+j*.02,Y-.018,1),
                                         (.001,19.964,Y,self.aleatoire.choice([0,0,0,2]))]:
                    contour = [arc(ri,a+delta),arc(re,a+delta),arc(re,b-delta),arc(ri,b-delta)]
                    self.prisme(contour,-y1,-y0,mat)
                    self.v[-8:] = [(x,-y,z) for x,z,y in self.v[-8:]]
                self.pierres += 1

    def porte(self):
        # La petite porte de service est figurée fermée au fond du tableau.
        # Sa feuillure est distincte de la façade vitrée.
        self.mur(-15.39,-13.47,17.79,19.415,84.61,93.43,27)
        self.bloc(-15.45,-13.42,17.78,19.55,93.41,93.59,2)
        self.bloc(-15.41,-13.43,17.77,19.5,93.57,93.92,0,.19)
        self.bloc(-15.15,-13.54,19.35,19.79,84.66,85.01)
        for x in [-15.135,-13.925]:
            self.mur(x,x+.298,19.37,19.732,85.,87.26,8)
        self.bloc(-15.15,-13.61,19.35,19.76,87.23,87.48)
        self.bloc(-15.23,-13.53,19.34,19.83,87.465,87.64,2,.068)
        self.bloc(-14.85,-13.91,19.38,19.45,84.97,87.254,3)
        for k in range(6):
            x = -14.837+k*.152
            self.bloc(x+.002,x+.150,19.425,19.458,85.,87.24,4)


def appliquer():
    scene = bpy.context.scene
    if scene.objects.get(NOM):
        return {}
    o = Parement()
    o.paroi()
    o.porte()
    o.archivolte()
    xyz = np.asarray(o.v)
    xyz[:,:2] = xyz[:,:2] @ R.T+ORIGINE
    mesh = bpy.data.meshes.new(NOM)
    mesh.from_pydata(xyz.tolist(),[],o.f)
    bras = scene.objects['Bras nord • quatre lancettes et trois oculi']
    granit = scene.objects['Bras du transept • couvertures, balustrades et pignons'].data.materials
    balcon = scene.objects['Balustrade du chemin de ronde'].data.materials
    bois = scene.objects['Arcatures du transept • ouest'].data.materials
    for mat in (granit[0],balcon[1],balcon[0],bois[7],bois[6]):
        mesh.materials.append(mat)
    mesh.polygons.foreach_set('material_index',o.mat)
    if mesh.validate():
        raise ValueError('Parement du transept invalide')
    mesh.update()
    uv = mesh.uv_layers.new(name='Assises du bras nord')
    for f in mesh.polygons:
        n = f.normal
        u = n.cross(Vector((0,0,1)))
        u = u.normalized() if u.length>.001 else Vector((C,S,0))
        v = u.cross(n)
        a,b = mesh.materials[f.material_index].get('msm_motif_metres',(1.,1.))
        for i in f.loop_indices:
            co = mesh.vertices[mesh.loops[i].vertex_index].co
            uv.data[i].uv = (u.dot(co)/a,v.dot(co)/b)
    mesh.update()
    objet = bpy.data.objects.new(NOM,mesh)
    bras.users_collection[0].objects.link(objet)
    return dict(objet=NOM,pierres=o.pierres,faces=len(o.f),sommets=len(o.v),appui_ngf=[87.032,87.276])
