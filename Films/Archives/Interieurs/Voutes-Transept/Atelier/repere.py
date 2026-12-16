"""Relever l'encombrement des mailles dans le repère HT du master."""
import bpy,sys,numpy as np,math,os,collections,json,csv
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
def fixe(o):
    if o.parent:return fixe(o.parent)@o.matrix_parent_inverse@o.matrix_basis
    return o.matrix_basis.copy()
def geometrie(o,T,tri=False):
    me=o.data
    M=np.array(T@fixe(o))
    vs=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',vs)
    if o.get('VT') in ('TC','SM'):
        from profils import deformee
        deformee(o,vs.reshape(-1,3))
    v=vs.reshape((-1,3))@M[:3,:3].T+M[:3,3]
    if not tri:return v
    t=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',t)
    return v,t.reshape(-1,3)
def boite(o,T):
    if o.get('VT') in ('TC','SM'):return geometrie(o,T)
    bb=np.array(o.bound_box)
    if np.all(bb==-1):return geometrie(o,T)
    M=np.array(T@fixe(o))
    return bb@M[:3,:3].T+M[:3,3]
