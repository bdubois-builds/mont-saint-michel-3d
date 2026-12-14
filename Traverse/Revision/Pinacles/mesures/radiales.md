# How to read the pinnacle sections

The **grey outline** in each drawing follows the 2022 Drones-Center survey. The **orange outline** follows the previous scene. The **green outline** follows the revised stonework. Each pair is shown from above with the same centre and scale. The little cross marks the fitted axis of the pyramid. A scale bar applies only to the pair that contains it.

Each drawing shows the outermost stone surface along 720 directions. The number in centimetres gives the median absolute difference in radius from the survey, on up to 48 directions common to the survey and both versions. A projecting leaf, a colonnette or the back of an adjoining buttress can determine the visible limit of a section. The survey smooths some details such as small crockets.

## Which parts are measured

The scripts take horizontal cuts through the calibrated triangles in world coordinates. Each pinnacle has one fixed centre, estimated from the survey in `orientation.csv`. Neither scene gets a separate alignment. The search stops at a fixed radius to avoid sampling the next pinnacle. Every series ends at least 5 cm below the recorded maximum of the survey. The two partly preserved northern heads R09 and R10 stop near 94.38 m in this source. Their measured caps are less certain than the complete tips.

| Group | Location | Count | First level | Search radius |
|---|---|---:|---:|---:|
| I | Clerestory above the upper parapet | 9 | 107.15 m | 0.72 m |
| M | Intermediate piers | 9 | 102.00 m | 0.80 m |
| A | M03−1 and M03+1 on the staircase | 2 | 102.50 m | 0.75 m |
| E | Outer buttresses | 9 | 102.00 m | 1.10 m |
| T | E03, tower of the Escalier de Dentelle | 1 | 102.40 m | 1.65 m |
| R | R01 to R08 along the chapel terrace | 8 | 91.85 m | 0.80 m |
| C | R09 and R10 on the north side | 2 | 91.85 m | 0.80 m |

At each level, the initial grid starts in the positive X direction and turns in steps of 7.5° towards positive Y. Levels are spaced 10 cm apart. The second grid starts 5 cm higher and 3.75° farther round. This tests how the results depend on the sampling grid. Both sets compare the reconstruction to the same survey used for fitting. The differences describe agreement with that surface. They cannot establish measurement accuracy for the monument or date individual restorations.

## Reading the files

- `radiales.json` records the input hashes, limits, totals and results per group. `initiale` and `decalee` are the two grids.
- `radiales-par-pinacle.csv` and `radiales-par-coupe.csv` give the same statistics for each pinnacle and each horizontal cut.
- `communs` counts rays that intersect all three geometries. The three `sans_…` columns count misses for each geometry. One direction can be missing from more than one geometry. No virtual zero radius is inserted.
- `mediane_m`, `p90_m` and `max_m` report absolute differences in metres. `sup_10cm` counts differences strictly above ten centimetres. `diminutions` and `augmentations` compare the two absolute differences with a numerical tolerance of one micrometre.
- `radiales.npz` keeps the sampled radii in metres as a NumPy array called `rayons_m`, indexed by cut, direction and source. The sources are survey, previous scene and revised scene. A missing surface is marked NaN. Each cut has an identifier, grid number and elevation in `id`, `grille` and `z`.

The supplementary profile of E09 and E10 in `nord.csv` follows the smaller northern pinnacles beyond the radial limit of the main section. Its outward coordinate u uses the fitted angle plus 90°. The transverse coordinate v is positive to the left when facing outwards. The reported extrema include the surrounding carvings. The maximum height is taken from vertices with 0.715 < u < 1.50 m and |v| < 0.40 m.

## Source

[Drones-Center, 2022, for the Centre des monuments nationaux](https://sketchfab.com/3d-models/le-mont-saint-michel-1ee28153b0954635999a2c897c0fad59) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The survey was transformed to the project coordinate system, cut horizontally and compared with the Blender meshes.
