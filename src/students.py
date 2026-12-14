"""Populate the original room furniture with seated, fully clothed CC0 adults.

The import stage joins an outfit and its props once. All occupants using the
same pose then share a mesh, with the individual colour changes on material slots.
"""
import os
from pathlib import Path
from math import cos, sin, pi
import random
import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector


_MODELS = Path(os.environ['REBER_CHARACTER_DIR']) / 'people' if os.getenv('REBER_CHARACTER_DIR') else None
_SEAT = {'Avery': .457, 'Micah': .439, 'Owen': .430, 'Sage': .411}
# These positions refer to the task chairs before they are pulled out.
_COMMONS = [
    ('Avery',  4.91,  4.60,  .03),
    ('Owen',   9.06,  6.35, -.04),
    ('Sage',   6.34,  9.11, -.02),
    ('Micah',  8.34,  7.80,  .06),
    ('Avery', 16.19,  7.81,  .015),
    ('Sage',  10.81, 13.81, -.02),
    ('Micah', 17.07, 12.47,  .08),
    ('Avery', 20.31, 14.10, -.02),
]
_ROWS = dict(A=-37.19,B=-36.27,C=-35.35,D=-34.43,E=-33.51,F=-31.56,
             G=-30.61,H=-29.67,J=-28.73,K=-27.79,L=-26.85)
_LECTURE = dict(A=(-5,-2,2),B=(-4,-3,1),C=(-5,-3,3),D=(-4,-1,2),E=(-1,1),
                F=(-5,-3,-2,0,1),G=(-3,-2,0,1),H=(-5,-3,0,2,4),
                J=(-4,-2,-1,2,5),K=(-5,-2,0,3),L=(-5,-3,1,3,4))
OCCUPIED=frozenset((r,i) for r,indices in _LECTURE.items() for i in indices)
_TINTS = [(1.,1.,1.), (.38,.53,.62), (1.,.48,.32), (.52,.68,.34),
          (.64,.43,.83), (.24,.28,.43), (.61,.86,.95), (.91,.13,.085)]

# Letter keys map to a fixed chair index, not the seat number printed on it.
_ROSTER=dict(A='MAS',B='SOM',C='AMO',D='OMA',E='SA',
             F='MAOSA',G='OSAM',H='SMAOS',J='OASMA',K='MSAO',L='AOMSA')
_NAMES=dict(A='Avery',M='Micah',O='Owen',S='Sage')
_FABRICS=[(.125,.17,.22),(.13,.13,.15),(.43,.39,.31),(.64,.63,.59),
          (.56,.26,.22),(.19,.28,.29),(.14,.20,.32),(.21,.24,.17),
          (.27,.16,.18),(.31,.35,.40),(.44,.32,.22),(.75,.81,.83)]
_HAIR=[(.16,.19,.21),(.47,.39,.31),(.18,.14,.09),(.85,.66,.49),
       (1.26,.98,.68),(.052,.081,.11),(.24,.23,.22),(.55,.53,.58)]


def _lecture_mesh(source,name):
    """Rest the forearms on the writing surface, keeping the original hands."""
    mesh=source.copy()
    mesh.name='Lecture | '+name
    if name in ('Sage','Micah'):
        bm=bmesh.new()
        bm.from_mesh(mesh)
        prop={i for i,m in enumerate(mesh.materials) if m.name.startswith('Prop | ')}
        remove={v for f in bm.faces if f.material_index in prop for v in f.verts}
        bmesh.ops.delete(bm,geom=list(remove),context='VERTS')
        bm.to_mesh(mesh)
        bm.free()
    xyz=np.empty(3*len(mesh.vertices),dtype=np.float32)
    mesh.vertices.foreach_get('co',xyz)
    x,y,z=xyz.reshape((-1,3)).T
    n=np.empty(len(mesh.polygons),dtype=np.int32)
    mat=np.empty_like(n)
    vi=np.empty(len(mesh.loops),dtype=np.int32)
    mesh.polygons.foreach_get('loop_total',n)
    mesh.polygons.foreach_get('material_index',mat)
    mesh.loops.foreach_get('vertex_index',vi)
    skin=np.zeros(len(x),dtype=bool)
    skin[vi]=np.repeat(np.array(['body.body' in m.name for m in mesh.materials])[mat],n)
    def ramp(t):
        t=np.clip(t,0.,1.)
        return t*t*(3.-2.*t)
    def elbow(a,py,pz):
        dy,dz=y-py,z-pz
        y[:]=py+dy*np.cos(a)-dz*np.sin(a)
        z[:]=pz+dy*np.sin(a)+dz*np.cos(a)
    if name in ('Sage','Micah'):
        # Turn the raised forearm down, blending the rotation at the elbow.
        arm=skin&((x>0)|(z>1.00))&(z>.77)&(y<-.115)&(z<1.20)&((z<1.043)|(y<-.23))
        free_hand=skin&(x<0)&(z<.90)
        elbow(arm*ramp((-y-.115)/.132)*(.99 if name=='Sage' else .908),-.114,.845)
        if name=='Micah':
            z+=.064*free_hand*ramp((-y-.16)/.19)*ramp((.88-z)/.1)
        z-=(.031*free_hand+.048*arm)*ramp((-y-.165)/.18)
        z-=.034*(~skin)*ramp((z-.48)/.19)*ramp((.88-z)/.145)
        if name=='Micah':
            y+=.047*ramp(-y/.121)*ramp((z-.50)/.15)*ramp((.92-z)/.17)*(~skin)
    elif name=='Owen':
        # Raise the resting hands to the level of a tablet-arm chair.
        a=skin*(z>.385)*ramp((.93-z)/.20)*ramp((-y-.255)/.18)
        elbow(-.729*a,-.334,.845)
        y+=.153*a
        z-=.009*a
        t=ramp((z-.49)/.14)*ramp((1.15-z)/.41)
        y+=.097*t*ramp((.048-y)/.154)
        z-=.069*(~skin)*ramp((-y-.071)/.096)*ramp((z-.45)/.18)*ramp((.83-z)/.115)
        # The front hem folds in just above the lap, clearing the tablet rim.
        lap=(~skin)*ramp((z-.615)/.043)*ramp((.827-z)/.072)
        y+=lap*np.maximum(-.108-y,0.)
        x*=.94
    elif name=='Avery':
        z+=.013*ramp((-y-.156)/.12)*ramp((z-.64)/.075)
    mesh.vertices.foreach_set('co',xyz)
    mesh.update()
    return mesh


def _notepads(collection):
    from classroom import _Batch, _material
    b=_Batch(collection)
    paper=_material('Ruled notepad paper','efede5')
    ink=_material('Ballpoint ink','293956')
    line=_material('College rule','8ba8b7')
    rng=random.Random(7120)
    for row,k in sorted(OCCUPIED):
        if _ROSTER[row][_LECTURE[row].index(k)]=='A' or rng.random()<.27:
            continue
        b.place((_ROWS[row]-.301,5.94+k*.70+.039,.736),rng.uniform(-.19,.19))
        b.box(paper,(0,0,.001),(.222,.183,.002),.002)
        for n in range(16):
            a=-.093+n*.012
            b.box(line,(a,0,.0021),(.0006,.169,.0002))
            if n>rng.randint(4,13): continue
            u=-.071
            for j in range(rng.randint(2,4)):
                d=rng.uniform(.010,.029)
                b.tube(ink,(a-.003,u,.0025),(a-.005,u+d,.0025),.00043,4)
                u+=d+.008
        if rng.random()<.66:
            b.tube(ink,(-.081,.113,.004),(.051,.121,.004),.0037,7)
            b.tube(line,(-.091,.1125,.004),(-.081,.113,.004),.0005,7,.0037)
    b.finish('135 | Notes on occupied tablets')


def _read_model(name):
    bpy.ops.object.select_all(action='DESELECT')
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(_MODELS / (name + '.glb')))
    imported = list(set(bpy.data.objects)-before)
    pieces = sorted([o for o in imported if o.type=='MESH'], key=lambda o:o.name)
    bpy.context.view_layer.update()
    for obj in pieces:
        obj.data.transform(obj.matrix_world.copy())
        obj.parent = None
        obj.matrix_world = Matrix.Identity(4)
        obj.select_set(True)
    bpy.context.view_layer.objects.active = pieces[0]
    for obj in imported:
        if obj.type!='MESH':
            bpy.data.objects.remove(obj,do_unlink=True)
    bpy.ops.object.join()
    temp = pieces[0]
    mesh = temp.data
    mesh.name = 'Seated | '+name
    bpy.data.objects.remove(temp,do_unlink=True)
    # Fit each lower leg to the castor chair. Keep the soles on the floor
    # and the torso, arms and handheld accessory in the original pose.
    co = np.empty(len(mesh.vertices)*3,dtype=np.float32)
    mesh.vertices.foreach_get('co',co)
    z=co[2::3]
    t=np.clip((z-.095)/(_SEAT[name]-.095),0.,1.)
    z += (.464-_SEAT[name])*t*t*(3.-2.*t)
    mesh.vertices.foreach_set('co',co)
    mesh.update()
    return mesh


def _tint(obj, slots, rgb):
    for slot in slots:
        mat=slot.material.copy()
        mat.name = 'Tint | '+obj.name
        slot.link='OBJECT'
        slot.material=mat
        node=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not node:
            continue
        color=node.inputs['Base Color']
        mix=mat.node_tree.nodes.new('ShaderNodeMixRGB')
        mix.location=(node.location.x-238,node.location.y)
        mix.blend_type='MULTIPLY'
        mix.inputs[0].default_value=1.
        mix.inputs[2].default_value=(*rgb,1.)
        if color.is_linked:
            mat.node_tree.links.new(color.links[0].from_socket,mix.inputs[1])
        else:
            mix.inputs[1].default_value=color.default_value
        mat.node_tree.links.new(mix.outputs[0],color)


def _shirt(obj, choice):
    slots = [s for s in obj.material_slots if s.material]
    top = [s for s in slots if ' | top' in s.material.name] or [
        s for s in slots if 'casualsuit' in s.material.name]
    _tint(obj,top,_TINTS[choice] if isinstance(choice,int) else choice)
    for s in top:
        tree=s.material.node_tree
        bs=next((n for n in tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if bs is None:
            continue
        bs.inputs['Roughness'].default_value=.84
        bs.inputs['Sheen Weight'].default_value=.14
        # Slightly irregular jersey, overlaid on the original garment normal.
        grain=tree.nodes.new('ShaderNodeTexNoise')
        grain.location=(-1050,-710)
        grain.inputs['Scale'].default_value=147
        grain.inputs['Detail'].default_value=2.4
        ridge=tree.nodes.new('ShaderNodeBump')
        ridge.location=(-530,-610)
        ridge.inputs['Distance'].default_value=.0011
        ridge.inputs['Strength'].default_value=.38
        normal=bs.inputs['Normal']
        if normal.is_linked:
            tree.links.new(normal.links[0].from_socket,ridge.inputs['Normal'])
        tree.links.new(grain.outputs['Fac'],ridge.inputs['Height'])
        tree.links.new(ridge.outputs['Normal'],normal)


def people(collection, commons_collection):
    """Populate the supplied collection. The caller owns its visibility."""
    templates={name:_read_model(name) for name in _SEAT}
    bpy.context.view_layer.update()
    room=list(commons_collection.all_objects)
    chairs=[o for o in room if 'Caster task chair' in o.name
            and not(o.location.x>18 and o.location.y<10.8)]
    tables=[o for o in room if 'Shared maple table' in o.name]
    islands=[o for o in room if 'Triad' in o.name]
    def place(person,title,position,yaw,tint,scale_z=1.):
        ob=bpy.data.objects.new(title+' | '+person,templates[person])
        collection.objects.link(ob)
        ob.location=position
        ob.rotation_euler.z=yaw
        ob.scale.z=scale_z
        _shirt(ob,tint)
        return ob

    for i,(name,x,y,turn) in enumerate(_COMMONS):
        center=Vector((x,y,0))
        chair=min(chairs,key=lambda o:(o.location-center).length)
        if (chair.location-center).length>.35:
            continue
        chairs.remove(chair)
        island=y>10.8
        table=min(islands if island else tables,key=lambda o:(o.location-center).length)
        # Swivel the reading chair away from the traffic aisle with its occupant.
        if i==4:
            chair.rotation_euler.z += .91
        angle=chair.rotation_euler.z
        if island:
            outward=(chair.location-table.location).normalized()
            separation=1.39
        else:
            a=table.rotation_euler.z
            outward=Vector((-sin(a),cos(a),0))
            if (chair.location-table.location).dot(outward)<0:
                outward.negate()
            separation=1.006
        if name=='Owen':
            separation += .075
        pull=max(0.,separation-(chair.location-table.location).dot(outward))
        chair.location+=outward*pull
        chair['pulled_out_m']=pull
        hips=chair.location+Vector((sin(angle),-cos(angle),0))*.062
        tint=(5,7,4,6,2,2,3,0)[i]
        ob=place(name,'Commons %02d'%(i+1),hips,angle+pi+turn,tint)
        if i in (0,1,6):
            hair=[s for s in ob.material_slots if s.material and '.short' in s.material.name]
            _tint(ob,hair,(.12,.16,.25))
        ob['seat']=chair.name
    # The class poses share four meshes. The Commons retain the unaltered props.
    templates={name:_lecture_mesh(mesh,name) for name,mesh in templates.items()}
    rng=random.Random(13518)
    for row,indices in _LECTURE.items():
        for k,code in zip(indices,_ROSTER[row]):
            name=_NAMES[code]
            x,y=_ROWS[row],5.94+k*.70
            tint=rng.choice(_FABRICS)
            if row=='B' and k==1: tint=(.15,.25,.35)
            height=(1.041 if name=='Avery' else 1.032)+rng.uniform(-.009,.009)
            yaw=.011*k+rng.uniform(-.045,.045)
            ob=place(name,'Reber 135 '+row+str(k),(x,y,0),-pi/2+yaw,tint,height)
            ob['seat']=row+str(k)
            ob.scale.x=rng.uniform(.90,1.015)
            hair=[s for s in ob.material_slots if s.material and
                  any(term in s.material.name for term in ('.short','.bob','fine hair roots'))]
            tone=rng.choice(_HAIR)
            if code=='O':
                tone=(.028,.04,.05) if k>0 else (.21,.22,.22)
            _tint(ob,hair,tone)
    _notepads(collection)
    bpy.context.view_layer.update()
