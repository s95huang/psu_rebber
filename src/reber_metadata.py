"""Update the portable project notes without changing the scene or its animation."""
from pathlib import Path

import bpy

START = """REBER BUILDING    /    BACK TO CLASS
University Park, Pennsylvania    |    24 fps

Space plays the tour. Numpad 0 toggles camera view. F12 renders a still.
Use the Walk / Reber workspace for free navigation.

   1   Brown A parking lot         81   Glass doors        223   Lobby stairs
 258   Lab 120                    312   Lab 119            367   Commons
 416   Study tables               461   Hallway            535   Reber 135
 649   Fourth row                 721   Vibration plot     776   Lecture
 865   April 22 sunlight, 08:00 to 18:00 EDT through frame 1105

1106   Spring    1202   Summer    1298   Fall    1394   Winter
Each season runs from 04:00 to 23:00 local time at 12 minutes per frame.
Switch to the Four seasons scene to loop this section. Use Rendered shading
or F12 to see the lights.

One scene unit is one meter. The first floor is at Z = 0. Local +X points
southeast and +Y points northeast. The upper floors and neighboring buildings
have exterior detail only. Room layouts, screen sizes and seating are estimates.
The people, lecture and soundscape are illustrative.

See GUIDE.md for navigation, CREDITS.md for sources and the other text blocks
for character credits and font licenses. This is an independent reconstruction.
"""


def refresh(root):
    texts = {
        'START HERE  |  Reber Building': START,
        'People • credits': (root / 'docs/models/people.md').read_text(encoding='utf-8'),
        'Lecturer • credits': (root / 'docs/models/lecturer.md').read_text(encoding='utf-8'),
    }
    for name in ('docs/GUIDE.md', 'docs/CREDITS.md', 'docs/licenses/FONT-LICENSE.txt', 'docs/licenses/OFL.txt'):
        texts[Path(name).name] = (root / name).read_text(encoding='utf-8')
    for name, body in texts.items():
        note = bpy.data.texts.get(name)
        if note is None:
            note = bpy.data.texts.new(name)
        note.from_string(body)

    # A packed image has a second filename independent of Image.filepath.
    for image in bpy.data.images:
        for entry in image.packed_files:
            if not entry.filepath or entry.filepath.startswith('//'):
                continue
            parts = Path(entry.filepath).parts
            if 'assets' in parts:
                entry.filepath = '//' + '/'.join(parts[parts.index('assets'):])
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == 'FILE_BROWSER' and space.params:
                    space.params.directory = b'//'
