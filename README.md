# Penn State · Reber Building in Blender
As a Penn state MNE graduate (class of 2018) , I wanted to recreate the Penn State University Reber Building. The project is a photogrammetry-based reconstruction of the exterior and interior, using photographs and plans from Penn State's archives. The project uses Blender 4.5 LTS to recreate the exterior and interior from photographs and plans. We use open source assets for human/vehicle models and textures.

Please note that the project is not affiliated with Penn State University, and the photographs and plans used in the project are collected from publicly available sources. I have removed any reference images that contain people to respect privacy but I have kept the original sources in the references folder. 

Please let me know if you have any questions or suggestions for improvement. I hope you enjoy exploring the Reber Building in Blender!

**[Watch the 36-second walk](previews/films/Reber_Back_to_Class.mp4)** &nbsp; · &nbsp; [Four seasons in 16 seconds](previews/films/Reber_Four_Seasons.mp4) &nbsp; · &nbsp; [Gallery](src/viewer/gallery.html) &nbsp; · &nbsp; [Blender guide](docs/GUIDE.md)

[![Four seasons at the parking entrance. Spring blossoms, summer foliage, fall leaves and winter snow from one camera at 9:12 a.m. and 9:12 p.m.](previews/readme/four-seasons.svg)](previews/films/Reber_Four_Seasons.mp4)

**Four seasons, one camera.** The view switches between 9:12 a.m. and 9:12 p.m. Eastern time. [Compare day and night](src/viewer/seasons.html) or [open the four views at full size](previews/readme/four-seasons.svg).

## Real vs Sim

The left column shows Penn State photographs. The right shows the same landmarks in Blender Cycles from approximate camera positions. Select any image for a closer look.

<table>
  <thead>
    <tr><th width="50%">REAL</th><th width="50%">SIM</th></tr>
  </thead>
  <tbody>
    <tr>
      <td width="50%" valign="top"><a href="https://www.worldcampus.psu.edu/sites/default/files/2020-04/Reber-Building-MNE-USNews.jpg"><img width="100%" alt="Penn State World Campus photo of the Reber Building sign above the Burrowes Road doors" src="https://www.worldcampus.psu.edu/sites/default/files/2020-04/Reber-Building-MNE-USNews.jpg"></a><br><strong>Burrowes Road</strong><br>Penn State World Campus</td>
      <td width="50%" valign="top"><a href="previews/readme/west-sign.webp"><img width="100%" alt="Blender view of the white entrance framing and the Reber Building sign" src="previews/readme/west-sign.webp"></a><br><strong>The building sign</strong><br>The doors are open in the model.</td>
    </tr>
    <tr>
      <td width="50%" valign="top"><a href="https://www.me.psu.edu/commons/Lobby.aspx"><img width="100%" alt="Penn State photo from the lobby stairs looking past the FirstEnergy Foundation sign toward the parking lot" src="https://www.me.psu.edu/assets/images/6-column/commons-map-lobby.jpg"></a><br><strong>FirstEnergy lobby</strong><br>Penn State Mechanical Engineering</td>
      <td width="50%" valign="top"><a href="previews/readme/lobby.webp"><img width="100%" alt="Blender view from the landing with the FirstEnergy sign, glass rail and exit doors" src="previews/readme/lobby.webp"></a><br><strong>The landing</strong><br>The glass rail turns toward the exit.</td>
    </tr>
    <tr>
      <td width="50%" valign="top"><a href="https://www.flickr.com/photos/psuengineering/35906598613/"><img width="100%" alt="Penn State Engineering photograph of the unoccupied Lab 119 before the 2017 ribbon cutting" src="https://live.staticflickr.com/4365/35906598613_cc205eddc8_h.jpg"></a><br><strong>Lab 119 · 2017</strong><br>Penn State College of Engineering</td>
      <td width="50%" valign="top"><a href="previews/readme/lab119.webp"><img width="100%" alt="Blender view through the Lab 119 doorway of the long rows of monitors and the printer at the back" src="previews/readme/lab119.webp"></a><br><strong>Lab 119</strong><br>Six screens per side and four at the back.</td>
    </tr>
  </tbody>
</table>

## Two ways into Reber

| Brown A parking lot | Burrowes Road |
| :---: | :---: |
| [![Four brick arches, two sets of glass doors and the walkway between parked cars](previews/readme/parking.webp)](previews/parking/across.png) | [![Limestone facade, exterior steps and the doors facing Burrowes Road](previews/readme/burrowes.webp)](previews/08_Sunlight.png) |
| The walk starts here, between the two white cars. | The steps lead to the entrance on the opposite side. |

Both views are Blender renders. See the [2017 entrance photographs](docs/references/parking_sources/SOURCES.md) for the view from the parking spaces during the lab dedication.

<details>
<summary><strong>Recreate the README views</strong></summary>

From the project root, run the following commands with Blender 4.5 LTS and the packed master. They write the render pairs and the four-season panel to `previews/readme/`. The scene file stays unchanged.

```bash
blender --factory-startup -b blender/Reber_Building.blend --python-exit-code 1 -P src/render_readme.py
blender --factory-startup -b blender/Reber_Building.blend --python-exit-code 1 -P src/render_interior_pairs.py
```

The photographs load from Penn State and its College of Engineering Flickr account. The seasonal panel contains only locally rendered images and shows daytime views when reduced motion is enabled.

</details>

## Workspace

| Folder | Contents |
| --- | --- |
| `src/` | Blender scripts, verification and packaging tools, and the offline viewer |
| `docs/` | [Guide](docs/GUIDE.md), [release notes](docs/RELEASE_NOTES.md), [credits](docs/CREDITS.md), reference links and licenses |
| `assets/` | Local Penn State photographs and plans with no visible people |
| `blender/` | Packed master scene and local working copies |
| `previews/` | Rendered stills, parking views and three films |
| `release/` | Generated ZIP downloads and SHA-256 checksums |

## Working with the project

Open `src/viewer/index.html` locally or play `previews/films/Reber_Back_to_Class.mp4`. In the Viewer download, open `index.html` after extraction. For the editable version, open `blender/Reber_Building.blend` in Blender 4.5 LTS. See the [guide](docs/GUIDE.md) for navigation, rebuilding and rendering.

The source tree excludes the large packed scene and local reference images from Git. To rebuild from a source checkout, place the master from the Blender download at `blender/Reber_Building.blend`. No separate character, texture, font or audio files are needed.

The [parking](src/viewer/parking.html) and [interior](src/viewer/interior.html) pages in the working copy link to photo sources. The [reference catalog](docs/references/README.md) records which files are kept locally. The release viewer includes only project renders and links to sources.

Run `python3 src/prepare_release.py` from a working copy with the master and previews to generate local release candidates. This command does not upload or publish anything.


## License
The project is licensed under the [Creative Commons Attribution-NonCommercial 4.0 International License](https://creativecommons.org/licenses/by-nc/4.0/). 


