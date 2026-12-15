"""Réglage local de l'ouest. Géométrie en mètres, couleurs en linéaire."""
import bpy, lisiere
class Graphe:
    def __init__(self,mat):
        self.t=mat.node_tree
        self.bs=self.t.nodes.get('Principled BSDF')
        self.geo=self.n('NewGeometry','Position sur le Mont').outputs['Position']
        self.xyz=self.n('SeparateXYZ','Repère ouest',self.geo).outputs
    def n(self,kind,label,*values):
        n=self.t.nodes.new('ShaderNode'+kind)
        n.label=label
        n.location=(350+215*((len(self.t.nodes)-1)%6),-2800-345*(len(self.t.nodes)//6))
        for k,x in enumerate(values):
            if isinstance(x,bpy.types.NodeSocket):self.t.links.new(x,n.inputs[k])
            else:n.inputs[k].default_value=x
        return n
    def seuil(self,val,a,b):
        n=self.n('MapRange','Transition en mètres',val,a,b,0.,1.)
        n.interpolation_type='SMOOTHSTEP'
        return n.outputs[0]
    def fois(self,*terms):
        t=terms[0]
        for k in terms[1:]:
            node=self.n('Math','Intersection',t,k);node.operation='MULTIPLY'
            t=node.outputs[0]
        return t
    def teinte(self,val,sat=1.,gain=1.):
        return self.n('HueSaturation','Chroma et valeur',.5,sat,gain,1.,val).outputs[0]
    def melange(self,fac,a,b,op='MIX'):
        n=self.n('MixRGB','Nuance locale',fac,a,b)
        n.blend_type=op
        return n.outputs[0]
    def sortie(self,source,val):
        for c in ['Base Color','Emission Color']:
            sock=self.bs.inputs[c]
            if sock.is_linked and sock.links[0].from_socket==source:self.t.links.new(val,sock)
    def feuillage(self):
        ancien=self.bs.inputs['Base Color'].links[0].from_socket
        x,y,z=self.xyz
        ouest=self.seuil(x,-14.,-79.)
        # Cimes plus mates au soleil. Débrider les ombres des ramures au pied du talus.
        vert=self.teinte(ancien,.77,.96)
        motif=self.n('TexNoise','Variations entre bouquets',self.geo)
        motif.inputs['Scale'].default_value=.17
        motif.inputs['Detail'].default_value=3.
        nuance=self.melange(motif.outputs[0],(.77,.78,.84,1.),(1.24,1.12,.91,1.))
        vert=self.melange(1.,vert,nuance,'MULTIPLY')
        self.sortie(ancien,self.melange(ouest,ancien,vert))
    def versant(self):
        t=self.t;x,y,z=self.xyz
        # Couverture sur les replats et les flancs. Conserver la frange humide.
        ouest=self.fois(self.seuil(x,-43.,-81.),self.seuil(z,9.3,15.8),self.seuil(z,62.,50.))
        pente=t.nodes['Map Range.006']
        variations=self.n('TexNoise','Retours des ajoncs sur la pente',self.geo)
        variations.inputs['Scale'].default_value=.135
        variations.inputs['Detail'].default_value=4.
        variation=self.n('Math','Poches de sol',variations.outputs[0],.5)
        variation.operation='SUBTRACT'
        etage=self.n('Math','Suivre les poches',pente.inputs[0].links[0].from_socket,self.fois(variation.outputs[0],.86))
        large=self.seuil(etage.outputs[0],.25,.71)
        canal=t.nodes['Math.015'].inputs[0]
        self.t.links.new(self.melange(ouest,canal.links[0].from_socket,large),canal)
        sol=t.nodes['Mix (Legacy).004']
        roche=sol.inputs[1].links[0].from_socket
        base=self.teinte(roche,.49,.84)
        base=self.melange(1.,base,(.97,1.026,1.01,1.),'MULTIPLY')
        self.t.links.new(self.melange(ouest,roche,base),sol.inputs[1])
        tapis=sol.inputs[2].links[0].from_socket
        herbe=self.teinte(tapis,.80,.81)
        sousbois=self.melange(variations.outputs[0],(.051,.065,.022,1.),(.020,.049,.019,1.))
        feuille=self.melange(self.seuil(variations.outputs[0],.39,.63),herbe,sousbois)
        self.t.links.new(self.melange(ouest,tapis,feuille),sol.inputs[2])
    def assises(self,u):
        # Coordonnées de la face du soubassement. Lits de différentes hauteurs.
        v=self.n('CombineXYZ','Développé des assises',u,self.xyz[2],0.)
        bruit=self.n('TexNoise','Taille et grain des blocs',self.geo)
        bruit.inputs['Scale'].default_value=2.4
        bruit.inputs['Detail'].default_value=5.5
        pierre=self.n('TexBrick','Appareil de granit de la terrasse',v.outputs[0])
        pierre.offset=.44
        pierre.offset_frequency=2
        for cle,val in [('Color1',(.161,.146,.124,1.)),('Color2',(.322,.292,.251,1.)),('Mortar',(.113,.105,.087,1.)),('Scale',1.),('Mortar Size',.011),('Mortar Smooth',.62),('Brick Width',.54),('Row Height',.26)]:
            pierre.inputs[cle].default_value=val
        grain=self.melange(bruit.outputs[0],(.43,.45,.44,1.),(1.51,1.49,1.42,1.))
        return self.melange(1.,pierre.outputs[0],grain,'MULTIPLY')
    def parvis(self):
        x,y,z=self.xyz
        # Ombre brune enregistrée sur le scan. Adoucir la frontière qui coïncide
        # avec la reprise du soubassement à l'altitude 68 m, conserver la patine.
        zone=self.fois(self.seuil(x,-52.,-55.),self.seuil(x,-67.,-64.),
            self.seuil(y,-23.,-19.),self.seuil(y,5.,1.8),
            self.seuil(z,67.25,68.30),self.seuil(z,80.6,78.))
        c=self.bs.inputs['Base Color'].links[0].from_socket
        val=self.n('RGBToBW','Densité du relevé',c).outputs[0]
        # La courbe compense les valeurs moyennes, sans transformer les percements en aplats gris.
        masque=self.fois(zone,self.seuil(val,.005,.026),self.seuil(val,.22,.082))
        pierre=self.teinte(c,.54,2.52)
        parement=self.melange(masque,c,pierre)
        # La face nord du grand contrefort était intégralement noire dans l'atlas.
        # Laisser l'éclairage du moteur déterminer sa densité et conserver le relief.
        retour=self.fois(self.seuil(y,-23.4,-24.5),self.seuil(y,-27.8,-26.4),
            self.seuil(x,-51.,-57.5),self.seuil(x,-66.,-63.5),
            self.seuil(z,52.,57.),self.seuil(z,80.,77.2),self.seuil(val,.071,.014))
        parement=self.melange(retour,parement,self.assises(x))
        # Unifier les assises de part et d'autre du raccord horizontal.
        face=self.fois(self.seuil(x,-52.,-54.),self.seuil(x,-59.,-56.9),
            self.seuil(y,-12.,-9.2),self.seuil(y,4.8,2.3),self.seuil(z,66.7,68.6),
            self.seuil(z,79.35,77.7),self.seuil(val,.25,.10),.53)
        self.sortie(c,self.melange(face,parement,self.assises(y)))
        emission=self.bs.inputs['Emission Strength']
        if not emission.is_linked:
            base=emission.default_value
            self.t.links.new(self.melange(retour,(base,)*3+(1.,),(.105,.105,.105,1.)),emission)

def appliquer(s):
    if s.get('nuances_ouest'):return
    print('Lisière',lisiere.appliquer(s),flush=True)
    for mat in list(bpy.data.materials):
        if mat.name=='Talus • feuilles de haie':
            # Tons plus ouverts pour les jeunes pousses et le dessous du limbe.
            r=next(n for n in mat.node_tree.nodes if n.label=='Feuillage')
            for e,c in zip(r.color_ramp.elements,[(.030,.050,.017),(.047,.085,.022),(.084,.141,.039),(.131,.183,.052),(.227,.279,.071)]):
                e.color=(*c,1.)
        elif mat.name=='Feuillage estival':Graphe(mat).feuillage()
        elif mat.name.startswith('Versants •'):Graphe(mat).versant()
        elif mat.name in ['Granite, ardoise et jardins   ·   0'+i for i in ('3','4')]:Graphe(mat).parvis()
    s['nuances_ouest']=1
