"""Rendus de comparaison en mémoire. Ne modifie pas la marée ni les caméras enregistrées dans le master."""
from plateau import *
from prises import vise,soleil,vues
from math import radians
etat=sys.argv[1]
largeur=int(sys.argv[2])
spp=int(sys.argv[3])
d=Path('photos');d.mkdir(exist_ok=True)
if not etat.startswith('Avant'):
    from fanils import appliquer
    stats=appliquer(s);save(d/(etat+'-objets.json'),stats)
# Niveau de prise de vue en jusant. Le sable et les murs sont découverts.
for ob in s.objects:
    if ob.name.startswith('Pleine mer')and ob.type=='MESH':
        print('EAU',ob.name,list(ob.location));ob.location.z-=2.16
r.resolution_x=largeur;r.resolution_y=round(largeur*2/3)
r.image_settings.file_format='JPEG';r.image_settings.quality=95
c.samples=spp;c.adaptive_threshold=.024 if largeur>2000 else .045;c.adaptive_min_samples=min(spp,12)
c.use_light_tree=True
bpy.context.view_layer.update()
for k in sys.argv[4:]:
    p=d/(etat+'-'+k)
    if p.with_suffix('.jpg').exists():raise ValueError(p)
    cam=vise(s,k,s.collection);s.camera=cam
    reg=soleil(s,k)
    r.filepath=str(p.resolve())+'.jpg'
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    save(p.with_suffix('.json'),dict(modele=h,revision="V37" if etat.startswith("Avant")else "V38",gpu=gpu,vue=k,position=list(cam.location),euler=list(cam.rotation_euler),focale=cam.data.lens,taille=[r.resolution_x,r.resolution_y],profil=s.view_settings.look,echantillons=spp,reglages=reg,mer_abaissee=2.16,monde=s.world.name,temps=time.time()-debut))
    print('PHOTO',k,'terminée',time.time()-debut,flush=True)
print('FIN',flush=True)
