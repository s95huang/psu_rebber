"""Seasonal planting for the alternate parking-lot camera only."""
import math
from random import Random

import bpy
from mathutils import Vector

from vegetation import plant


def _gate(obj,start,stop=None):
    for f,hide in ((1,True),(start-1,True),(start,False)):
        obj.hide_render = obj.hide_viewport = hide
        obj.keyframe_insert('hide_render',frame=f)
        obj.keyframe_insert('hide_viewport',frame=f)
    if stop:
        for f,hide in ((stop-1,False),(stop,True)):
            obj.hide_render = obj.hide_viewport = hide
            obj.keyframe_insert('hide_render',frame=f)
            obj.keyframe_insert('hide_viewport',frame=f)


def _transition(owner,prop,starts,values):
    # Adjacent hold keys keep the earlier campus tour exactly as designed.
    previous = tuple(getattr(owner,prop))
    setattr(owner,prop,previous)
    owner.keyframe_insert(prop,frame=1)
    for start,color in zip(starts,values):
        setattr(owner,prop,previous)
        owner.keyframe_insert(prop,frame=start-1)
        setattr(owner,prop,color)
        owner.keyframe_insert(prop,frame=start)
        previous=color


def _tint(starts):
    spring=[(.047,.109,.015),(.08,.163,.024),(.13,.237,.029),
            (.176,.306,.041),(.255,.38,.067)]
    summer=[(.016,.053,.011),(.033,.099,.015),(.052,.159,.022),
            (.086,.211,.036),(.121,.253,.045),(.166,.314,.067)]
    autumn=[(.216,.021,.005),(.383,.039,.005),(.52,.077,.012),
            (.717,.165,.018),(.912,.287,.018)]
    gold=[(.195,.074,.003),(.395,.149,.008),(.611,.244,.006),
          (.839,.391,.013),(.919,.516,.019),(.992,.624,.066)]
    for species,fall in [('Maple',autumn),('Blossom',gold)]:
        for i,orange in enumerate(fall):
            mat=bpy.data.materials.get(f'Arboretum | {species} {i+1}')
            if not mat:
                continue
            initial=tuple(mat.diffuse_color[:3]) if species=='Blossom' else spring[i]
            values=[(*col,1) for col in (initial,summer[i],orange,orange)]
            _transition(mat,'diffuse_color',starts,values)
            for n in mat.node_tree.nodes:
                if n.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT'):
                    _transition(n.inputs[0],'default_value',starts,values)


def _deciduous(winter):
    # Existing meshes place the bark in slot 0. Delete only the leaf polygons
    # in winter. No new mesh copies, no transparent shell, no winter shadows.
    group=bpy.data.node_groups.new('Season | Bare branches','GeometryNodeTree')
    for io in ('INPUT','OUTPUT'):
        group.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
    n=group.nodes.new
    src=n('NodeGroupInput')
    src.location=(-500,200)
    index=n('GeometryNodeInputMaterialIndex')
    index.location=(-520,-100)
    compare=n('ShaderNodeMath')
    compare.operation='GREATER_THAN'
    compare.location=(-287,-105)
    compare.inputs[1].default_value=.5
    remove=n('GeometryNodeDeleteGeometry')
    remove.domain='FACE'
    remove.mode='ALL'
    dst=n('NodeGroupOutput')
    dst.location=(250,0)
    group.links.new(src.outputs[0],remove.inputs['Geometry'])
    group.links.new(index.outputs[0],compare.inputs[0])
    group.links.new(compare.outputs[0],remove.inputs['Selection'])
    group.links.new(remove.outputs[0],dst.inputs[0])
    for obj in list(bpy.context.scene.objects):
        if obj.type!='MESH' or not obj.data.name.startswith(('Campus | Blossom','Campus | Maple')):
            continue
        mod=obj.modifiers.new('Winter • drop leaves','NODES')
        mod.node_group=group
        for f,enabled in ((1,False),(winter-1,False),(winter,True)):
            mod.show_render=mod.show_viewport=enabled
            mod.keyframe_insert('show_render',frame=f)
            mod.keyframe_insert('show_viewport',frame=f)


def _make(collection,name,points,faces,slots,indices=None):
    data=bpy.data.meshes.new('Season | '+name)
    data.from_pydata(points,[],faces)
    for mat in slots:
        data.materials.append(mat)
    if indices:
        data.polygons.foreach_set('material_index',indices)
    data.update()
    obj=bpy.data.objects.new(data.name,data)
    collection.objects.link(obj)
    return obj


def _material(name,rgb):
    mat=bpy.data.materials.new('Season | '+name)
    mat.diffuse_color=(*rgb,1)
    mat.use_nodes=True
    p=mat.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=mat.diffuse_color
    p.inputs['Roughness'].default_value=.77
    return mat


def _islands(collection,trees,grade,spring):
    curb=_material('Granite edging',(.34,.304,.251))
    mulch=_material('Mulch',(.068,.035,.018))
    points,faces,ids=[],[],[]
    for x,y,h,kind,seed in trees:
        z=grade(x,y)+.012
        origin=len(points)
        for i in range(36):
            theta=i*math.tau/36
            for r,d in ((1.06,-.022),(1.06,.086),(1.04,.109),(.909,.109),(.899,.075)):
                points.append((x+math.cos(theta)*r,y+.856*math.sin(theta)*r,z+d))
        for i in range(36):
            for j in range(4):
                a=origin+i*5+j
                b=origin+(i+1)%36*5+j
                faces.append((a,b,b+1,a+1))
                ids.append(0)
        faces.append(tuple(origin+4+i*5 for i in range(36)))
        ids.append(1)
        obj=plant(kind,(x,y,z+.024),h,seed,collection)
        _gate(obj,spring)
    _gate(_make(collection,'Tree wells',points,faces,[curb,mulch],ids),spring)


def _litter(collection,grade,fall,winter):
    rng=Random(219)
    u=rng.uniform
    palette=[_material('Leaf '+str(i),rgb) for i,rgb in enumerate([
        (.67,.116,.013),(.936,.419,.02),(.353,.069,.013),(.466,.189,.019),(.24,.064,.012)])]
    # An asymmetric folded maple leaf, with a shallow ridge and petiole.
    edges=[(.03,-.84),(.117,-.39),(.528,-.34),(.421,-.183),(.858,.11),
           (.628,.164),(.635,.433),(.239,.289),(.295,.67),(.133,.608),
           (0,1),(-.117,.598),(-.281,.677),(-.232,.246),(-.68,.49),
           (-.597,.162),(-.835,.092),(-.44,-.178),(-.569,-.34),(-.105,-.39),(-.028,-.84)]
    base=[(x,y,.11*abs(x)+.042*y*y) for x,y in edges]+[(0,-.12,.013)]
    forms=[(len(edges),i,(i+1)%len(edges)) for i in range(len(edges))]
    # The resting leaves are small, single low-cost silhouettes.
    points,faces,ids=[],[],[]
    for i in range(690):
        if i<285:
            x=u(-8,17)
            y=39.78+rng.gauss(0,.35)
        elif i<520:
            x=u(-10,16)
            y=u(40.1,45.66)
        else:
            x=u(-12,17)
            y=u(33.69,33.98)
        z=grade(x,y)+(.037 if .07<x<2.43 and y>=34 else .016)
        if y<34:
            z=grade(x,y)+.014
        a=u(0,math.tau)
        s=u(.037,.096)
        j=len(points)
        for dx,dy,h in base[:-1]:
            points.append((x+s*(dx*math.cos(a)-dy*math.sin(a)),
                           y+s*(dy*math.cos(a)+dx*math.sin(a)),z+s*h))
        faces.append(tuple(range(j,len(points))))
        ids.append(rng.randrange(5))
    _gate(_make(collection,'October • windrows',points,faces,palette,ids),fall,winter)
    templates=[]
    for k in range(21):
        if k<5:
            ob=_make(collection,'October • flutter',base,forms,[palette[k]])
            templates.append(ob.data)
        else:
            ob=bpy.data.objects.new('Season | October • flutter',rng.choice(templates))
            collection.objects.link(ob)
        x,y=u(-4.9,11.95),u(38.9,44.62)
        phase=u(0,math.tau)
        size=u(.046,.082)
        ob.scale=(size,)*3
        begin=fall-rng.randrange(-27,48)
        span=rng.randint(63,99)
        _gate(ob,max(fall,begin),winter)
        for i in range(10):
            t=i/9
            f=round(begin+t*span)
            phase_i=phase+12*t
            px=x+t*.82+.29*math.sin(phase_i)
            py=y+.34*math.cos(phase_i)
            ground=.035 if .061<px<2.437 else .016
            z=grade(px,py)+ground+(1-t)*5.94
            ob.location=(px,py,z)
            ob.rotation_euler=(.75*math.sin(phase_i)*(1-t),t*math.tau,phase+7*t)
            ob.keyframe_insert('location',frame=f)
            ob.keyframe_insert('rotation_euler',frame=f)


def foliage(collection,grade,starts):
    """Add deciduous color, winter branches and foreground planting by season."""
    spring,summer,autumn,winter=starts
    trees=[
        (13.31,41.47,8.42,'blossom',1804),
        (-3.01,44.66,11.32,'maple',1257),
        (-13.75,53.44,10.57,'maple',2434),
        (18.75,53.79,8.92,'blossom',6412),
        (26.25,54.18,11.02,'maple',8735)]
    _islands(collection,trees,grade,spring)
    _tint(starts)
    _deciduous(winter)
    _litter(collection,grade,autumn,winter)
    bpy.context.scene.frame_set(bpy.context.scene.frame_current)
