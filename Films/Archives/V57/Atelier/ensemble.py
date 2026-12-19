"""Les chantiers du Mont. Les masques sont séparés des maillages nouveaux."""
from degager import *
import json
from courtine import garde,enclos,station
from cour import seuil
from chevet import ceinture,piliers
from limites import parties,pignon
from pignon import ouvrage
from nef_est import face
from appentis import second
from repere import D
from taille import Equipement,R
from matieres import atlas_mat
from solides import controle
from pavillon import maçonnerie,toit
from atelier_fanils import loge
COL='V57 • Atlas des reprises'
historique=json.load((D/'v46.json').open())
def occulter(sc,j,k,d):
    o=sc.objects[historique[j][0]]
    assert 0<np.sum(k) and (np.sum(k)<len(k) or j==4371),(j,np.sum(k))
    liberer(o,k);d[o.name]=int(np.sum(k))
def fanils(sc,d):
    for j in (147,4250,223,297,3718,337,4311,4328):
        o=sc.objects[historique[j][0]];x,y,z=pts(o).T;i=np.arange(len(x))
        if j==147:
            assert len(i)==771
            k=np.isin(i,[1,2,17,584,618,619,620,658,664,665,666,667,668,670])
        elif j==4250:
            assert len(i)==266
            k=(i<113)|(i>=204)
        elif j in (337,4311,4328):
            a,b=station(pts(o));u=(x-y)*np.sqrt(.5);v=(x+y)*np.sqrt(.5)+124
            q=(u>-24.446)&(u<-17.482)&(v>17.044)&(v<18.52)
            k=q if j==4311 else ((a>1.36) if j==4328 else q|((a>8.012)&(a<16.24)&(b>-2.031)&(b<.62)))
        else:
            k=(x<-90.47)&(y>-73.152)
        if j==337 and sc.objects.get(historique[336][0]):
            from degre_sud import doubles
            k|=doubles(o)
        if j==337 and sc.objects.get(historique[167][0]):
            from maison22 import devant
            k|=devant(o,j)
        occulter(sc,j,k,d)
def construire(s):
    assert not bpy.data.collections.get(COL)
    col=bpy.data.collections.new(COL);s.collection.children.link(col)
    mats=atlas_mat();d={};items=[]
    def ajouter(*gens):
        e=Equipement()
        for f in gens:f(e)
        items.extend(e.rendre(col,mats))
    if s.objects.get(historique[167][0]):
        from maison22 import devant,maison,terrain
        R.seed(570950)
        for j in (167,243,4371,337):
            if j==337 and s.objects.get(historique[4250][0]):continue
            o=s.objects[historique[j][0]]
            occulter(s,j,devant(o,j),d)
        terrain(s.objects[historique[70][0]])
        from mobilier import mobilier
        ajouter(maison,mobilier)
    if s.objects.get(historique[3654][0]):
        from rives_bourg import bourg,relever
        R.seed(570753)
        for j in (104,181,256,314,516):
            o=s.objects[historique[j][0]]
            print('Rive recalée',o.name,relever(o),flush=True)
        ajouter(bourg)
    if s.objects.get(historique[336][0]):
        from cylindres import anciens,cylindres
        R.seed(573932)
        o=s.objects[historique[336][0]]
        k=anciens(o)
        assert 0<k.sum()<128,k.sum()
        if not s.objects.get(historique[1008][0]):occulter(s,336,k,d)
        from degre_sud import doubles,degre
        if not s.objects.get(historique[4250][0]) and not s.objects.get(historique[167][0]):
            occulter(s,337,doubles(s.objects[historique[337][0]]),d)
        from couvert_sud import sol,appui
        sol(s,s.objects[historique[70][0]])
        ajouter(cylindres,degre,appui)
    if s.objects.get(historique[1008][0]):
        from moulin import abri,anneau,retours,degagement,araser
        R.seed(570419)
        for j in [336,1008]:
            o=s.objects[historique[j][0]]
            occulter(s,j,degagement(o,j)|(k if j==336 else False),d)
            if j==336:araser(o)
        ajouter(anneau,abri,retours)
    if s.objects.get(historique[4250][0]):
        R.seed(575153);fanils(s,d);ajouter(maçonnerie,toit,loge,garde,enclos,seuil,second)
    if s.objects.get(historique[1440][0]):
        from absidiole import chapelle,corniche,retraits
        R.seed(571727)
        for j in (33,584,587,591,592,593):
            o=s.objects[historique[j][0]]
            occulter(s,j,retraits(o,j),d)
        ajouter(chapelle,corniche)
    if s.objects.get(historique[1440][0]):
        from limites import couper
        inf,sup=(4.35,10.717,79.89),(10.645,18.118,93.981)
        def absidiole(o):
            a=local(pts(o));return (a>inf).all(1)&(a<sup).all(1)
        for j in [4,5]:
            o=s.objects[historique[j][0]]
            couper(o,[(k,b[k]) for k in range(3) for b in (inf,sup)])
            if not s.objects.get(historique[1502][0]):occulter(s,j,absidiole(o),d)
    if s.objects.get(historique[1502][0]):
        R.seed(570308);ajouter(ceinture,piliers)
        for j in [5,6,7]:
            o=s.objects[historique[j][0]]
            vide=parties(o,(9.67,-16.42,75.155),(35.1,15.061,91.78))
            if j==5:vide|=absidiole(o)
            occulter(s,j,vide,d)
    if s.objects.get(historique[3538][0]) or s.objects.get(historique[1502][0]):
        o=s.objects[historique[4][0]]
        pignon(o);R.seed(572519);ajouter(ouvrage)
        partie=parties(o,(9.67,4.43,75.155),(31.74,13.47,91.72)) if s.objects.get(historique[1502][0]) else False
        if s.objects.get(historique[1502][0]):partie|=absidiole(o)
        x,z,d0=face(local(pts(o))).T
        occulter(s,4,partie|((x>-5.36)&(x<5.327)&(z>87.58)&(d0>-.307)),d)
    if s.objects.get(historique[1008][0]):
        from profil_gabriel import recalage
        recalage(s)
    if s.objects.get(historique[1502][0]):
        from solins import proteger
        d.update({n:a['masque']for n,a in proteger(s,historique).items()})
    for o in col.objects:controle(o,o.data)
    print('Reprises',d,'ajouts',len(items),'pièces',sum(t[3]for t in items),flush=True)
    return items,d
NOMS=92
