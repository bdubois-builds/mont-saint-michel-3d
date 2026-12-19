"""Consolidation en un nouveau master. Usage avec Python, bpy 4.5, Shapely 2.1, NumPy et SciPy."""
import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy,numpy as np
from extraire import extraire
import verger,emprise,basse,liberte,toitures,tour_boucle as tb
D=Path(__file__).resolve().parents[1]
def sha(f):return hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
SOURCE='f99d4f141da6af56d65a733e7a1ba73c68b095e460a28864782b0320d98c8ccc'
COL='V41 • Recalage du front est'
def camera(s,col):
    T=np.loadtxt(D/'Mesures/trajet_boucle.csv',delimiter=',',skiprows=1)
    from scipy.interpolate import CubicSpline
    # Conserver le rythme du parcours, revenir du côté ville de la nouvelle courtine haute.
    i=T[:,0];Y=T[:,5];x=T[:,4]
    idx=(i>485)&(i<767)
    noeuds=np.array([485,517,541,567,594,638,679,707,726,748,767])
    dest=x[noeuds-1].copy()
    for k,j in enumerate(noeuds):
        if 517<=j<=726:
            y=Y[j-1];dest[k]=min(x[j-1],emprise.ligne(y)-1.12)
    C=CubicSpline(noeuds,dest-x[noeuds-1],bc_type='clamped')
    T[idx,4]+=C(i[idx])
    np.savetxt(D/'Mesures/trajet_V41.csv',T,fmt='%.6f',header='image,secondes,indice,distance,x,y,z,azimut,site,focale,IL',comments='',delimiter=',')
    cam=bpy.data.cameras.new('V41 • Optique des remparts');cam.clip_start=.025;cam.clip_end=22000.
    o=bpy.data.objects.new('V41 • Remparts • Liberté, Basse, Boucle, Nord',cam);col.objects.link(o)
    o.rotation_mode='XYZ'
    for ob,parts in [(o,[('location',j,T[:,4+j]) for j in range(3)]+[('rotation_euler',0,np.deg2rad(T[:,8]+90)),('rotation_euler',2,np.deg2rad(T[:,7]-90))]),(cam,[('lens',0,T[:,9])])]:
        a=bpy.data.actions.new(ob.name);ob.animation_data_create()
        for ch,n,y in parts:
            f=a.fcurves.new(ch,index=n);f.keyframe_points.add(len(T));f.keyframe_points.foreach_set('co',np.c_[i,y].astype('f').ravel())
            for p in f.keyframe_points:p.interpolation='LINEAR'
            f.update()
        ob.animation_data.action=a;ob.animation_data.action_slot=a.slots[0]
    return o.name
def tour(s):
    # La nouvelle ZW concerne le parapet et le seuil du logis. Le faîte et les souches sont des niveaux absolus.
    tb.ZW=17.93;tb.EGOUT=21.05-tb.ZW;tb.RIVE=20.85-tb.ZW;tb.BRISIS=22.15-tb.ZW;tb.FAITE=28.30-tb.ZW
    c=bpy.data.collections.new('V41 • Tour Boucle • restitution PR 40 recalée')
    s.collection.children.link(c)
    obs=tb.logis(c)+tb.parapet(c)+tb.guerite(c)+tb.rempart(c)
    bilan=tb.ancien_etat(s)
    for o in obs:
        o.name=o.name.replace('V40 •','V41 •')
        o['source']='PR 40 • 02c97185b3c3084170800ef0ae1a63acef591a88 • ZW révisé'
    # Les modificateurs de coupe remplacent la nappe interpolée du module d'origine.
    return dict(objets=[o.name for o in obs],masques=bilan,plateforme=tb.ZW,faite=tb.ZW+tb.FAITE)
def verifier(s):
    assert not any(l.is_missing for l in bpy.data.libraries)
    assert any(l.filepath=='//../../Tournage/Traverse-Tournage.blend' for l in bpy.data.libraries)
    assert len(s.collection.children['V40 • Raccords du Mont'].objects)==126
    assert s.collection.children['Jardin sud • Les quatre bancs']
    assert s.collection.children[COL]
    assert all(not o.hide_render for o in s.collection.children[COL].objects if o.type=='MESH')
    return len(s.objects)
if __name__=='__main__':
    src=Path(sys.argv[1]).resolve();relire=len(sys.argv)==2
    if not relire:
        dst=Path(sys.argv[2]).resolve();assert not dst.exists() and sha(src)==SOURCE
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    s=bpy.context.scene;c=s.camera;img=s.frame_current
    if relire:
        assert sha(src)==(D/'Mesures/master.sha256').read_text().split()[0]
        d=json.loads((D/'Mesures/construction.json').read_text())
        assert c.name==d['camera'] and img==d['frame'] and verifier(s)==d['objets']
        s.frame_set(398);extraire(s,'apres');print('Relecture complète')
    else:
        d=dict(camera=c.name,frame=img,anciens=len(s.objects))
        s.frame_set(398)
        col=bpy.data.collections.new(COL);s.collection.children.link(col)
        d['Boucle']=tour(s);print('Boucle',len(d['Boucle']['objets']))
        d['coupes']=emprise.appliquer(s,col);print('Réserves',len(d['coupes']))
        for k,m in [('Basse',basse),('Liberté',liberte),('toits',toitures),('L06',verger)]:
            d[k]=m.appliquer(s,col);print(k,d[k])
        d['variante']=camera(s,col)
        s.frame_set(img);bpy.context.view_layer.update()
        d['objets']=verifier(s);assert s.camera==c
        (D/'Mesures/construction.json').write_text(json.dumps(d,ensure_ascii=False,indent=2,default=str))
        bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
        h=sha(dst);print(h);(D/'Mesures/master.sha256').write_text(h+'  Calage/Scenes/Mont-V41.blend\n')
