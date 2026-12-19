"""Joints transversaux à relief optique sur pierre continue. Aucun interstice traversant."""
import bpy
import numpy as np

def axe(V):
    xy=V[:,:2];xy=xy-xy.mean(axis=0)
    a=np.linalg.eigh(xy.T@xy)[1][:,1]
    return a if a[0]>0 else -a

def joint(m):
    k='V40 • '+m.name.split(' • ')[-1]+' • coupes'
    if k in bpy.data.materials:return bpy.data.materials[k]
    m=m.copy();m.name=k
    t=m.node_tree;n=t.nodes;link=t.links.new;bs=n.get('Principled BSDF')
    def add(t,x,y):
        o=n.new('ShaderNode'+t);o.location=(x,y);return o
    s=add('UVMap',-1070,-1170);s.uv_map='UVMap'
    x=add('SeparateXYZ',-864,-1170);link(s.outputs[0],x.inputs[0])
    def calc(op,w,b,x):
        q=add('Math',x,-1170);q.operation=op
        link(w,q.inputs[0]);q.inputs[1].default_value=b;return q.outputs[0]
    distance=calc('PINGPONG',x.outputs[0],.5,-640)
    profil=calc('MINIMUM',calc('MULTIPLY',distance,88,-421),1,-222)
    k=add('MixRGB',92,-1170)
    link(profil,k.inputs[0]);k.inputs[1].default_value=(.039,.035,.029,1)
    link(bs.inputs['Base Color'].links[0].from_socket,k.inputs[2])
    link(k.outputs[0],bs.inputs['Base Color'])
    b=add('Bump',300,-923);b.inputs['Distance'].default_value=.004;b.inputs['Strength'].default_value=.63
    link(bs.inputs['Normal'].links[0].from_socket,b.inputs['Normal']);link(profil,b.inputs['Height'])
    link(b.outputs['Normal'],bs.inputs['Normal'])
    return m
