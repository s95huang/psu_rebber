"""Subtle head motion for the seated students. No runtime scripts or new meshes."""
from math import radians

import bpy
import numpy as np
from mathutils import Matrix


# Rest coordinates after students.py fits the shins to their seats. In each
# model the X axis runs from ear to ear and the student looks towards -Y.
# The weighting plane tilts under the jaw so that the chin never stretches.
# Values are pivot Y/Z, lower neck, upper neck and inclination.
_NECK = {
    'Avery': (-.082, 1.163, 1.086, 1.145, .58),
    'Micah': (-.041, 1.219, 1.163, 1.209, .32),
    'Sage':  (-.009, 1.212, 1.161, 1.219, .26),
}

# Frame, pitch, roll and yaw in local degrees. One-off glances with a small
# settling movement. Leave the neutral pose on either side of each camera cut.
_CUES = {
    'Commons 06 | Sage': (
        (312,0,0,0), (321,.2,0,.35), (331,-1.4,-.7,6.4),
        (336,-1.2,-.55,5.9), (347,-.75,-.45,5.6), (359,.25,.12,-.3),
        (366,0,0,0)),
    'Commons 05 | Avery': (
        (367,0,0,0), (373,-.35,.04,0), (385,-3.9,.6,-2.5),
        (391,-3.5,.5,-2.3), (402,-3.15,.55,-1.9), (415,0,0,0)),
    'Commons 07 | Micah': (
        (372,0,0,0), (387,.26,0,-.6), (396,2.75,-.7,-5.2),
        (400,2.35,-.55,-4.9), (405,2.15,-.4,-4.5), (415,0,0,0)),
    'Reber 135 A2 | Sage': (
        (575,0,0,0),(605,-1.2,.5,-4.8),(615,-1.1,.4,-4.5),
        (655,-1.5,.7,-4.6),(666,2.8,-.75,4.7),(671,2.4,-.65,4.3),
        (693,2.3,-.4,3.9),(717,0,0,0)),
    'Reber 135 A-2 | Avery': (
        (602,0,0,0),(620,-2.1,.1,1.4),(642,-2.6,.35,1.7),
        (677,-2.2,.25,1.5),(691,-9.4,-1.3,-4.7),
        (698,-8.7,-1.1,-4.3),(711,-8.5,-1.2,-4.5),(731,0,0,0)),
    'Reber 135 B1 | Micah': (
        (605,0,0,0),(617,-2.8,-.4,1.4),(638,-2.5,-.6,1.8),
        (658,-3.1,-.5,.8),(677,-2.5,-.4,.9),(685,3.4,1.1,-5.7),
        (692,3.,.8,-5.2),(714,2.8,.4,-4.6),(735,0,0,0)),
    'Reber 135 D2 | Avery': (
        (571,0,0,0),(584,-4.3,-1.1,3.1),(591,-3.95,-.8,2.6),
        (608,-3.5,-.5,2.1),(619,1.3,.5,-2.8),(627,.95,.32,-2.2),
        (640,1.1,.2,-2.4),(655,0,0,0)),
    'Reber 135 E-1 | Sage': (
        (582,0,0,0),(596,2.4,-.2,3.8),(604,2.1,-.2,3.3),
        (627,1.7,-.35,3.1),(641,-1.7,.85,-5.5),(646,-1.6,.75,-5.2),
        (668,0,0,0)),
    'Reber 135 D-1 | Micah': (
        (604,0,0,0),(613,-2.,-.2,2.4),(629,4.3,.6,7.1),
        (634,3.9,.55,6.8),(648,3.6,.4,6.4),(666,0,0,0)),
}


def _weights(obj, neck):
    """A smooth skin transition and rigid hair, eyes, teeth and brows."""
    mesh=obj.data
    verts=np.empty(3*len(mesh.vertices),dtype=np.float32)
    mesh.vertices.foreach_get('co',verts)
    x,y,z=verts.reshape(-1,3).T
    mats=np.empty(len(mesh.polygons),dtype=np.int32)
    counts=np.empty_like(mats)
    verts_of_loops=np.empty(len(mesh.loops),dtype=np.int32)
    mesh.polygons.foreach_get('material_index',mats)
    mesh.polygons.foreach_get('loop_total',counts)
    mesh.loops.foreach_get('vertex_index',verts_of_loops)
    material=np.zeros(len(x),dtype=np.int32)
    material[verts_of_loops]=np.repeat(mats,counts)
    cy,cz,lower,upper,slope=neck
    t=np.clip((z-slope*(y-cy)-lower)/(upper-lower),0.,1.)
    t=t*t*(3.-2.*t)
    weight=np.zeros_like(t)
    head_only=('.eyebrow','.eyelashes','.low-poly','.teeth_base',
               '.short','.bob','fine hair roots','glasses')
    for i,m in enumerate(mesh.materials):
        if m is None:
            continue
        if 'body.body' in m.name:
            # Exclude hands near the mouth and the seated reader's shoulders.
            mask=(material==i)&(abs(x)<.109)&(y>-.252)&(z>lower-.015)
            weight[mask]=t[mask]
        elif any(token in m.name for token in head_only):
            weight[material==i]=1.
    # Shared vertex groups allow separate object-level hook modifiers on
    # linked mesh instances without copying any mesh or texture data.
    group=obj.vertex_groups.new(name='Head and cervical transition')
    levels=np.rint(255*weight).astype(np.uint8)
    active=np.flatnonzero(levels)
    order=active[np.argsort(levels[active])]
    for indices in np.split(order,np.nonzero(np.diff(levels[order]))[0]+1):
        group.add(indices.tolist(),int(levels[indices[0]])/255.,'REPLACE')
    return group.name


def motion(collection):
    """Animate existing mesh objects with native Blender hooks and keyframes."""
    by_name={obj.name:obj for obj in collection.all_objects if obj.type=='MESH'}
    groups={}
    for name,keys in _CUES.items():
        obj=by_name.get(name)
        if obj is None or obj.modifiers.get('Neck rotation'):
            continue
        neck=_NECK[name.split(' | ')[-1]]
        pivot=(0.,neck[0],neck[1])
        if obj.data not in groups:
            groups[obj.data]=_weights(obj,neck)
        controller=bpy.data.objects.new('Glance | '+name,None)
        collection.objects.link(controller)
        controller.empty_display_type='PLAIN_AXES'
        controller.empty_display_size=.018
        controller.hide_render=True
        controller.hide_select=True
        controller.parent=obj
        controller.location=pivot
        hook=obj.modifiers.new('Neck rotation','HOOK')
        hook.object=controller
        hook.vertex_group=groups[obj.data]
        hook.falloff_type='NONE'
        hook.center=pivot
        hook.matrix_inverse=Matrix.Translation(tuple(-v for v in pivot))
        for frame,pitch,roll,yaw in keys:
            if name=='Commons 06 | Sage':
                frame=416+round((frame-312)*44/54)
            controller.rotation_euler=tuple(radians(v) for v in (pitch,roll,yaw))
            controller.keyframe_insert(data_path='rotation_euler',frame=frame,group='Glance')
        action=controller.animation_data.action
        action.name='Glance | '+name
        for curve in action.fcurves:
            for key in curve.keyframe_points:
                key.interpolation='BEZIER'
                key.handle_left_type=key.handle_right_type='AUTO_CLAMPED'
            curve.update()
    bpy.context.view_layer.update()
