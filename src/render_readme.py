"""Make the README views from the packed scene in a background Blender session.

blender --factory-startup -b blender/Reber_Building.blend --python-exit-code 1 -P src/render_readme.py
No reference photographs or external image libraries are used.
"""
from base64 import b64encode
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
from mathutils import Vector


OUT = Path(__file__).resolve().parents[1] / 'previews' / 'readme'
OUT.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
scene.timeline_markers.clear()
cam = bpy.data.cameras.new('README still')
cam.clip_end = 400
cam.sensor_width = 36
camera = bpy.data.objects.new(cam.name, cam)
scene.collection.objects.link(camera)
scene.camera = camera
render = scene.render
render.resolution_percentage = 100
render.image_settings.file_format = 'WEBP'
render.image_settings.color_mode = 'RGB'
render.use_persistent_data = True
scene.cycles.adaptive_threshold = .014
scene.cycles.samples = 96
scene.cycles.use_denoising = True


def shot(path, frame, size, position, target, lens, quality=94):
    scene.frame_set(frame)
    camera.location = position
    camera.rotation_euler = (Vector(target) - Vector(position)).to_track_quat('-Z', 'Y').to_euler()
    cam.lens = lens
    render.resolution_x, render.resolution_y = size
    render.image_settings.quality = quality
    render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


# Straight-on approaches and a tighter crop matching the World Campus photograph.
shot(OUT / 'parking.webp', 1, (1280, 720), (.58, 45.85, 1.46), (0, 31.78, 3.40), 18.6)
shot(OUT / 'burrowes.webp', 1265, (1280, 720), (0, -16.2, .68), (0, 3.2, 3.77), 24.2)
shot(OUT / 'west-sign.webp', 1265, (1160, 652), (-.37, -15, 1.42), (0, 3.2, 3.10), 56.25)

# All seasons use the same camera. One frame advances local time by 12 minutes.
# The SVG embeds only original Cycles renders, so it works as a standalone image.
def season_grid():
    data = [
        ('Spring', 'APR 22', 1106), ('Summer', 'JUN 21', 1202),
        ('Fall', 'OCT 20', 1298), ('Winter', 'DEC 21', 1394),
    ]
    panels = []
    scene.cycles.samples = 64
    with TemporaryDirectory() as tmp:
        for i, (label, date, start) in enumerate(data):
            photos = []
            for phase, offset in [('day', 26), ('night', 86)]:
                path = Path(tmp) / 'hour.webp'
                shot(path, start+offset, (1120, 528), (12.2, 50.53, 1.41),
                     (-1.7, 31.54, 3.50), 17.8, quality=89)
                source = b64encode(path.read_bytes()).decode('ascii')
                photos.append(f'<image class="{phase}" width="1120" height="528" '
                              f'xlink:href="data:image/webp;base64,{source}"/>')
            panels.append(f'''<g transform="translate({(i%2)*1128} {(i//2)*536})">
  {photos[0]}
  {photos[1]}
  <rect y="325" width="1120" height="203" fill="url(#shade)"/>
  <text x="44" y="483" class="name">{label}</text>
  <text x="904" y="480" text-anchor="end" class="date">{date}</text>
  <path d="M930 454v29" stroke="#fff" opacity=".6" stroke-width="2"/>
  <text x="1073" y="480" text-anchor="end" class="hour daylight">09:12</text>
  <text x="1073" y="480" text-anchor="end" class="hour night">21:12</text>
</g>''')
    svg = '''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
  width="2248" height="1064" viewBox="0 0 2248 1064" role="img" aria-labelledby="title desc">
<title id="title">Four seasons at Reber Building</title>
<desc id="desc">The same parking entrance in spring, summer, fall and winter. All four views change from 9:12 a.m. to 9:12 p.m. and back.</desc>
<defs>
  <linearGradient id="shade" x1="0" y1="0" x2="0" y2="1">
    <stop stop-color="#041121" stop-opacity="0"/>
    <stop offset="1" stop-color="#041121" stop-opacity=".90"/>
  </linearGradient>
</defs>
<style>
  text { fill:white; font-family:Arial,Helvetica,sans-serif }
  .name { font-size:54px; font-weight:600; letter-spacing:-1px }
  .date,.hour { font-size:32px; letter-spacing:2px; font-weight:500 }
  .date { fill:#e0e7f1 }
  .night { opacity:0 }
  @media (prefers-reduced-motion:no-preference) {
    .night { animation:nightfall 12s ease-in-out infinite }
    .daylight { animation:daylight 12s ease-in-out infinite }
  }
  @keyframes nightfall { 0%,40%,96%,100% {opacity:0} 51%,85% {opacity:1} }
  @keyframes daylight { 0%,40%,96%,100% {opacity:1} 51%,85% {opacity:0} }
</style>
'''
    (OUT/'four-seasons.svg').write_text(svg+'\n'.join(panels)+'\n</svg>\n',encoding='utf-8')


season_grid()
