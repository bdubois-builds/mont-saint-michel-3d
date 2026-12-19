"""Extraction des triangles évalués et limites des objets dans les trois secteurs de contrôle."""
from atlas import *
from repere import local,monde
from inspection import etiquette
import zipfile,io
ref={q[0]:i for i,q in enumerate(json.load((D/'v46.json').open()))}
emprises={'r':([3,-19,72],[39,18,106]),'m':([35,11,74],[54,34,100]),'f':([-103,-111,4],[-48,-47,33])}
def test(p,i):
    a,b=emprises[i]
    if i!='f':p=local(p)
    return (p.min(0)<b).all() and (p.max(0)>a).all()
def region(sc,nom):
    obs=objets(sc);inf={};liste={i:[]for i in emprises}
    for o in obs:
        if o.hide_viewport or o.hide_get():o.hide_viewport=False;o.hide_set(False)
        for mod in o.modifiers:
            if mod.show_render!=mod.show_viewport:mod.show_viewport=mod.show_render
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    with zipfile.ZipFile('zone-'+nom+'.npz','w',compression=zipfile.ZIP_DEFLATED,compresslevel=2)as zz:
        def ecrire(id,q):
            b=io.BytesIO()
            np.lib.format.write_array(b,q,allow_pickle=False)
            zz.writestr(id+'.npy',b.getvalue())
        for j,o in enumerate(obs):
            if o.type!='MESH' or o.name.startswith(('Pleine mer','La baie •','Atmosphère de','Modèle •')):continue
            a=o.evaluated_get(dg)
            M=np.asarray(a.matrix_world)
            v=np.asarray(a.bound_box)@M[:3,:3].T+M[:3,3]
            e=[k for k in emprises if test(v,k)]
            if not e:continue
            m=a.data
            if not len(m.loop_triangles):continue
            v=array(m.vertices,'co',3,'f')@M[:3,:3].T+M[:3,3]
            id=ref.get(o.name,6000+j);z=str(id)
            t=array(m.loop_triangles,'vertices',3)
            isec=np.zeros(len(t),bool);scores=[]
            for i in e:
                v1=v if i=='f' else local(v);u1,u2=emprises[i]
                if not test(v,i):continue
                c=(v1[t].min(1)<u2).all(1)&(v1[t].max(1)>u1).all(1)
                if c.sum()==0:continue
                isec|=c;liste[i].append(o.name);scores.append(i)
            if not scores:continue
            keep=not etiquette(o.name) or o.name.startswith('V57 •')
            if not keep:continue
            mats=[m.name if m else '-'for m in m.materials]
            mod=[(r.name,r.type)for r in o.modifiers]
            inf[z]=[o.name,len(t),scores,mats,mod,o.data.users,bool(o.library),bool(o.data.library),len(o.data.polygons),np.round(v.min(0),2).tolist(),np.round(v.max(0),2).tolist()]
            assert np.isfinite(v).all()
            tf=array(m.loop_triangles,'polygon_index')[isec]
            tm=array(m.polygons,'material_index')[tf]
            ve,inv=np.unique(t[isec].ravel(),return_inverse=True)
            ecrire(z+'v',v[ve].astype('f'));ecrire(z+'t',inv.reshape(-1,3).astype('i'));ecrire(z+'m',tm.astype('H'))
            ecrire(z+'a',tf)
            if id in (4,5,6,7,17,147,482,1008,3715,3717,3718,4250,584,1498,1502) or (id in range(1498,1507)):
                r=o.data;vv=array(r.vertices,'co',3,'f')@M[:3,:3].T+M[:3,3]
                ecrire(z+'rv',vv.astype('f'));ecrire(z+'rt',array(r.loop_triangles,'vertices',3));ecrire(z+'rf',array(r.loop_triangles,'polygon_index'))
                ecrire(z+'rm',array(r.polygons,'material_index'))
    Path('zone-'+nom+'.json').write_text(json.dumps(inf,ensure_ascii=False))
    Path('cadre-'+nom+'.json').write_text(json.dumps(liste,ensure_ascii=False))
    print('secteur',nom,len(inf),[len(u)for u in liste.values()])
if __name__=='__main__':region(charger(sys.argv[1]),sys.argv[2])

