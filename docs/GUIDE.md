# Reber Building · Back to Class

Walk between two white cars, push through the glass doors and climb the steps into the FirstEnergy lobby. Pass the computer labs on either side, cross the Commons and take a seat in the fourth row of Reber 135. The lecture has just reached damped vibration.

This independent Blender reconstruction is for people who remember studying mechanical engineering at Penn State, University Park. It combines photographs from different years, public plans and personal recollections. It depicts a familiar route through the building, with approximate dimensions and a fictional class.

## Choose a starting point

- **Viewer** — Extract the entire archive and open `index.html` in a browser. The two films, 15-second interior clip, 36 stills and interactive day/night comparison work offline. To watch just the walk, play `Reber_Back_to_Class.mp4`. The four-season time lapse is silent.
- **Blender** — Open `blender/Reber_Building.blend` with Blender 4.5 LTS. Materials, textures, characters, fonts and the 36-second soundtrack are packed into the file. You can copy it on its own. No Python scripts are needed for playback.
- **Source** — The code-only download requires the matching packed scene. Copy `blender/Reber_Building.blend` from the Blender archive into the same location under the extracted source directory. The Blender download already includes the scripts.
- **Working copy** — Open `src/viewer/index.html` to watch the films, or visit `src/viewer/parking.html` and `src/viewer/interior.html` for source comparisons. The [catalog](references/README.md) lists the 12 retained Penn State images. Photos showing people and images from other publishers are available through source links.

## Explore the Blender scene

Use **Space** to play or pause, **Numpad 0** for the camera view and **F12** for a finished frame. Solid shading opens quickly. Press **Z** and choose **Rendered** to see the glass, sky and night lighting.

| Frames | View |
| --- | --- |
| 1, 94, 170 | Brown A parking lot, glass doors and open entrance |
| 245, 265, 330 | Stairs, Lab 120 on the right and Lab 119 on the left |
| 388, 434 | E-Knowledge Commons and long study tables |
| 461, 495, 535 | Hallway and entrance to Reber 135 |
| 638, 700 | Lecture hall from the back, then the fourth row |
| 721–864 | Damped vibration plot and the instructor at the screen |
| 865–1105 | Sunlight from Burrowes Road on April 22, 08:00–18:00 EDT |
| 1106–1489 | Four seasons at the parking entrance, 96 frames each |

For a free walk, pause at frame 170 with the entrance open. Switch to the **Walk / Reber** workspace, hover over the 3D Viewport and select **View → Navigation → Walk Navigation** (Shift + backtick). Look around with the mouse. Use W, A, S and D to move, E and Q to rise or descend. Left-click to keep the view or press Esc to cancel. The tour camera stays on its original path.

## Four seasons

Choose **Reber | Four seasons** in the scene selector to loop the 16-second sequence. Both scenes share the same geometry. Edits to the building, trees and lights affect both.

| Season | Local date | 04:00 start | Day frame | Night frame |
| --- | --- | ---: | --- | --- |
| Spring | April 22 | 1106 | 1130 · 08:48 | 1194 · 21:36 |
| Summer | June 21 | 1202 | 1224 · 08:24 | 1290 · 21:36 |
| Fall | October 20 | 1298 | 1328 · 10:00 | 1385 · 21:24 |
| Winter | December 21 | 1394 | 1423 · 09:48 | 1478 · 20:48 |

Each frame advances the clock by 12 minutes through 23:00 local time. For an exact hour, add five frames per hour after 04:00 to that season’s start. The sun follows an approximate path for University Park, using Eastern daylight time in spring, summer and fall and standard time in winter. Leaves fall in autumn, snow collects along curbs and roofs, and the lobby and streetlights come on at night. Parked cars appear and disappear between time steps. Weather, traffic and light levels are illustrative.

## What the reconstruction covers

**Parking entrance.** Two August 2018 Street View screenshots guided the four brick arches, louvers, paired doors, sign, accessible space and path through the lot. The six extra views include two angles matched to those screenshots. The original Street View screenshots and group photographs are available only outside the project. Compare the renders with the links in the source catalog.

**Computer labs.** The department lists 32 computers across both labs. The model divides them evenly, with six along each side of a long table and four by the far wall. The 35-inch (0.889 m) spacing and 27-inch 16:9 screens are estimates. The visible screen measures approximately 59.8 × 33.6 cm. The blue wall, dark teal dividers, computer towers, translucent windows and rolling chairs draw on event photos and recollections.

**Hallway and Reber 135.** Plans establish the turn into the classroom. Some doors, notices, plants and fixtures are inferred. The model has 105 fixed seats, five movable seats, 42 students and a fictional instructor. Four seated meshes recur throughout the building. Six students in 135 and three in the Commons have subtle head motion. The instructor has a separate rig. The desk holds lecture handouts.

**Lecture.** The projected curve uses a 2 kg mass, a 32 N/m spring and 4 N·s/m damping. The initial displacement is 0.12 m with zero initial velocity. A moving pointer follows the normalized displacement. Blackboard notes, seat numbers and slides were created for this scene.

**Scope.** One Blender unit is one meter. The first floor is at Z = 0. Local +X points southeast and +Y points northeast. The model focuses on the first-floor route. Upper floors and adjacent buildings have exterior detail only. Six car body designs and synthesized footsteps, doors, birds and room tone complete the scene. Use the model for visualization. Field dimensions and current conditions may differ.

## Rebuild from source

The commands below use a POSIX shell from the extracted Blender or source folder. The builder reads the sky, surface maps, fonts, sound and animated character collections from the packed master. It never downloads or restores loose assets into the workspace. Blender 4.5.3 includes the Python modules needed to build the scene. Run the builder in a separate background process because it initializes an empty scene. It saves `blender/Reber_edit.blend` by default. Set `REBER_FILE` to choose another filename.

```bash
blender --factory-startup -b --python-exit-code 1 -P src/build_reber.py
blender -b blender/Reber_edit.blend --python-exit-code 1 -P src/verify_reber.py
blender -b blender/Reber_edit.blend --python-exit-code 1 -P src/render_stills.py
blender -b blender/Reber_edit.blend --python-exit-code 1 -P src/render_parking.py
```

Stills go to `renders/stills` and `renders/parking` beside the saved file. Use `STILL_DIR` and `PARK_DIR` to redirect them. Prefix the still command with `STILL_PICK=11,24,25,26,29,30` for the labs or the parking command with `PARK_SHOTS=across,along` for the wide views. Rerunning a still command replaces its output. For NVIDIA OptiX, set `REBER_GPU=0` and insert `-P src/select_gpu.py` before the render script.

To encode the two 720p films, install FFmpeg and run the commands below. The renderer skips existing frames, so use a fresh directory after changing the scene. To mix the packed soundtrack, use the audio export script below. To synthesize a new track instead, run `python3 src/ambience.py renders/ambience.wav` with NumPy and SciPy.

```bash
REBER_OUT="$PWD/tour_frames" blender -b blender/Reber_edit.blend --python-exit-code 1 -P src/render_tour.py
REBER_FIRST=1106 REBER_LAST=1489 REBER_SAMPLES=10 REBER_OUT="$PWD/season_frames" blender -b blender/Reber_edit.blend --python-exit-code 1 -P src/render_tour.py
blender -b blender/Reber_edit.blend --python-exit-code 1 -P src/export_audio.py
ffmpeg -framerate 24 -start_number 1 -i tour_frames/frame_%04d.png -i renders/ambience.wav -c:v libx264 -crf 15 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart Tour_edit.mp4
ffmpeg -framerate 24 -start_number 1106 -i season_frames/frame_%04d.png -c:v libx264 -crf 15 -pix_fmt yuv420p -movflags +faststart Seasons_edit.mp4
```

See [CREDITS.md](CREDITS.md) for photographic sources, model credits and font licenses.
