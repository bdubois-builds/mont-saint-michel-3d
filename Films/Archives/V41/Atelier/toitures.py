"""L02/L03, ajouts réversibles sur les lacunes du front est. Coordonnées locales en mètres IGN69.
Les pentes et les niveaux des dessus sont contraints par la dalle 0367-6847, bandes 21 et 22.
Les dimensions des charpentes sous les couvertures sont des hypothèses, sans inférence de
locaux fermés ni modification des fenêtres. La circulation haute reste à l'est de X 133,4.
"""
import math
import bpy
import numpy as np
from mathutils.geometry import tessellate_polygon
from mathutils import Vector

def appliquer(s,col):
    # Employer les matériaux effectivement posés sur les édifices contigus de la V40.
    zinc=s.objects['035   Maison'].data.materials[3]
    pli=s.objects['Joints debout • 035   Maison'].data.materials[0]
    ardoise=s.objects['093   La Nouvelle Terrasse'].data.materials[0]
    pierre=s.objects['035   Maison'].data.materials[1]
    dalle=s.objects['V25 • Dalles de schiste • Est • arêtes'].data.materials[3]
    mats=[zinc,pli,ardoise,pierre,dalle]
    bilan={}
    class Ouvrage:
        def __init__(self,nom):
            self.nom=nom;self.v=[];self.f=[];self.m=[];self.appuis=0
        def piece(self,p,h,b,m):
            """Prisme en plan, arêtes de contour partagées et dessus triangulé."""
            p=np.asarray(p,dtype=float);k=len(p);start=len(self.v)
            if np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1))<0:p=p[::-1]
            haut=[(x,y,h(x,y))for x,y in p]
            bas=[(x,y,b(x,y) if callable(b)else b)for x,y in p]
            assert min(a[2]-c[2]for a,c in zip(haut,bas))>.001
            self.v+=bas+haut
            def face(ii):
                self.f.append(tuple(start+int(i)for i in ii));self.m.append(m)
            for ii in tessellate_polygon([[Vector((x,y,0.))for x,y in p]]):
                a,b1,c=ii
                u,v=p[b1]-p[a],p[c]-p[a]
                if u[0]*v[1]-u[1]*v[0]<0:b1,c=c,b1
                face((a+k,b1+k,c+k));face((a,c,b1))
            for i in range(k):
                j=(i+1)%k;face((i,j,j+k,i+k))
        def ruban(self,a,b,w,h,z0,z1,m):
            a=np.array(a);b=np.array(b);d=b-a
            n=np.array([-d[1],d[0]])*(w/2/np.linalg.norm(d))
            self.piece([a-n,b-n,b+n,a+n],lambda x,y:h(x,y)+z1,lambda x,y:h(x,y)+z0,m)
        def appui(self,x,y,h,bas,r=.113):
            self.piece([(x-r,y-r),(x+r,y-r),(x+r,y+r),(x-r,y+r)],h,bas,3)
            self.appuis+=1
        def fini(self):
            me=bpy.data.meshes.new(self.nom);me.from_pydata(self.v,[],self.f);me.update()
            for mat in mats:me.materials.append(mat)
            me.polygons.foreach_set('material_index',np.array(self.m,'i'))
            uv=me.uv_layers.new(name='UVMap')
            for f in me.polygons:
                nx,ny,nz=f.normal
                for i in f.loop_indices:
                    x,y,z=me.vertices[me.loops[i].vertex_index].co
                    a,b=(x,y) if abs(nz)>.68 else (x if abs(ny)>abs(nx) else y,z)
                    uv.data[i].uv=(a/3,b/3)
            assert not me.validate(verbose=False)
            ob=bpy.data.objects.new(self.nom,me);col.objects.link(ob)
            ob['source']='LiDAR HD IGN 0367-6847, passages 21 et 22 • restitution des appuis'
            bilan[self.nom]={'faces':len(self.f),'appuis':self.appuis}
    # L02, reprise au nu ouest du 093. La rive du toit existant est légèrement
    # surélevée aux deux extrémités. Le solin en zinc recouvre la ligne de rencontre.
    pan=Ouvrage('L02 • La Nouvelle Terrasse • versant ouest')
    def toit(x,y):return 22.81+.286*(x-126)-.022*(y+23)
    def xrive(y):return 128.31+.129*(y+21.21)
    # Le retour nord suit les groupes de toiture le long de la cour.
    # L'aile sud laisse libre le nu des baies du 094.
    poly=[(123.47,-26.015),(xrive(-26.015),-26.015),(128.31,-21.21),
          (128.31,-20.47),(128.02,-20.47),(128.02,-20.035),
          (126.91,-20.035),(126.91,-20.47),(126.05,-20.47),
          (126.05,-22.55),(123.63,-22.55),(123.63,-23.45),(123.47,-23.45)]
    pan.piece(poly,toit,lambda x,y:toit(x,y)-.157,2)
    # Retour du solin sur le toit existant, incliné le long de la pente.
    pan.ruban((xrive(-26.),-26.),(128.31,-21.21),.19,toit,-.012,.079,1)
    pan.ruban((123.51,-26.01),(123.51,-23.45),.073,toit,-.195,.021,1)
    pan.ruban((123.67,-23.45),(123.67,-22.56),.073,toit,-.195,.021,1)
    for y,x0 in [(-25.07,123.85),(-22.84,123.85),(-20.78,126.24)]:
        pan.ruban((x0-.12,y),(xrive(y)-.08,y),.16,toit,-.387,-.155,3)
        for x in (x0,xrive(y)-.21):pan.appui(x,y,lambda x,y:toit(x,y)-.385,12.0)
    pan.fini()
    # L02, niveau inférieur indépendant, en retrait du vitrage de l'Auberge.
    au=Ouvrage('L02 • Couverture basse de cour')
    def cour(x,y):return 19.46-.042*(x-126)-.097*(y+18.4)
    au.piece([(124.05,-20.83),(125.91,-20.83),(125.91,-20.29),(128.29,-20.29),
              (128.29,-16.88),(125.46,-16.88),(125.46,-17.48),
              (124.05,-17.48)],cour,lambda x,y:cour(x,y)-.118,0)
    for x in np.arange(124.27,128.20,.51):
        au.ruban((x,-20.81 if x<125.9 else -20.27),(x,-17.49 if x<125.46 else -16.9),.022,cour,-.003,.022,1)
    # Entre les deux ailes, les deux bandes laser enregistrent un niveau
    # inférieur vers 17,85. Conserver cette rupture en retrait des vitrages.
    def annexe(x,y):return 17.845+.018*(x-127.)-.037*(y+15.35)
    au.piece([(125.78,-16.88),(128.29,-16.88),(128.29,-14.92),(127.07,-14.92),
              (127.07,-14.22),(125.78,-14.22)],annexe,lambda x,y:annexe(x,y)-.123,0)
    for x in np.arange(125.98,128.26,.48):
        au.ruban((x,-16.87),(x,-14.24 if x<127.07 else -14.94),.021,annexe,-.003,.021,1)
    for y in (-16.62,-15.16):
        au.ruban((125.86,y),(128.22,y),.13,annexe,-.28,-.121,1)
        for x in (125.98,128.10):au.appui(x,y,lambda x,y:annexe(x,y)-.278,11.8,.081)
    for y in (-20.08,-17.76):
        au.ruban((124.13,y),(127.77,y),.13,cour,-.291,-.116,1)
        for x in (124.27,127.61):au.appui(x,y,lambda x,y:cour(x,y)-.289,12.0,.084)
    au.fini()
    # L03, palier dans la zone basse et tôle à joints debout raccordée en rive
    # à la maison 035. Préserver la bande découverte à Y -19,0 et le retour M149.
    lot=Ouvrage('L03 • Palier et couverture de la maison 035')
    def plat(x,y):return 17.36-.012*(y+19)
    def couvert(x,y):return 18.035+.014*(x-131)-.038*(y+17.6)
    lot.piece([(128.31,-20.56),(133.26,-20.56),(133.26,-16.55),(128.31,-16.55)],plat,lambda x,y:plat(x,y)-.224,4)
    for y in (-20.32,-18.54,-16.76):
        lot.ruban((128.4,y),(133.17,y),.22,plat,-.526,-.222,3)
        for x,b in ((128.59,10.),(130.84,5.75),(132.95,5.75)):
            lot.appui(x,y,lambda x,y:plat(x,y)-.524,b,.148)
    # Flèche et rive basse indépendantes du palier. Le dessous est porté par
    # des traverses et des dés, sans descente devant les baies de façade.
    lot.piece([(128.35,-18.48),(133.19,-18.48),(133.19,-15.86),(129.31,-15.71),
               (129.31,-16.52),(128.35,-16.52)],couvert,lambda x,y:couvert(x,y)-.102,0)
    for x in np.arange(128.56,133.08,.504):
        lot.ruban((x,-18.47),(x,-16.54 if x<129.31 else -15.74-.039*(x-129.31)),.022,couvert,-.003,.022,1)
    for y in (-18.28,-16.79):
        lot.ruban((128.49,y),(133.12,y),.127,couvert,-.232,-.1,1)
        for x in (128.62,130.84,132.96):
            lot.appui(x,y,lambda x,y:couvert(x,y)-.23,lambda x,y:plat(x,y)-.002,.067)
    lot.fini()
    return bilan
