"""Rendre la passe Couleur diffuse seule, sans éclairage direct ni indirect."""
from pathlib import Path
import argparse
import hashlib
import json
import time

from rejouer import ATELIER, lire, somme

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('ids',nargs='*',default=['B07','F02','A07','I01','J07'])
    ap.add_argument('--plans',type=Path,default=ATELIER/'tirages.json')
    args=ap.parse_args()
    prises={q['id']:q for q in json.loads(args.plans.read_text())}
    if not set(args.ids)<=set(prises):
        ap.error('Caméra inconnue.')
    if not Path('lumieres.json').is_file():
        ap.error('Lancer un tirage dans le même dossier avant de reprendre ces passes.')
    import plateau as pl
    s,r,c=pl.s,pl.r,pl.c
    dossier=Path('Controle')
    dossier.mkdir(exist_ok=True)
    calque=pl.bpy.context.view_layer
    calque.use_pass_diffuse_color=True
    r.use_compositing=True
    s.use_nodes=True
    t=s.node_tree
    t.nodes.clear()
    couches=t.nodes.new('CompositorNodeRLayers')
    couches.layer=calque.name
    fin=t.nodes.new('CompositorNodeComposite')
    sorties={q.name:q for q in couches.outputs}
    print('Sorties',list(sorties),flush=True)
    col=next(sorties[k] for k in ('DiffCol','Diffuse Color','Diffuse Colour') if k in sorties)
    assert not col.is_unavailable
    t.links.new(col,fin.inputs['Image'])
    s.view_settings.look='None'
    s.view_settings.view_transform='Standard'
    s.view_settings.gamma=1.0
    c.use_denoising=False
    c.use_adaptive_sampling=False
    c.samples=8
    c.max_bounces=c.diffuse_bounces=c.glossy_bounces=c.transmission_bounces=0
    c.pixel_filter_type='BLACKMAN_HARRIS'
    r.filter_size=1.4
    r.resolution_x,r.resolution_y=3840,2160
    for k in args.ids:
        q=prises[k]
        if not k.isalnum():raise ValueError(k)
        p=dossier/('Diffus-'+k+'.jpg')
        if p.exists() or p.is_symlink() or p.with_suffix('.json').exists():raise FileExistsError(p)
        # L'orientation de la caméra, la focale et le décentrement sont ceux du tirage.
        obj=pl.obj
        ori=pl.Vector(q['look'])-pl.Vector(q['eye'])
        obj.location=q['eye']
        obj.rotation_euler=ori.to_track_quat('-Z','Y').to_euler()
        pl.cam.lens=q['mm']
        pl.cam.shift_y=q.get('shift',0)
        pl.cam.dof.use_dof='aperture' in q
        if pl.cam.dof.use_dof:
            pl.cam.dof.focus_distance=q.get('focus',ori.length)
            pl.cam.dof.aperture_fstop=q['aperture']
            pl.cam.dof.aperture_blades=9
        s.view_settings.exposure=0
        calque.update()
        assert (obj.matrix_world.translation-pl.Vector(q['eye'])).length<.001
        r.filepath=str(p.resolve())
        t0=time.time()
        pl.bpy.ops.render.render(write_still=True)
        info=dict(id=k,pass_name=col.name,sha256=somme(p),spp=c.samples,seconds=round(time.time()-t0,2))
        pl.sauver(p.with_suffix('.json'),info)
        print(info,flush=True)
if __name__=='__main__':main()
