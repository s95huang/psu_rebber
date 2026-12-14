"""Render Reber parking-side comparisons from the saved scene, without saving changes.

blender -b blender/Reber_Building.blend --python-exit-code 1 -P src/render_parking.py
Set PARK_SHOTS to a comma-separated list of view names to render a subset.
"""
import os
from pathlib import Path
import bpy
from mathutils import Vector

# Approximate virtual camera poses in the original Blender coordinate system.
# Each camera uses the ratio of the reference image or its stated viewport.
views = {
    'entrance': ((4.34, 35.45, 1.192), (-3.43, 33.66, 1.59), 15.26, 5120, 3413),
    'window': ((-2.71, 34.61, 1.092), (-2.63, 30.91, .979), 28.25, 4096, 2730),
    'across': ((-1.487, 43.119, 2.211), (1.782, 35.861, 3.000), 10.46, 1479, 922),
    'along': ((7.829, 42.869, 2.751), (.557, 39.635, 1.940), 15.21, 1479, 922),
    'corner': ((-51.3, 34.9, .86), (-40., 21.95, 6.20), 21.5, 489, 352),
    'aerial': ((-317.486, 429.774, 264.979), (-8.519, 98.762, -.72), 132.675 * 535 / 326, 326, 230),
}
out = Path(os.environ.get('PARK_DIR', bpy.path.abspath('//renders/parking')))
out.mkdir(exist_ok=True, parents=True)
picks = set(filter(None, os.environ.get('PARK_SHOTS', '').split(',')))
if picks - views.keys():
    raise ValueError(f'Unknown parking views: {picks - views.keys()}')

scene = bpy.context.scene
scene.timeline_markers.clear()
scene.frame_set(1)
camera = bpy.data.cameras.new('Parking comparison')
camera.clip_start, camera.clip_end = .05, 1000.
camera.sensor_width = 36
camera.sensor_fit = 'HORIZONTAL'
obj = bpy.data.objects.new(camera.name, camera)
scene.collection.objects.link(obj)
scene.camera = obj
render = scene.render
render.resolution_percentage = 100
render.use_persistent_data = True
render.image_settings.file_format = 'PNG'
render.image_settings.color_mode = 'RGB'
scene.cycles.samples = int(os.environ.get('PARK_SPP', 64))
scene.cycles.adaptive_threshold = .018
scene.cycles.max_bounces = 6
scene.cycles.use_denoising = True
for name, (position, target, lens, width, height) in views.items():
    if picks and name not in picks:
        continue
    scene.frame_set(1227 if name == "corner" else 1)
    obj.location = position
    obj.rotation_euler = (Vector(target) - Vector(position)).to_track_quat('-Z', 'Y').to_euler()
    camera.lens = lens
    # Match the top right portion (209, 0) to (535, 230) of the ANS overview.
    camera.shift_x = 104.5 / 326 if name == 'aerial' else 0.
    camera.shift_y = 80 / 326 if name == 'aerial' else 0.
    render.resolution_x = int(os.environ.get('PARK_W', 1920))
    render.resolution_y = round(render.resolution_x * height / width)
    render.filepath = str(out / (name + '.png'))
    bpy.ops.render.render(write_still=True)
