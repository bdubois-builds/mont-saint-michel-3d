"""Sonde la Grande Rue : largeur entre façades et objets touchés à gauche/droite de l'axe, à plusieurs hauteurs."""
import bpy, json, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; st = json.load(open(a[0]))
s = bpy.context.scene; s.frame_set(398); dg = bpy.context.evaluated_depsgraph_get()
out = []
for p in st:
    hit, loc, *_ = s.ray_cast(dg, Vector((p["x"], p["y"], p["z"] + 1.75)), Vector((0, 0, -1)), distance=3.5)
    z = loc.z if hit else p["z"]
    t = Vector((p["tx"], p["ty"], 0)); n = Vector((-t.y, t.x, 0))  # n = gauche
    rec = dict(s=p["s"], x=p["x"], y=p["y"], z=round(z, 3), g=[], d=[])
    for h in (1.2, 3.6, 6.0, 8.5):
        o = Vector((p["x"], p["y"], z + h))
        for key, dirv in (("g", n), ("d", -n)):
            ok, l, nor, idx, ob, _ = s.ray_cast(dg, o, dirv, distance=25.)
            rec[key].append(dict(h=h, dist=round((l - o).length, 3) if ok else None, ob=ob.name if ok else None, n=[round(c, 3) for c in nor] if ok else None))
    out.append(rec)
json.dump(out, open(a[1], "w"), ensure_ascii=False)
print("SONDE", len(out))
