# Seated figures in the Commons

Innerscene created these four adult figures using CC0 assets from MakeHuman and its own props. Each source page lists the [CC0 1.0 Universal public domain dedication](https://creativecommons.org/publicdomain/zero/1.0/), which permits copying, modification, redistribution and commercial use without attribution. The files were downloaded from Innerscene on December 14, 2026 and renamed for the characters. The original geometry and embedded textures are unchanged. The figures are fictional.

## Sources and measured dimensions

All measurements are in meters. Seat height is measured at the underside of the figure’s clothing where it meets the chair. Use it as a starting point for placement.

| File | Pose and source | Width | Depth | Height | Seat height |
| --- | --- | ---: | ---: | ---: | ---: |
| `Avery.glb` | [Seated reading](https://www.innerscene.com/tools/library/3d-parts/seated-reading-3d-person-seated-a5ebe9b3) | 0.684 | 0.810 | 1.351 | 0.457 |
| `Micah.glb` | [Seated checking phone](https://www.innerscene.com/tools/library/3d-parts/seated-checking-phone-3d-person-seated-570dce2a) | 0.561 | 0.755 | 1.453 | 0.439 |
| `Owen.glb` | [Seated leaning forward](https://www.innerscene.com/tools/library/3d-parts/seated-leaning-forward-3d-person-seated-54eefd12) | 0.562 | 0.742 | 1.351 | 0.430 |
| `Sage.glb` | [Seated holding a cup](https://www.innerscene.com/tools/library/3d-parts/seated-holding-a-cup-3d-person-seated-0d6b7ac6) | 0.573 | 0.757 | 1.407 | 0.411 |

The raw GLB files have been removed. The editable student meshes are packed in the master scene.

## Placement in Blender 4.5.3

All four GLB files were tested with Blender’s built-in glTF importer. After import, each figure faces −Y, with +Z up and the soles at floor level (Z = 0). Rotate the whole group 180° around the Z axis to face +Y. When moving the top-level Empty, preserve its original vertical offset to keep the shoes above the floor. The figures have fixed poses and no armatures. Check that each figure rests on the seat and that the arms clear the edge of the desk.
