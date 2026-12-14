"""Rend des vues à hauteur d'œil de la maquette aux positions de photos géolocalisées.
blender -b --disable-autoexec Traverse.blend -P vues.py -- vues.json sortie largeur hauteur échantillons [clé ...]
Chaque vue : key, x, y, z (sol, m NGF), az (degrés depuis le nord, sens horaire), et en option pitch, fov, h, expo,
ou fish (focale équisolide en mm, 17.7 pour une caméra d'action). Avec la variable MSM_RUE=chemin/rue.json, l'habillage
de rue.py est construit en mémoire avant les prises de vue. MSM_COMPLET=1 garde les collections intérieures de l'abbaye
(obligatoire pour toute vue de l'abbaye et de ses abords). La scène ouverte n'est pas enregistrée."""
import bpy, json, sys, math, time, os
from pathlib import Path
from mathutils import Vector, Euler
a = sys.argv[sys.argv.index("--") + 1:]
views = json.load(open(a[0])); out = Path(a[1]); W, H, N = int(a[2]), int(a[3]), int(a[4]); only = set(a[5:])
out.mkdir(parents=True, exist_ok=True)
s = bpy.context.scene
pref = bpy.context.preferences.addons["cycles"].preferences
pref.compute_device_type = "OPTIX"; pref.refresh_devices()
for d in pref.devices: d.use = d.type == "OPTIX"
print("GPU", [(d.name, d.type) for d in pref.devices if d.use], flush=True)
# Même état de référence que les films : marée de l'image 398, animations figées.
s.frame_set(398)
for ob in s.objects:
    if ob.animation_data: ob.animation_data_clear()
s.animation_data_clear()
# Pour les vues de rue, trois collections lourdes de l'abbaye sont retirées de la scène (mémoire, temps de rendu).
# ATTENTION : sans « Église haute », le bas des murs de l'abbatiale manque (trou au Saut-Gaultier, par exemple).
# Toute vue de l'abbaye, de ses abords ou de la silhouette de près se rend avec MSM_COMPLET=1 : rien n'est retiré.
if not os.environ.get("MSM_COMPLET"):
    for c in list(s.collection.children):
        if c.name.startswith(("Salles basses", "Cloître et réfectoire", "Église haute")): s.collection.children.unlink(c)
sun = s.objects.get("Soleil du sud-ouest")
if sun:
    sun.rotation_euler = Vector((.924, .337, -.334)).to_track_quat("-Z", "Y").to_euler()
    sun.data.energy = 4.05; sun.data.angle = math.radians(.68); sun.data.color = (1., .731, .458)
fill = s.objects.get("Réverbération • nord")
if fill: fill.data.energy = .32
cd = bpy.data.cameras.new("Vue de rue"); cam = bpy.data.objects.new("Vue de rue", cd); s.collection.objects.link(cam); s.camera = cam
cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36.; cd.clip_start = .065; cd.clip_end = 4000.
r = s.render; r.engine = "CYCLES"; cy = s.cycles
cy.device = "GPU"; cy.use_denoising = True; cy.denoiser = "OPTIX"; cy.samples = N
cy.use_adaptive_sampling = True; cy.adaptive_min_samples = min(8, N); cy.adaptive_threshold = .04
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transparent_max_bounces = 10; cy.transmission_bounces = 6
cy.sample_clamp_indirect = 7
r.resolution_x = W; r.resolution_y = H; r.resolution_percentage = 100; r.use_motion_blur = False; r.use_stamp = False
r.use_persistent_data = True; r.film_transparent = False
r.image_settings.file_format = "JPEG"; r.image_settings.quality = 90; r.image_settings.color_mode = "RGB"
s.use_nodes = False
if os.environ.get("MSM_RUE"):                      # habillage optionnel avant les prises de vue
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import rue
    for config in os.environ["MSM_RUE"].split(os.pathsep):
        rue.appliquer(s, config); bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
log = []
for v in views:
    if only and v["key"] not in only: continue
    z = v["z"]
    hit, loc, nor, idx, ob, _ = s.ray_cast(dg, Vector((v["x"], v["y"], z + 1.75)), Vector((0, 0, -1)), distance=3.2)
    zs = loc.z if hit else z
    eye = Vector((v["x"], v["y"], zs + v.get("h", 1.55)))
    az = math.radians(v["az"]); pitch = math.radians(v.get("pitch", -6.))
    d = Vector((math.sin(az) * math.cos(pitch), math.cos(az) * math.cos(pitch), math.sin(pitch)))
    cam.location = eye; cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if v.get("fish"):
        # Objectif de caméra d'action : projection équisolide, comparable aux photos GoPro
        cd.type = "PANO"
        tgt = cd if hasattr(cd, "panorama_type") else cd.cycles
        tgt.panorama_type = "FISHEYE_EQUISOLID"; tgt.fisheye_lens = v["fish"]; tgt.fisheye_fov = math.radians(180.)
    else:
        cd.type = "PERSP"; cd.lens = 18. / math.tan(math.radians(v.get("fov", 92.)) / 2.)
    s.view_settings.exposure = v.get("expo", .17)
    r.filepath = str(out / (v["key"] + ".jpg"))
    t = time.time(); bpy.ops.render.render(write_still=True)
    log.append(dict(key=v["key"], eye=[round(c, 2) for c in eye], sol=round(zs, 2), sol_route=z, touche=ob.name if hit else None, s=round(time.time() - t, 1)))
    print("VUE", log[-1], flush=True)
json.dump(log, open(out / "journal.json", "w"), ensure_ascii=False, indent=0)
print("FIN", len(log), flush=True)
