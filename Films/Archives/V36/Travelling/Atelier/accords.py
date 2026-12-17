"""Retouches locales sur le maillage du relevé. Le masque Versant préexistant pilote les ardoises."""
import bpy,math
import numpy as np
from mathutils import Vector as V
from mathutils.kdtree import KDTree
CLE='Chevet • accords V36'
PAN='Pose des ardoises'
PIERRE='Chevet • assises métriques'
ASSISE='Logis V35 • Assises du logis'
def boite(p,lo,hi):
    return ((p>=lo)&(p<=hi)).all(axis=1)
def appliquer(s):
    import json
    if CLE in s:return json.loads(s[CLE])
    assert 'Chevet • contrôle V35' in s
    lot={}
    # Découper les zones dans le repère du Mont, sans modifier la pente.
    for nom in ['Abbatiale','Châtelet et logis','Merveille','Tribunes et bâtiments monastiques']:
        o=s.objects[nom];d=o.data
        assert not o.library and o.matrix_world.is_identity
        v=np.empty((len(d.vertices),3),'f');d.vertices.foreach_get('co',v.ravel())
        vert=np.empty(len(d.loops),'i');d.loops.foreach_get('vertex_index',vert)
        start=np.empty(len(d.polygons),'i');d.polygons.foreach_get('loop_start',start)
        li=start[:,None]+np.arange(3)
        ix=vert[li]
        tri=np.diff(np.r_[start,len(vert)])==3
        mat=np.empty(len(ix),'i');d.polygons.foreach_get('material_index',mat)
        toit=np.empty(len(ix),bool);d.attributes['Versant'].data.foreach_get('value',toit)
        a=v[ix];p=a.mean(axis=1);x,y,z=p.T
        n=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
        n/=np.maximum(1.e-8,np.linalg.norm(n,axis=1)[:,None]);nz=n[:,2]
        valide=np.isin(mat,[j for j,m in enumerate(d.materials) if m and m.name.startswith("Granite, ardoise et jardins")])&~toit&tri
        if 'Chœur' in d.attributes:
            occ=np.empty(len(ix),bool)
            d.attributes['Chœur'].data.foreach_get('value',occ)
            valide&=~occ
        if nom=='Abbatiale':
            zone=boite(p,(-2,-34.3,83.87),(36.55,-16.87,89.18))
            chem=boite(p,(1.32,-33.,87.16),(4.26,-27.58,90.26))|boite(p,(9.81,-20.,85.04),(12.88,-17.52,90.75))|boite(p,(21.2,-24.93,87.66),(23.66,-22.94,90.55))|boite(p,(29.96,-18.95,85.61),(35.26,-13.49,89.48))
            fa=boite(p,(28.22,-19.67,83.94),(36.41,-14.04,85.55))
        elif nom=='Châtelet et logis':
            zone=boite(p,(31.4,-24.,83.68),(36.82,-16.87,85.96))|boite(p,(34.12,-15.95,77.96),(41.72,-4.69,81.55))|boite(p,(41.87,-6.25,78.36),(47.97,.283,82.58))
            chem=boite(p,(43.85,-2.97,82.75),(45.41,-1.58,84.24))
            fa=boite(p,(43.3,-5.56,78.1),(46.16,-3.41,81.26))
        elif nom=='Merveille':
            zone=boite(p,(25.45,17.17,76.77),(35.45,24.,80.88))
            fa=boite(p,(27.71,19.39,76.16),(34.18,21.89,78.86))
            chem=np.zeros(len(ix),bool)
        else:
            zone=boite(p,(-3.12,-34.33,81.23),(12.65,-24.05,87.75))
            fa=boite(p,(-3.12,-34.33,81.33),(12.65,-24.05,83.52))
            chem=np.zeros(len(ix),bool)
        # Retrouver les deux vecteurs UV du pan par ajustement sur un triangle
        # jointif. Rejeter les croupes opposées et les faces de maçonnerie.
        adj=KDTree(int(toit.sum()))
        for j in np.flatnonzero(toit&tri):adj.insert(p[j],int(j))
        adj.balance()
        val=np.empty((len(vert),2),'f');d.uv_layers[PAN].data.foreach_get('uv',val.ravel())
        pix=val[li]
        ajout=np.zeros(len(p),bool)
        for i in np.flatnonzero(zone&valide&~chem&(nz>.31)&(nz<.967)):
            for _,j,dist in adj.find_n(p[i],32):
                if dist>2.5:break
                if n[i]@n[j]<.806 or abs((p[i]-p[j])@n[j])>.272:continue
                local=a[j,1:]-a[j,0]
                if np.linalg.norm(np.cross(*local))<.003:continue
                axes=np.linalg.lstsq(local,pix[j,1:]-pix[j,0],rcond=None)[0]
                if not .227<np.linalg.norm(axes)<.82:continue
                pix[i]=(a[i]-a[j,0])@axes+pix[j,0]
                ajout[i]=True
                break
        # Pentes courtes sous le seuil de surface de la détection initiale.
        # Sur ces pans sans référence UV contiguë, projeter dans un plan commun
        # à chaque famille de normales mesurées au niveau des arêtiers.
        if nom in ('Abbatiale','Tribunes et bâtiments monastiques'):
            croupe=boite(p,(1.12,-35.08,83.48),(6.99,-28.18,87.87))
            axes=[[.85,.34,.39],[.86,-.33,.39],[.34,-.85,.41],[.33,-.69,.64]]
        elif nom=='Châtelet et logis':
            croupe=boite(p,(42.12,-5.89,78.28),(46.26,-2.12,82.49))|boite(p,(31.04,-21.6,83.81),(36.98,-16.09,85.91))
            axes=[[-.305,-.806,.506],[.73,-.12,.67],[.52,.37,.774],[.405,-.64,.65],[.878,-.16,.46]]
        else:croupe=np.zeros(len(ix),bool);axes=[]
        for i in np.flatnonzero(croupe&valide&~ajout&~chem&(nz>.269)&(nz<.936)):
            v0=np.asarray(max(axes,key=lambda k:n[i]@k));v0/=np.linalg.norm(v0)
            if n[i]@v0<.835:continue
            t=np.cross((0,0,1),v0);t/=np.linalg.norm(t)
            pix[i,:,0]=a[i]@t/3.
            pix[i,:,1]=a[i]@np.cross(v0,t)/2.7
            ajout[i]=True
        pierre=valide&~ajout&((fa&(np.abs(nz)<.44))|chem)
        if not (ajout.any() or pierre.any()):continue
        d=o.data=d.copy()
        d.attributes['Versant'].data.foreach_set('value',toit|ajout)
        val[li[ajout]]=pix[ajout]
        d.uv_layers[PAN].data.foreach_set('uv',val.ravel())
        if pierre.any():
            base=bpy.data.materials[ASSISE]
            k,l=tuple(base['msm_motif_metres'])[:2]
            act=d.uv_layers.active_index
            uv=d.uv_layers.get(PIERRE) or d.uv_layers.new(name=PIERRE)
            d.uv_layers.active_index=act;d.uv_layers[act].active_render=True
            if d.materials.find(ASSISE)<0:d.materials.append(base)
            mat[pierre]=d.materials.find(ASSISE)
            d.polygons.foreach_set('material_index',mat)
            b=np.empty_like(val);uv.data.foreach_get('uv',b.ravel())
            for i in np.flatnonzero(pierre):
                if abs(nz[i])>.73:rx=(1,0,0);ry=(0,1,0)
                else:
                    ry=(0,0,1)
                    if y[i]>15:rx=(.994,.107,0) if abs(n[i,1])>.6 else (-.107,.994,0)
                    else:rx=(.838,.545,0) if abs(n[i,1])>.65 else (-.545,.838,0)
                b[li[i],0]=a[i]@rx/k;b[li[i],1]=a[i]@ry/l
            uv.data.foreach_set('uv',b.ravel())
        d.update()
        controle=np.empty_like(v);d.vertices.foreach_get('co',controle.ravel())
        assert np.array_equal(controle,v) and len(d.loops)==len(vert)
        assert np.isfinite(pix[ajout]).all()
        if pierre.any():assert np.isfinite(b[li[pierre]]).all()
        print("Surfaces",nom,int(ajout.sum()),int(pierre.sum()),flush=True)
        lot[nom]=dict(versant=int(ajout.sum()),granit=int(pierre.sum()),sommets=len(v))
    s[CLE]=json.dumps(lot,ensure_ascii=False)
    print('ACCORDS',lot,flush=True)
    return lot

