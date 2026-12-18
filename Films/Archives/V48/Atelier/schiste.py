"""Schiste bleuté des logis. Variations par ardoise et veinage dans le repère métrique."""
import bpy
def palette():
    noms=[]
    for i,t in enumerate([.84,.94,1.,1.052,1.19,1.31]):
        t*=.586
        n='V48 • Ardoise des logis %02d'%(i+1);noms.append(n)
        assert not bpy.data.materials.get(n)
        m=bpy.data.materials.new(n);m.use_nodes=True
        m.diffuse_color=(.142*t,.154*t,.174*t,1)
        nodes=m.node_tree.nodes;lie=m.node_tree.links.new
        def noeud(genre,x,y):
            p=nodes.new('ShaderNode'+genre);p.location=x,y;return p
        bs=nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.585
        tex=noeud('TexCoord',-1040,45)
        bruit=noeud('TexNoise',-830,110);bruit.inputs['Scale'].default_value=4.15
        bruit.inputs['Detail'].default_value=6.5;bruit.inputs['Roughness'].default_value=.718
        lie(tex.outputs['Object'],bruit.inputs['Vector'])
        ramp=noeud('ValToRGB',-514,160)
        a,b=ramp.color_ramp.elements
        a.position=.258;a.color=(.079*t,.087*t,.106*t,1.)
        b.position=.708;b.color=(.196*t,.207*t,.228*t,1.)
        c=ramp.color_ramp.elements.new(.776);c.color=(.321,.302,.234,1.)
        lie(bruit.outputs['Fac'],ramp.inputs['Fac']);lie(ramp.outputs['Color'],bs.inputs['Base Color'])
        grain=noeud('TexNoise',-779,-295);grain.inputs['Scale'].default_value=57.
        grain.inputs['Detail'].default_value=3.8
        lie(tex.outputs['Object'],grain.inputs['Vector'])
        bump=noeud('Bump',-423,-238);bump.inputs['Strength'].default_value=.32
        bump.inputs['Distance'].default_value=.007
        lie(grain.outputs['Fac'],bump.inputs['Height']);lie(bump.outputs['Normal'],bs.inputs['Normal'])
    return noms
