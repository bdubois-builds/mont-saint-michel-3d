"""Lumière du jour sur le Mont. Trois conditions fixées en commun pour les deux scènes."""
import math,bpy
from mathutils import Vector

def installer(sc):
    sc.world=bpy.data.worlds.new('Ciel de la baie');sc.world.use_nodes=True
    t=sc.world.node_tree
    sky=t.nodes['Background'];sky.inputs[0].default_value=(.735,.833,1,1)
    sky.inputs[1].default_value=1.023
    jour=t.nodes.new('ShaderNodeTexSky')
    jour.sky_type='NISHITA';jour.sun_disc=False
    jour.air_density=1.15;jour.dust_density=1.243
    jour.sun_elevation=.583;jour.sun_rotation=2.90
    jour.location=(-780,425)
    air=t.nodes.new('ShaderNodeBackground');air.location=(-461,423)
    air.inputs[1].default_value=.183
    # En dessous de l'horizon, le fond de studio rejoint la teinte atmosphérique du lointain.
    # Ne pas représenter la baie par un terrain imaginaire.
    co=t.nodes.new('ShaderNodeTexCoord');co.location=(-1234,1044)
    z=t.nodes.new('ShaderNodeSeparateXYZ');z.location=(-1006,1044)
    t.links.new(co.outputs['Generated'],z.inputs[0])
    sat=t.nodes.new('ShaderNodeMapRange');sat.location=(-820,990)
    t.links.new(z.outputs['Z'],sat.inputs['Value'])
    sat.inputs['From Min'].default_value=-.006;sat.inputs['From Max'].default_value=.156
    fond=t.nodes.new('ShaderNodeMixRGB');fond.location=(-614,648)
    t.links.new(sat.outputs[0],fond.inputs[0])
    fond.inputs[1].default_value=(4.13,5.46,6.39,1)
    t.links.new(jour.outputs[0],fond.inputs[2])
    t.links.new(fond.outputs[0],air.inputs[0])
    ray=t.nodes.new('ShaderNodeLightPath');ray.location=(-492,835)
    mix=t.nodes.new('ShaderNodeMixShader');mix.location=(84,390)
    t.links.new(ray.outputs[0],mix.inputs[0]);t.links.new(sky.outputs[0],mix.inputs[1])
    t.links.new(air.outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],t.nodes['World Output'].inputs[0])
    light=bpy.data.lights.new('Soleil du matin','SUN')
    ob=bpy.data.objects.new('Soleil du matin',light);sc.collection.objects.link(ob)
    def lumiere(nom):
        diffus=nom=='Diffus';soir=nom in ('Matin','Baie','Oratoire','Nef','Panorama')
        sc.view_settings.exposure=.39 if not soir else .22
        light.energy=.76 if diffus else 5.48 if soir else 4.68
        light.angle=.62 if diffus else .042 if soir else .061
        light.color=(.98,.968,.961) if diffus else (1.,.817,.66) if soir else (1.,.921,.792)
        sky.inputs[0].default_value=(.825,.872,.952,1)if diffus else (.697,.821,1,1)
        sky.inputs[1].default_value=1.68 if diffus else .979 if soir else 1.193
        jour.sun_elevation=.412 if soir else .682
        air.inputs[1].default_value=.196 if soir else .133
        ob.rotation_euler=Vector((-1.267,.317,-.591) if soir else (1.08,.733,-.66) if nom in ('Gabriel','Fanils','Guerite','Cour','Enclos','Couesnon','Parvis','Moulin','Acces','Tour','Ciel') else (-1.01,.912,-.804)).to_track_quat('-Z','Y').to_euler()
        if nom in ('Pans','GrandeRue','RueHaute'):
            sc.view_settings.exposure=1.38
            sky.inputs[1].default_value=2.31
            light.energy=3.77
            ob.rotation_euler=Vector((.402,.55,-3.45)).to_track_quat('-Z','Y').to_euler()
    lumiere('Nef')
    return lumiere
