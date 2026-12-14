"""Reber 135 presenter. Source and license in docs/models/lecturer.md.

The original static mesh gets a compact editable rig. All poses are ordinary
Blender keys, including the gesture following the projected curve.
"""
import os
from pathlib import Path
from math import sin, cos, pi, radians, degrees, exp, sqrt, atan2, hypot

import bpy
import numpy as np
from mathutils import Matrix, Vector


_ORIGIN = Vector((-40.198, 7.414, .191))
_STANCE = -16.
_BONES = [
    ('Standing', None, (0,0,.08)),
    ('Spine', 'Standing', (0,.012,.814)),
    ('Head', 'Spine', (-.007,-.031,1.336)),
    ('Upper arm.L', 'Spine', (.153,-.022,1.269)),
    ('Elbow.L', 'Upper arm.L', (.144,-.239,1.281)),
    ('Wrist.L', 'Elbow.L', (.111,-.444,1.334)),
    ('Upper arm.R', 'Spine', (-.157,.002,1.27)),
    ('Elbow.R', 'Upper arm.R', (-.258,.006,1.06)),
    ('Wrist.R', 'Elbow.R', (-.267,-.047,.861)),
]


def _read(collection):
    for ob in bpy.context.selected_objects:
        ob.select_set(False)
    before=set(bpy.data.objects)
    path=Path(os.environ['REBER_CHARACTER_DIR'])/'lecturer'/'Nora.glb'
    bpy.ops.import_scene.gltf(filepath=str(path))
    bpy.context.view_layer.update()
    imported=set(bpy.data.objects)-before
    pieces=sorted([ob for ob in imported if ob.type=='MESH'],key=lambda o:o.name)
    matrices={ob:ob.matrix_world.copy() for ob in pieces}
    for ob in pieces:
        ob.parent=None
        ob.data.transform(matrices[ob])
        ob.matrix_world=Matrix.Identity(4)
        ob.select_set(True)
    for ob in imported-set(pieces):
        bpy.data.objects.remove(ob,do_unlink=True)
    body=pieces[0]
    bpy.context.view_layer.objects.active=body
    bpy.ops.object.join()
    body.name='135 | Lecturer • Nora'
    body.data.name='Lecturer | Wardrobe and skin'
    if collection not in body.users_collection:
        collection.objects.link(body)
    for c in list(body.users_collection):
        if c != collection:
            c.objects.unlink(body)
    for mat in body.data.materials:
        if 'braid01' in mat.name or 'fine hair roots' in mat.name:
            tree=mat.node_tree
            p=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
            base=p.inputs['Base Color']
            if base.is_linked:
                tex=base.links[0].from_socket
                tone=tree.nodes.new('ShaderNodeMixRGB')
                tone.location=(p.location.x-235,p.location.y+260)
                tone.inputs[0].default_value=.53
                tone.inputs[2].default_value=(.154,.127,.111,1)
                tree.links.new(tex,tone.inputs[1])
                tree.links.new(tone.outputs[0],base)
            p.inputs['Roughness'].default_value=.68
        if mat.name.startswith('Nora | top'):
            mat.name='Lecturer | Blue-grey knit'
            tree=mat.node_tree
            p=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
            base=p.inputs['Base Color']
            for link in list(base.links):
                tree.links.remove(link)
            mat.diffuse_color=(.109,.163,.182,1)
            base.default_value=mat.diffuse_color
            p.inputs['Roughness'].default_value=.82
            p.inputs['Sheen Weight'].default_value=.161
            # Keep the supplied knit normal map, adding a fine heathered colour.
            xyz=tree.nodes.new('ShaderNodeTexCoord')
            xyz.location=(-1080,590)
            n=tree.nodes.new('ShaderNodeTexNoise')
            n.location=(-845,590)
            n.inputs['Scale'].default_value=254
            n.inputs['Detail'].default_value=2
            tree.links.new(xyz.outputs['Object'],n.inputs[0])
            ramp=tree.nodes.new('ShaderNodeValToRGB')
            ramp.location=(-568,590)
            ramp.color_ramp.elements[0].color=(.055,.075,.087,1)
            ramp.color_ramp.elements[1].color=(.198,.266,.296,1)
            tree.links.new(n.outputs[0],ramp.inputs[0])
            tree.links.new(ramp.outputs[0],base)
    return body


def _ramp(x,lo,hi):
    t=np.clip((x-lo)/(hi-lo),0,1)
    return t*t*(3-2*t)


def _weights(body):
    mesh=body.data
    xyz=np.empty(len(mesh.vertices)*3,dtype=np.float32)
    mesh.vertices.foreach_get('co',xyz)
    x,y,z=xyz.reshape((-1,3)).T
    slots=np.empty(len(mesh.polygons),dtype=np.int32)
    counts=np.empty_like(slots)
    vi=np.empty(len(mesh.loops),dtype=np.int32)
    mesh.polygons.foreach_get('material_index',slots)
    mesh.polygons.foreach_get('loop_total',counts)
    mesh.loops.foreach_get('vertex_index',vi)
    material=np.zeros(len(x),dtype=np.int32)
    material[vi]=np.repeat(slots,counts)
    def mask(label):
        return np.array([label in mat.name for mat in mesh.materials])[material]
    knit=mask('Blue-grey knit')
    skin=mask('anatomical body.body')
    torso=_ramp(z,.704,1.19)
    head=torso*_ramp(z,1.315,1.381)*(1-_ramp(-y,.156,.226))*(~knit)
    hair=mask('braid01')
    head[hair]=_ramp(z[hair],1.121,1.424)
    head[mask('teeth_base')]=1
    # Separate the pointing sleeve from the bodice at the underarm.
    l=_ramp(-y+.78*np.maximum(x-.117,0),.018,.142)
    l*=_ramp(z,1.187,1.229)*_ramp(x,.072,.112)*knit
    l=np.maximum(l,knit*_ramp(-y,.127,.175)*_ramp(z,1.183,1.222)*_ramp(x,.048,.092))
    l=np.maximum(l,knit*_ramp(-y,.184,.281))
    l=np.maximum(l,skin*_ramp(-y,.181,.253))
    l*=1-head
    le=l*_ramp(-y,.161,.308)
    lw=le*_ramp(-y,.407,.465)
    r=_ramp(-x,.191,.231)*_ramp(z,.686,.745)*(knit|skin)
    r*=1-head
    re=r*_ramp(z,1.112,1.004)
    rw=re*_ramp(z,.9,.835)
    fixed=(1-torso)*(1-r-l)
    trunk=1-fixed-head-l-r
    weights=(fixed,trunk,head,l-le,le-lw,lw,r-re,re-rw,rw)
    for (name,_,_),w in zip(_BONES,weights):
        group=body.vertex_groups.new(name=name)
        quantized=np.rint(w*255).astype(np.int16)
        for i in np.unique(quantized):
            if i>0:
                group.add(np.flatnonzero(quantized==i).tolist(),float(i)/255,'REPLACE')
    # Extra ease at the waist and chest, with a soft fold above the hem.
    ease=knit*_ramp(z,.773,.899)*_ramp(z,1.209,1.084)*(1-l)*(1-r)
    wave=np.sin(z*88+6*x+2.2*np.sin(y*16.6))
    x+=ease*(.016+.004*wave)*np.tanh(x*12)
    y+=ease*(.021+.006*wave)*np.tanh((y+.013)*17)
    # The knit hangs freely below the chest instead of hugging each fold.
    drape=knit*(1-l)*(1-r)*_ramp(-y,.037,.097)*_ramp(z,.914,1.048)*_ramp(z,1.2,1.158)
    edge=-.148+.061*(x/.16)**2
    y+=drape*np.clip(edge-y,-.026,.012)
    mesh.vertices.foreach_set('co',xyz)
    mesh.update()


def _rig(collection,body):
    data=bpy.data.armatures.new('Lecture gestures')
    rig=bpy.data.objects.new('135 | Presenter • movement',data)
    collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    body.select_set(False)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,parent,point in _BONES:
        bone=data.edit_bones.new(name)
        bone.head=Vector(point)
        # Rest axes align with local XYZ, with origins at the actual joints.
        bone.tail=bone.head+Vector((0,.081 if parent else .157,0))
        if parent:
            bone.parent=data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    mod=body.modifiers.new('Lecture gestures','ARMATURE')
    mod.object=rig
    mod.use_deform_preserve_volume=True
    body.parent=rig
    rig.location=_ORIGIN
    rig.rotation_euler.z=radians(_STANCE)
    rig.display_type='WIRE'
    data.display_type='STICK'
    rig.hide_render=True
    rig.select_set(False)
    return rig


def _orient(heading,pitch=0,roll=0):
    return (Matrix.Rotation(radians(heading),3,'Z') @
            Matrix.Rotation(radians(-pitch),3,'X') @
            Matrix.Rotation(radians(roll),3,'Y'))


def _animate(rig):
    # Frame, torso heading, gaze, gaze elevation, upper arm yaw and elevation,
    # forearm yaw and elevation, finger yaw and elevation, relaxed elbow bend.
    poses=[
        (545,  3, 29,  1, 28,-59,  -7,  9, -11,  3,  7),
        (563,  6, 35,  3, 31,-56,  -2, 15,  -7, 10, 12),
        (576,  7, 32, -2, 31,-61,  -3,  4,  -2, -3, 11),
        (590,  4, 23,  0, 28,-60,  -3,  6,   1,  0,  9),
        (605, -2, -6,  5, 21,-49,   2,  0,   1, -5,  6),
        (621, -9,-21,  6, 12,-41, -10,  1, -14,  1,  5),
        (636,-13,-23,  4,  7,-42, -13,  0, -13, -2,  6),
        (647,-14,-17,  8,  8,-44, -11,  1, -15,  0,  4),
        (662,-16,-25, 10,  2,-36, -16,  6, -21,  8,  4),
        (674,-18,-29, 13, -6,-21, -22, 15, -28, 13,  5),
        (689,-21,-31, 15,-18,  3, -28, 21, -30, 18,  7),
        (702,-22,-28, 16,-22, 12, -31, 19, -31, 20,  8),
        (713,-21,-26, 14,-21,  8, -30, 16, -29, 17,  7),
    ]
    # Aim at the very same displacement law as the projection and moving cart.
    # The eyes track first. The elbow and shoulder trail the fingertip.
    def target(t):
        t=max(0,t)
        w=sqrt(15)
        u=exp(-t)*(cos(w*t)+sin(w*t)/w)
        dx=-41.243-(_ORIGIN.x+.129)
        dy=5.31+1.992*t/6-(_ORIGIN.y-.085)
        dz=1.924+.424*u-(_ORIGIN.z+1.269)
        return degrees(atan2(dx,-dy)),degrees(atan2(dz,hypot(dx,dy)))
    for f in range(721,846,4):
        t=(f-721)/24
        a,b=target(t)
        c,d=target(t-.09)
        e,g=target(t+.08)
        spine=-22-(t/6)**1.44*25+sin(t*2.15)*.65
        poses.append((f,spine,e+2.8,g*.87-2,c+6,d*.68-4,c-1.8,d*.95-.6,
                      a,b,6.9+sin(t*2.21)*1.7))
    poses.extend([
        (852,-44,-72,11,-63, 4,-76,14,-76,18,8),
        (864,-42,-70, 9,-49,-7,-65,10,-70,12,6)])
    for values in poses:
        f,torso,gaze,look,sy,sp,ey,ep,wy,wp,arm=values
        phase=(f-545)/24
        lean=1.06*sin(phase*1.08)-1.32
        sway=1.1*sin(phase*.93)
        rotations={
            'Standing':_orient(_STANCE),
            'Spine':_orient(torso,lean,sway),
            'Head':_orient(gaze,look,.85*sin(phase*1.72)),
            'Upper arm.L':_orient(sy,sp,2.1),
            'Elbow.L':_orient(ey,ep,1.03),
            'Wrist.L':_orient(wy,wp,-1.54),
            'Upper arm.R':_orient(torso+2,1.9*sin(phase*1.19),-.8),
            'Elbow.R':_orient(torso+2,arm,1.8),
            'Wrist.R':_orient(torso+4,arm+1.8*sin(phase*1.7),2)}
        for name,parent,_ in _BONES:
            if not parent:
                continue
            bone=rig.pose.bones[name]
            bone.rotation_mode='QUATERNION'
            q=(rotations[parent].transposed() @ rotations[name]).to_quaternion()
            if q.dot(bone.rotation_quaternion)<0:
                q.negate()
            bone.rotation_quaternion=q
            bone.keyframe_insert(data_path='rotation_quaternion',frame=f,group=name)
        spine=rig.pose.bones['Spine']
        spine.location=(.012*sin(phase*.875),.006*sin(phase*1.034),.003*sin(phase*2.031))
        spine.keyframe_insert(data_path='location',frame=f,group='Spine')
    for curve in rig.animation_data.action.fcurves:
        for k in curve.keyframe_points:
            k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'


def teach(collection):
    """Import the lecturer and return the animated armature."""
    body=_read(collection)
    _weights(body)
    rig=_rig(collection,body)
    _animate(rig)
    bpy.context.scene.frame_set(bpy.context.scene.frame_current)
    return rig
