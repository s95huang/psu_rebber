"""Optional command-line review render. Open Reber_Building.blend first with -b."""
import os
import bpy
from pathlib import Path
sc=bpy.context.scene
out=Path(os.getenv('REBER_OUT',bpy.path.abspath('//review_frames')))
out.mkdir(parents=True,exist_ok=True)
sc.render.resolution_x=int(os.getenv('REBER_WIDTH','1280'))
sc.render.resolution_y=sc.render.resolution_x*9//16
sc.render.resolution_percentage=100
sc.render.use_persistent_data=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.compression=8
sc.cycles.max_bounces=3
sc.cycles.diffuse_bounces=2
sc.cycles.glossy_bounces=2
sc.cycles.use_denoising=True
sc.cycles.use_adaptive_sampling=False
sc.cycles.samples=int(os.getenv('REBER_SAMPLES','8'))
sc.cycles.use_animated_seed=False
step=int(os.getenv('REBER_STEP','1'))
first=int(os.getenv('REBER_FIRST','1'))
last=int(os.getenv('REBER_LAST','864'))
# Season keys are constant during the indoor tour. Freeze them in this
# background render process so Cycles can reuse static geometry between frames.
# This does not change the saved scene or affect the seasonal render.
if last<=864 and bpy.app.background and not os.getenv("REBER_KEEP_KEYS"):
    sc.frame_set(first)
    for item in (*bpy.data.materials,sc.world):
        if item.use_nodes and item.node_tree.animation_data:
            item.node_tree.animation_data_clear()
    for light in bpy.data.lights:
        if light.animation_data:light.animation_data_clear()
    for ob in list(sc.objects):
        winter=ob.modifiers.get('Winter • drop leaves')
        if winter or 'Campus Parking' in ob.name or ob.type=='LIGHT':
            ob.animation_data_clear()
            if winter:ob.modifiers.remove(winter)
    season=bpy.context.view_layer.layer_collection.children.get('06   /   Four seasons')
    if season:season.exclude=True
    # The tour opens outside the opposite wing. Do not deform characters
    # in distant rooms that are completely hidden behind opaque walls.
    if 81<=first and last<=460:
        for obj in bpy.data.collections['05   /   Students'].objects:
            if obj.name.startswith(('Reber 135 ','Glance | Reber 135 ')):
                obj.hide_render=True
        interior=bpy.context.view_layer.layer_collection.children['02   /   First floor']
        for layer in interior.children:
            if layer.name.startswith(('02B','02E')):layer.exclude=True
    if first>=535:
        # The classroom sequence looks away from the two studios and the
        # Commons. Avoid updating their characters and screens on each frame.
        interior=bpy.context.view_layer.layer_collection.children['02   /   First floor']
        for layer in interior.children:
            if layer.name.startswith(('02C','02D')):layer.exclude=True
        for obj in bpy.data.collections['05   /   Students'].objects:
            if obj.name.startswith(('Commons ','Glance | Commons ')):
                obj.hide_render=True
    if first>=461:
        for ob in sc.objects:
            if ob.name.startswith(('Door leaf • Arcade','Glance | Commons')):
                ob.animation_data_clear()

    bpy.context.view_layer.update()
for frame in range(first,last+1,step):
    file=out/('frame_%04d.png'%((frame-1)//step+1))
    if file.exists() and file.stat().st_size>2048:continue
    sc.frame_set(frame)
    print('TOUR',frame,sc.camera.name,flush=True)
    sc.render.filepath=str(file)
    bpy.ops.render.render(write_still=True)
