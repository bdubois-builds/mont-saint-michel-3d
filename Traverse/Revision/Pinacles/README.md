# Mont-Saint-Michel · Pinnacles of the choir

This revision builds on the complete façades scene from local commit `dd2a738` on `revision/fidelite-mont`. It changes the stone pinnacles of the Gothic east end and their lower rail. The central spire, angel, roof finial, church windows and route remain as in the preceding scene. The eleven branch heads and four pull request heads on GitHub were checked at the start and end of the review. The manifests in `mesures/branches*.txt` agree with the inventory for the preceding revision.

## Opening the files

The complete delivery contains the following files. Git holds the scripts, inputs and measurement records in `Traverse/Revision/Pinacles`. The large assets and viewer travel separately.

| File | Use |
|---|---|
| `Pinnacles.html` | Offline viewer with a movable split, fourteen pairs of renders, a south photo comparison and selectable sections of the forty principal pinnacles. Open in a browser after downloading. |
| `Pinnacles.pdf` | Twelve pages with photographs, renders, measured sections, an index of heights and sources. |
| `Sections.pdf` | Six cross-sections on one sheet. |
| `Traverse-Pinacles.blend` | The entire Mont in Blender 4.5 LTS, with the walk camera still active. The 337 packed images retain their original hashes. |
| `Etude-Pinacles.blend` | Small editable study. The 40 crowns are in collection 01, the new tracery in 02, the supports and flying buttresses in 03. The study keeps the original coordinates. Its lighting and background are separate, with no village or church behind the crowns. |
| `Guide.md` | Existing instructions in French for walking the complete scene. Keep the supporting folders next to that file. |

For a close inspection use the **Abbaye • vues des pinacles** camera collection at frame 398. Select a camera and use *View → Cameras → Set Active Object as Camera*. The comparison uses the aspect ratios in `atelier/prises.json`. Each full-scene render has its own settings in a JSON file beside the PNG. Scene markers take over the active camera when playing the original film.

- **14-Parapet** follows the supplied four-pinnacle view using an approximate camera fit. The eastern plinths read R08, R07, R06 and R05 from left to right. **01-Terrasse** uses a wider angle. **11-Arc** shows the carved leaves against the sky.
- **13-AlSepPhoenix** matches the modern south photograph. The interactive **Photo** control compares this photograph with the new render. The view was fitted using sixteen selected tips on the starting scene. Its 0.83 px median residual is a fitting statistic. It cannot validate the geometry independently.
- **02-Dentelle** shows the five-sided crown at E03. **06-Fleuron** shows its terminal flower. The gilded cross behind it is a separate roof ornament.
- **08-Nord** and **12-Rives** show the north-side exceptions. The two outboard pinnacles on E09 and E10 are taller than their southern counterparts. The two low heads on R09 and R10 are shorter than the previous repeated form.

## Geometry and evidence

Each main pinnacle is individually editable. The support objects retain their original names. The construction in [pinacles.py](atelier/pinacles.py) removes complete groups of old ornaments after checking their connectivity. The source SHA-256 is enforced because vertex indices belong to that exact revision. [operations.json](mesures/operations.json) records the affected objects, heights, film and hashes.

| Group | Quantity | Change |
|---|---:|---|
| I | 9 | Clerestory pinnacles. Individually oriented square tapers and gables beside the roof rail. |
| M | 11 | Intermediate piers, including two flanking the stair. The survey separates their axes from the main buttress lines. |
| E | 10 | Nine outside heads and the stair tower. Each of the nine includes five smaller pinnacles. E03 has five corner shafts alternating with five gable finials. |
| R | 10 | Chapel terrace. Eight tall heads and two lower remains. R10 has a longer plan than R09. |

The aligned 2022 drone survey supplies heights and profiles. [The fitted axes](mesures/orientation.csv) use a robust fit over multiple cuts between the principal projections. Angles point to the first vertex of the polygon. [Crown levels](mesures/couronne.csv) distinguish the two sets of five projections on E03. The prominent crocket courses on this pinnacle appear at intervals close to 1.20 m. Physical profiles of the terminal flowers, leaf edges, paired lancets in the blind gables and joints are interpretations. The new geometry reuses the buttress granite and varies the lichen masks on the carvings and sheltered stone.

The chapel rail follows the ten existing plinths. The new stonework includes 69 openwork units and three local extensions of the support below the rail. The inner forms follow the supplied photograph. Motif counts away from that viewpoint are inferred. The older print of the Dentelle shows different losses. Where modern views confirm complete tips the reconstruction follows those views. R09 and R10 use the surviving edges of the 2022 surface with maximum elevations near 94.38 m. No clear modern view in the material examined here confirms their present condition. The upper reaches of both are sparsely sampled.

## Verification and limits

[Reading the measurements](mesures/radiales.md) explains the fixed radial windows, missing directions and sampling grids. Section widths and positions were fitted to the same survey used in the comparisons. Printed precision supports reproducibility in the coordinate system of the project. It does not imply equivalent physical accuracy on site.

Two grids retain 160,574 directions with a return in the survey and in both meshes. Median absolute radial difference falls from 7.01 to 2.51 cm and the 90th percentile from 21.00 to 10.64 cm. The median improves for all 40 on each grid. On 39,192 shared directions the difference grows. The largest remaining difference is 59.8 cm near an outboard ornament on E09. Rays may switch between a projecting leaf, a shaft and a deeper surface. These surface comparisons exclude the upper space where the earlier file continued above R09 and R10.

[Mesh tests](mesures/verification.json) examine closed boundaries, signed volume, UV area, intersections within individual stones and connection to retained masonry through the graph of contacts. The joints deliberately overlap slightly to keep the solids seated. The checks cover 6,224 pinnacle pieces and 637 rail pieces. The openings pass 138 test rays on the new rail. The new stone materials have no glass or alpha transmission. The two inventories retain the same 3,109 faces with collapsed UV areas previously noted on unrelated signs and props.

All fourteen before and after render pairs use the same pose, exposure, size and sampling per camera in Cycles on CPU. The 5–8 samples per view and denoising are for review. The reference photographs have different light. In particular, the observed lichen is patchier, and the appearance of glass and distant roof surfaces differs from the rendered scene. This revision leaves the glazing and surrounding roofs unchanged.

## Reproduction

Use a separate working copy of the delivery. Keep the original scene from the façades revision separate. Set the three input paths below to the starting .blend, the original survey GLB and a new working directory. Scripts for Blender use Python 3.11 with bpy 4.5.17, NumPy and Pillow. Other scripts use Python 3.12 with NumPy, SciPy, Pillow, ReportLab, PyMuPDF and Liberation fonts. The walking test needs C++17. Run the stages in sequence on a 16 GiB host. Allow a new output filename for each Blender save. Saving a fresh copy may change its binary hash.

```bash
src=../Facades/Traverse-Facades.blend
glb=../media/Sources-geographiques/sources/modeles/Drones-Center.glb
tmp=$(mktemp -d)
out=Traverse-Pinacles.blend
fit=mesures/recalage_Drones.json
axes=mesures/orientation.csv

python3.12 atelier/mesurer.py "$glb" "$fit" mesures/axes.csv mesures
python3.12 atelier/saillies.py "$glb" "$fit" "$axes" mesures/saillies.csv
python3.12 atelier/nord.py "$glb" "$fit" "$axes" mesures/nord.csv
python3.12 atelier/south-camera.py
python3.12 atelier/gallery-camera.py
python3.11 atelier/assembler.py "$src" "$out"
python3.11 atelier/verifier.py "$src" "$out" "$tmp"
python3.12 atelier/test_profils.py
python3.12 atelier/profils.py "$glb" "$fit" "$axes" "$tmp/avant.npz" "$tmp/apres.npz" mesures
python3.12 atelier/planche_coupes.py "$glb" "$fit" "$axes" "$tmp/avant.npz" "$tmp/apres.npz" Sections.pdf
python3.11 atelier/etude.py "$out" Etude-Pinacles.blend
python3.11 atelier/cadres.py "$src" avant
python3.11 atelier/cadres.py "$out" apres
python3.11 atelier/geotest.py . "$out"
python3.12 atelier/album.py
python3.12 atelier/livret.py
```

The geometric measurements are supplied with the archive. Rebuilding the Blender scene and inspecting the viewer do not require downloading the GLB. The two camera fitting scripts report their fitted coordinates. The adopted cameras are stored in `atelier/prises.json`.

## Attribution

- [Le Mont Saint Michel](https://sketchfab.com/3d-models/le-mont-saint-michel-1ee28153b0954635999a2c897c0fad59), Drones-Center for the Centre des monuments nationaux, 2022. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Recalibrated and sectioned to inform the revised geometry.
- [Mont Saint-Michel – Abbaye – Chevet](https://commons.wikimedia.org/wiki/File:Mont_Saint-Michel_-_Abbaye_-_Chevet.jpg), AlSepPhoenix, via Wikimedia Commons. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The distributed JPEG is the Commons preview. The viewer scales and clips it for comparison.
- The supplied terrace and exterior views and historical print were used as visual references. Only the selected image coordinates are included for the supplied terrace photograph. See `Credits-modele.md`, `Licences-modele.md`, `Licences-references.md` and `GPL-3.0.txt` in the full delivery for the inherited model and code.
