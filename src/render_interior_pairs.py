"""Render the two README interior comparisons from blender/Reber_Building.blend."""
from math import radians
from pathlib import Path

import bpy


output = Path(__file__).resolve().parents[1] / "previews" / "readme"
output.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
# Release the tour's camera bindings in this background session only.
scene.timeline_markers.clear()
camera = bpy.data.objects["Still   •   Lab II"]
scene.camera = camera
scene.render.resolution_x = 1152
scene.render.resolution_y = 768
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "WEBP"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.quality = 97
scene.render.use_persistent_data = True
scene.cycles.samples = 128
scene.cycles.adaptive_threshold = .014
scene.cycles.use_denoising = True

# Location in metres, azimuth from +Y, elevation, focal length and lens shift.
for name, frame, position, azimuth, elevation, lens, shift in (
    ("lobby", 245, (-.37, 24.34, 1.185), 14.65, -11.5, 38.4, 0),
    ("lab119", 333, (4.983, 22.549, 1.458), 68.27, -12, 13.74, -.07),
):
    scene.frame_set(frame)
    camera.location = position
    camera.rotation_euler = (radians(90 + elevation), 0, radians(-azimuth))
    camera.data.sensor_width = 36
    camera.data.lens = lens
    camera.data.shift_y = shift
    scene.render.filepath = str(output / (name + ".webp"))
    bpy.ops.render.render(write_still=True)
