"""Validate the standalone saved scene in a new Blender process."""
import math
from mathutils import Vector
import bpy
sc=bpy.context.scene
assert sc.unit_settings.system=='METRIC' and sc.unit_settings.scale_length==1.0
assert sc.render.fps==24 and (sc.frame_start,sc.frame_end)==(1,1489)
for block in (*bpy.data.sounds,*bpy.data.images,*bpy.data.fonts):
    if block.filepath and not block.filepath.startswith('<'):
        assert block.packed_file is not None, ('Missing asset',block.name,block.filepath)
assert sc.sequence_editor and sc.sequence_editor.strips[0].frame_final_duration==864
assert not bpy.data.libraries
s2=bpy.data.scenes['Reber  |  Four seasons']
assert (s2.frame_start,s2.frame_end)==(1106,1489)
assert s2.camera.name.startswith('13 ')
assert bpy.data.workspaces.get('Walk   /   Reber')
assert len([o for o in sc.objects if o.modifiers.get('Neck rotation')])==9
assert len([o for o in sc.objects if o.name.startswith('Reber | Campus Parking')])==36
assert len([o for o in sc.objects if o.get('seat') and o.name.startswith('Reber 135 ')])==42
assert bpy.data.objects['135 | Lecturer • Nora'].find_armature()
stations=[o for o in sc.objects if o.get('lab_workstation')]
assert sorted(o['lab_workstation'] for o in stations)==list(range(1,33))
displays=[o for o in sc.objects if o.get('lcd_diagonal_in')]
assert len(displays)==32 and sum(o.location.x<0 for o in displays)==16
for display in displays:
    v=display.data.vertices
    assert len(v)==4 and abs((v[2].co-v[0].co).length/.0254-27)<.001
for room in (119,120):
    for run,count in (('Glass',6),('Inner',6),('Wall',4)):
        bank=sorted((o for o in stations if o['room']==room and o['run']==run),key=lambda o:o.location.y)
        assert len(bank)==count
        for prev,cur in zip(bank,bank[1:]):
            assert abs(cur.location.x-prev.location.x)<1e-5
            assert abs(cur.location.y-prev.location.y-.889)<1e-5
assert bpy.data.objects.get('135 | Oak teaching desk') and bpy.data.objects.get('135 | Lecture handouts')
for old in ('135 | Sliding mass and piston','135 | Spring anchored at left','135 | Lectern, computer and calibrated rail'):
    assert old not in bpy.data.objects
print('Confirmed 6+6+4 layout per room, no tabletop experiment in 135')
print('Validated two 16-station rooms, 27-inch LCD diagonals, 42 students in 135 and a rigged lecturer')
cars=[o for o in sc.objects if "Campus Parking" in o.name]
snow=next(o for o in sc.objects if o.name.startswith('Winter /'))
trees=next(o for o in sc.objects if o.name.startswith('Campus | Maple'))
lamp=next(o for o in sc.objects if o.name.startswith('East / wall pack'))
markers=sorted((m.frame,m.camera) for m in sc.timeline_markers if m.camera)
assert [m[0] for m in markers]==[1,81,223,258,312,367,416,461,535,606,649,776,865,1106,1202,1298,1394]
cursor=bpy.data.objects['135 | Response plot cursor']
seats=sum(int(o.get('seat_count',0)) for o in sc.objects)
assert seats==110
alpha=1.;wd=math.sqrt(15)
err=0;last=None
minimum=(10,None,None)
sun=bpy.data.objects['Sun  •  22 April']
for frame in range(1,1490):
    sc.frame_set(frame)
    cam=sc.camera
    assert cam==max((p for p in markers if p[0]<=frame),key=lambda p:p[0])[1]
    assert abs(cam.rotation_euler.y)<.01
    if frame<866 and (frame%3==1 or frame in [v[0] for v in markers]):
        # Check optical axis and four corners for geometry inside the near plane.
        deps=bpy.context.evaluated_depsgraph_get()
        for ray in [Vector((0,0,-1)),*cam.data.view_frame(scene=sc)]:
            direction=cam.matrix_world.to_quaternion()@ray.normalized()
            hit,point,normal,index,ob,_=sc.ray_cast(deps,cam.location,direction,distance=1.0)
            if hit:
                dist=(point-cam.location).length
                if dist<minimum[0]:minimum=(dist,frame,ob.name)
                assert dist>cam.data.clip_start*1.5,(dist,frame,ob.name)
    if frame in (1,721,1105,1106,1202,1298,1393,1394,1489):
        assert snow.hide_render==(frame<1394),(frame,snow.hide_render)
        assert trees.modifiers[0].show_render==(frame>=1394)
    if frame==1:assert all(not car.hide_render for car in cars)
    if frame==1106:assert sum(1 for car in cars if car.hide_render)>15
    if frame>=1106:
        relative=(frame-1106)%96
        if relative in (0,90):assert sun.data.energy<.001 and lamp.data.energy>60
        if relative==45:assert sun.data.energy>1 and lamp.data.energy==0
    if 721<=frame<=864:
        t=(frame-721)/24
        normalized=math.exp(-alpha*t)*(math.cos(wd*t)+alpha/wd*math.sin(wd*t))
        err=max(err,abs(cursor.location.y-(5.31+.332*t)),abs(cursor.location.z-(1.924+.424*normalized)))
        assert last is None or last<cursor.location.y
        last=cursor.location.y
    if frame in (865,985,1105):
        direction=sun.matrix_world.to_quaternion()@Vector((0,0,1))
        assert direction.z>0
        print('Sun at frame',frame,'altitude (deg)',round(math.degrees(math.asin(direction.z)),2))
assert err<1e-5
print('Verified',len(markers),'cuts across 1489 frames and',seats,'seats')
print('Nearest sampled surface (m), frame, object',minimum if minimum[1] else 'No surface closer than 1 m along test rays')
print('Maximum projected cursor error (m)',err)
print('Verified internal assets with no unpacked paths')
sc.frame_set(1)
