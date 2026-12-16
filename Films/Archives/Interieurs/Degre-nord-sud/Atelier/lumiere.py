"""Baies à tableaux profonds, verre irrégulier, grilles, luminaires de visite."""
from degres import *
from matieres import *
def palette():
    d=fabriquer()
    # Dépôts de chaux et auréoles indépendants des joints et des multiples assises.
    for k,c in [('voile',(.34,.329,.303)),('lait',(.409,.388,.34))]:
        m=d[k]=roche('Voûte en moellons chaulés' if k=='voile' else 'Badigeon fragmentaire',c,'mur')
        g=Graphe(m);bs=g.bs.inputs
        u=g.grain(80,-950,.715,6.1,'Auréoles de salpêtre',rug=.718)
        v=g.grain(410,-1060,6.5,5.4,'Lacunes du mortier')
        s=g.mix(690,-570,.29,u,v)
        z=g.courbe(945,-620,s,[(.33,(.155,.152,.145)),(.636,(1.11,1.1,1.06)),(.466,(.925,.896,.868)),(.42,(.41,.412,.390)),(.548,(1.06,1.045,1.03))],'Altérations de la chaux')
        direct=bs['Base Color'].links[0].from_socket
        g.alimenter(bs['Base Color'],g.mix(1270,175,.85 if k=='voile' else .661,direct,z,'MULTIPLY'))
        g.alimenter(bs['Normal'],g.bump(1269,-290,s,.62,.042,bs['Normal'].links[0].from_socket))
        g.bs.location=(1560,441);g.t.nodes['Material Output'].location=(1910,519)
    m=d['marche']=roche('Granite • surface bouchardée',(.271,.274,.288),'pave')
    g=Graphe(m);bs=g.bs.inputs
    n=g.noeud('TexVoronoi',-378,-951,'Piqûres du granit')
    g.alimenter(n.inputs[0],g.uv);n.inputs['Scale'].default_value=137.
    g.alimenter(bs['Normal'],g.bump(494,-395,n.outputs['Distance'],.68,.0021,bs['Normal'].links[0].from_socket))
    d['creux']=peinture('Creux • fonds des boulins',(.036,.031,.027),1)
    d['ferme']=d['granit']
    d['pave']=roche('Granit des paliers • grain usé',(.249,.224,.198),'pave')
    m=d['vitre']=peinture('Verre clair soufflé • 2 mm',(.828,.897,.964),.117)
    g=Graphe(m);g.bs.inputs['Transmission Weight'].default_value=1.
    g.bs.inputs['IOR'].default_value=1.512
    g.alimenter(g.bs.inputs['Normal'],g.bump(622,324,g.grain(155,262,11.,3.1,'Ondes'),.145,.0018))
    tr=g.noeud('BsdfTransparent',1150,130,'Transmission directe du jour')
    fx=g.noeud('MixShader',1450,483,'Réflexion et transparence')
    fx.inputs[0].default_value=.669
    g.alimenter(fx.inputs[1],g.bs.outputs[0]);g.alimenter(fx.inputs[2],tr.outputs[0])
    no=g.t.nodes['Material Output'];no.location=(1696,480);g.alimenter(no.inputs['Surface'],fx.outputs[0])
    d['clarté']=peinture('Ciel diffus au-delà de la baie',(.63,.733,.875))
    s=d['clarté'].node_tree.nodes['Principled BSDF']
    s.inputs['Emission Color'].default_value=(.81,.92,1.,1.);s.inputs['Emission Strength'].default_value=4.3
    return d
def jours(b):
    p=b.lot('Mur sud à deux étages de lumière et mur nord',AP)
    t=b.lot('Ébrasements et cintres de granite',CH,.0026)
    verre=b.lot('Carreaux • verre clair ondé',CH)
    fer=b.lot('Barlotières et petits fers',CH,.0012)
    fond=b.lot('Fonds de baie • lumière diffuse',VIS)
    for y,s in [(S,-1),(N,1)]:
        g=mury(y,s)
        z=BAS if s<0 else 0
        surf=rect(O-.16,z-.122,E+(.72 if s>0 else .19),4.217)
        ouvert=[(C-.082,.616,1.258,-.174,1), (C-.014,.287,-1.42,-2.282,0)] if s<0 else [(C+.04,.374,2.183,.549,1)]
        for c,r,h,a,arc in ouvert:
            poly=cintre(c,h,r,a) if arc else rect(c-r,a,c+r,h)
            surf-=poly
            d=.761 if s<0 else .67
            if arc:
                feuillure(t,g,c,h,r,d,.176,a)
            else:
                t.extrusion(rect(c-r-.174,h,c+r+.174,h+.214),g,-.022,.796,'arc')
                for k in [-1,1]:
                    plaques(t,lambda u,z0,j:g(c+k*(r+j),z0,u),-.026,d,a,h,'arc',.39,.239)
            # Pierre d'appui, feuillure et scellements. Le vitrage suit le cintre.
            t.extrusion(rect(c-r-.069,a-.118,c+r+.069,a+.007),g,-.057,d+.013,'arc')
            fer.extrusion(poly-poly.buffer(-.034),g,d-.045,d+.022,'fer')
            verre.extrusion(poly.buffer(-.022),g,d-.009,d-.006,'vitre')
            fond.extrusion(poly.buffer(.13),g,d+.115,d+.131,'clarté')
            t.extrusion(poly.buffer(.092)-poly,g,d-.018,d+.131,'granit')
            def barre(q,l):fer.extrusion(q.intersection(poly),g,d-.035-l,d-.013,'fer')
            for u in pas(c-r,c+r,.175,.015)[1:-1]:barre(rect(u-.009,a,u+.009,h+r+.05),.005)
            for j,u in enumerate(pas(a,h+(r if arc else 0),.215,.012)[1:-1]):
                w=.017 if j%3==0 else .01
                barre(rect(c-r,u-w,c+r,u+w),.01)
        mur(p,g,surf,.26,.428,'moellon',.0,.492,.012,.016)
    # Petits témoins d'éclairage encastrés, sans rectangle de lumière dans le verre.
    p=b.lot('Balisage contemporain • bronze et verre',VIS,.0024)
    for x,y,z,s in lampes():
        if s==0:
            mp=mury(y,1)
            u=x
        else:
            mp=murx(x,s);u=y
        p.extrusion(rect(u-.076,z-.083,u+.076,z+.082),mp,-.044,.052,'fer')
        p.extrusion(rect(u-.044,z-.034,u+.044,z+.028),mp,-.045,-.043,'balise')
        p.extrusion(rect(u-.074,z+.031,u+.071,z+.083),mp,-.072,-.038,'clou')
def lampes():
    for y in [-22.351,-20.326,-18.397,-16.548,-14.616,-12.565,-10.59,-8.544,-6.291,-4.86]:
        yield E,y,plan(C,y)+.586,1
    for y in [-15.231,-10.79,-6.022,-1.486]:
        yield O,y,plan(C,y)+.51,-1
    for x in [-.57,1.664,4.72]:yield x,J+D,plan(x,J)+.514,0
def jour(s,r,col):
    def aire(n,a,t,w,cot,colr=(1.,.782,.546),h=None):
        m=bpy.data.lights.new('NS • '+n,'AREA')
        m.energy=w;m.color=colr;m.size=cot
        if h:m.shape='RECTANGLE';m.size_y=h
        else:m.shape='DISK'
        o=bpy.data.objects.new(m.name,m);col.objects.link(o);o.parent=r
        o.location=a;o.rotation_euler=(V(t)-V(a)).to_track_quat('-Z','Y').to_euler()
        o.visible_camera=o.visible_glossy=o.visible_transmission=False
    froid=(.786,.882,1.)
    aire('Grande fenêtre sud',(C,S-.815,.822),(C+.173,-19.7,-1.6),792,1.038,froid,1.54)
    aire('Ciel haut et oblique',(C-.52,S-1.293,1.664),(C+1.619,-20.261,-3.34),471,.243,(1.,.887,.715))
    aire('Jour bas sud',(C,S-.815,-1.853),(C-.21,-19.61,-2.264),233,.482,froid,.741)
    aire('Jour nord',(C,N+.729,1.472),(C-.185,-8.,.42),604,.61,froid,1.782)
    aire('Ébrasement sud',(C-.128,-25.061,.75),(C+.514,-19.462,-.809),135,1.17,froid)
    aire('Rebond nord',(C,2.743,1.431),(C-.652,-6.867,1.244),105,1.022,(.84,.902,1.))
    for i,(y,w) in enumerate([(-22.,136),(-17.2,96),(-12.55,78),(-8.09,86),(-3.445,107),(.574,87)]):
        x=C+(.512 if i%2 else -.433);z=plan(x,y)
        aire('Réflexion sur la chaux',(x,y,voute(y)+.309),(C+(x-C)*-.66,y-1.261,z),w*.301,2.31,(1.,.811,.65))
        aire('Retour vers la voûte',(x-.35,y,z+.304),(x+.579,y+1.374,3.31),w*.166,1.9,(.859,.899,1.) if i<2 else (1.,.837,.694))
    for x,y,z,k in lampes():
        u=V((x,y,z));d=V((-k,0.,0)) if k else V((0,-1,0))
        aire('Balise',u+d*.091,u+d*1.149+V((0,.041,-.567)),4.55,.081,(1.,.50,.191))
    for i,(x,w) in enumerate([(-.541,31),(1.98,34),(4.946,46)]):
        aire('Au passage transversal',(x,J,petite(x)+.421),(x-.926,J+.342,plan(x,J)+.187),w*.49,.934)
        aire('Retour sur le petit berceau',(x,J-.012,plan(x,J)+.13),(x+.744,J+.146,petite(x)+.607),w*.186,.712)
def fermetures(b):
    # Ces deux ensembles ne figurent que dans l'étude isolée, derrière les limites de raccord.
    t=b.lot('Arrêts des baies du studio', 'Étude • limites',.0023)
    g=murx(-1.182,1)
    q=rect(-3.39,-.172,N+.027,2.552)
    for u in [-2.265,2.282]:
        q-=cintre(u,1.87,.572,-.103)
        claveaux(t,g,u,1.87,.571,.165,-.011,.41,13,'arc',pieds=-.069)
        t.extrusion(cintre(u,1.87,.573,-.11),g,.379,.54,'brun')
    mur(t,g,q,.231,.397,'granit')
    t.bloc(-3.568,-.48,-3.303,N+.03,-.171,0.,'pave')
    t.bloc(3.581,5.145,-25.193,-25.162,-1.492,1.34,'bois')

