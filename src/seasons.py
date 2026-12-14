"""Four local civil days over the Alumni lot. All keys run in native Blender."""
from math import sin,cos,pi,sqrt,atan2,acos,asin,radians,degrees
import bpy
from mathutils import Vector

START=(1106,1202,1298,1394)
DAYS=(('Spring',112,4,'22 Apr'),('Summer',172,4,'21 Jun'),
      ('Fall',293,4,'20 Oct'),('Winter',355,5,'21 Dec'))

def solar(day,hr,west):
    # NOAA fractional year for a non-leap year, campus axes rotated by 45°.
    g=2*pi/365*(day-1+(hr-12)/24)
    eq=229.18*(.000075+.001868*cos(g)-.032077*sin(g)-.014615*cos(2*g)-.040849*sin(2*g))
    dec=.006918-.399912*cos(g)+.070257*sin(g)-.006758*cos(2*g)+.000907*sin(2*g)-.002697*cos(3*g)+.00148*sin(3*g)
    lat=radians(40.79347)
    ha=radians(15*hr+eq/4-77.86443+15*west-180)
    n=cos(lat)*sin(dec)-sin(lat)*cos(dec)*cos(ha)
    e=-cos(dec)*sin(ha)
    z=sin(lat)*sin(dec)+cos(lat)*cos(dec)*cos(ha)
    return Vector(((e-n)/sqrt(2),(e+n)/sqrt(2),z))

def smooth(lo,hi,x):
    t=max(0,min(1,(x-lo)/(hi-lo)))
    return t*t*(3-2*t)

def lerp(a,b,k):
    return tuple(v*(1-k)+w*k for v,w in zip(a,b))

def visibility(objects,start,end=1489):
    for obj in list(objects):
        for frame,hide in [(start-1,True),(start,False),(end,False),(end+1,True)]:
            for path in ('hide_render','hide_viewport'):
                setattr(obj,path,hide)
                obj.keyframe_insert(data_path=path,frame=frame)

def lighting(b,c):
    # Distinct illuminated diffusers and area lights throw light onto real
    # geometry. At night the glass still reflects the sky and the opposite row.
    powers=[]
    def lamp(title,place,aim,size,power,color,ratio=1):
        o=b.area(title,place,size,0,c,color,aim,ratio)
        powers.append((o.data,'energy',power))
    for x in (-5.12,5.12):
        lamp('East / wall pack',(x,32.033,3.562),(x,33.4,-.72),.398,96,(1,.7,.41),.41)
        lamp('East / warm reflection on brick',(x,32.033,3.481),(x,31.77,2.56),.314,5.8,(1,.67,.34),.25)
    lamp('East / glow from parking island',(3.4,43.35,6.72),(0,32.0,2.83),3.10,613,(.85,.92,1),.45)
    lamp('East / name plate',(0,32.09,4.34),(0,31.78,3.97),1.66,6.75,(1,.769,.51),.1)
    for x in (-2.56,2.56):
        lamp('East / recessed vestibule',(x,31.25,1.463),(x,32.84,-.715),1.27,32,(1,.80,.53),.18)
    for x,y in [(-26,31.41),(27,31.41),(-12,47.9),(19.25,44.82)]:
        lamp('Lot / downlight',(x,y,4.60),(x,y-3,-.68),1.01,378,(1,.845,.68),.42)
    for x in (-17,4,26):
        lamp('Burrowes / evening',(x,-8,3.03),(x,-3,-1.12),1.16,116,(1,.71,.46))
    def emission(name,power,color,blinds=False):
        mat=bpy.data.materials[name]
        t=mat.node_tree
        p=t.nodes['Principled BSDF']
        p.inputs['Emission Color'].default_value=(*color,1.)
        if blinds:
            coord=t.nodes.new('ShaderNodeTexCoord');coord.location=(-1270,-375)
            scale=t.nodes.new('ShaderNodeVectorMath');scale.location=(-1050,-354)
            scale.operation='MULTIPLY';scale.inputs[1].default_value=(.95,.25,.43)
            t.links.new(coord.outputs['Object'],scale.inputs[0])
            noise=t.nodes.new('ShaderNodeTexNoise');noise.location=(-780,-389)
            noise.inputs['Scale'].default_value=1.2
            noise.inputs['Detail'].default_value=1.84
            t.links.new(scale.outputs[0],noise.inputs[0])
            ramp=t.nodes.new('ShaderNodeValToRGB');ramp.location=(-534,-382)
            for e,k in zip(ramp.color_ramp.elements,(.24,1.20)):
                e.color=(*[x*k for x in color],1)
            t.links.new(noise.outputs[0],ramp.inputs[0])
            t.links.new(ramp.outputs[0],p.inputs['Emission Color'])
            mat.cycles.emission_sampling='NONE'
        powers.append((p.inputs['Emission Strength'],'default_value',power))
    emission('Arcade / ribbed diffuser',6.23,(1,.78,.52))
    emission('Arcade / translucent green-gray panes',.528,(1,.805,.59),True)
    emission('Arcade / blind behind the window',.384,(1,.775,.53),True)
    for i,w in enumerate([.29,.013,.027,.125,.22]):
        emission('32  |  Upper sash '+str(i),w,(1,.736,.48),True)
    return powers

def build(b):
    import seasonal_trees,winter
    sc=b.sc
    # Parking occupancy in the time lapse. Each successive frame represents
    # twelve minutes. The main walking sequence keeps the Street View layout.
    from random import Random
    rand=Random(135)
    for car in [obj for obj in sc.objects if obj.name.startswith('Reber | Campus Parking')]:
        car.hide_render=car.hide_viewport=False
        for p in ('hide_render','hide_viewport'):
            car.keyframe_insert(p,frame=1105)
        for idx,start in enumerate(START):
            arrival=rand.randint(13,26)
            departure=rand.randint(58,89)
            if car.location.y>44 and rand.random()<.46:arrival=4
            if abs(car.location.x-3.75)<.1:
                arrival,departure=14,82
            if abs(car.location.x+1.25)<.1:
                arrival,departure=17,87
            if idx==3 and abs(car.location.x-6.25)<.14:arrival=95
            if abs(car.location.x-8.75)<.14 or rand.random()<.17:
                for p in ('hide_render','hide_viewport'):
                    setattr(car,p,False)
                    car.keyframe_insert(p,frame=start)
                continue
            for f,hidden in [(start,True),(start+arrival,False),(start+max(arrival,departure),True),(start+95,True)]:
                for p in ('hide_render','hide_viewport'):
                    setattr(car,p,hidden)
                    car.keyframe_insert(p,frame=f)

    parent=b.group('06   /   Four seasons')
    snow=b.group('06A   •   Snow and slush',parent)
    winter.snow(snow,b.Batch,b.material,b.grade)
    visibility(snow.all_objects,START[-1])
    seasonal_trees.foliage(b.group('06B   •   Canopy and ground cover',parent),b.grade,list(START))
    powers=lighting(b,b.group('06C   •   Evening lighting',parent))
    sun=bpy.data.objects['Sun  •  22 April']
    sky=sc.world.node_tree
    n=sky.nodes
    skytex=next(val for val in n if val.type=='TEX_ENVIRONMENT')
    coordinates=n.new('ShaderNodeTexCoord')
    coordinates.location=(-1522,207)
    rotate=n.new('ShaderNodeVectorRotate')
    rotate.location=(-1170,228)
    rotate.rotation_type='Z_AXIS'
    sky.links.new(coordinates.outputs['Generated'],rotate.inputs['Vector'])
    sky.links.new(rotate.outputs[0],skytex.inputs['Vector'])
    # The HDR sky remains visible in glass at night, with a cooler tint.
    base=n['Background']
    tint=n.new("ShaderNodeVectorMath")
    tint.name='Time of day • sky and reflections'
    tint.operation='MULTIPLY'
    tint.location=(263,208)
    base.location=(491,198)
    n['World Output'].location=(763,177)
    old=base.inputs['Color'].links[0].from_socket
    sky.links.new(old,tint.inputs[0])
    sky.links.new(tint.outputs[0],base.inputs['Color'])
    def setval(item,field,value,f):
        setattr(item,field,value)
        item.keyframe_insert(data_path=field,frame=f)
    def light_state(f,factor,rgb):
        setval(tint.inputs[1],'default_value',rgb,f)
        for obj,path,max_power in powers:
            setval(obj,path,max_power*factor,f)
    light_state(1105,0.,(1,1,1))
    setval(rotate.inputs['Angle'],'default_value',0.,1105)
    setval(sun.data,'angle',radians(3.28),1105)
    sky_colors=[(1.01,1.01,1.01),(.89,.978,1.08),(1.08,.981,.846),(1.02,1.079,1.22)]
    camera=b.cam('13   Four seasons   /   East entrance',(10.5,48.0,1.29),(-1.2,31.54,3.04),20.2)
    sc.frame_end=1489
    for j,(name,day,zone,date) in enumerate(DAYS):
        start=START[j]
        marker=sc.timeline_markers.new(name+'  •  '+date,frame=start)
        marker.camera=camera
        for h in [8,13,17,21]:
            sc.timeline_markers.new(name+'  /  %02d:00'%h,frame=start+(h-4)*5)
        yaw0=None
        for k in range(96):
            # 04:00 to 23:00 local civil time, twelve minutes per frame.
            hour=4+k/5
            direction=solar(day,hour,zone)
            z=direction.z
            a=degrees(asin(z));f=start+k
            yaw=atan2(direction.x,-direction.y)
            if yaw0 is not None:yaw+=round((yaw0-yaw)/(2*pi))*2*pi
            yaw0=yaw
            setval(sun,'rotation_euler',(acos(z),0,yaw),f)
            setval(sun.data,'angle',radians((2.83,1.10,1.68,2.62)[j]),f)
            setval(sun.data,'energy',(3.8,5.69,4.86,3.23)[j]*max(0,z)**.34*smooth(-.2,3.2,a),f)
            setval(sun.data,'color',lerp((1,.300,.095),(1,.906,.792),smooth(-2,31,a)),f)
            ambient=lerp((.032,.053,.107),(.18,.198,.361),smooth(-10,-1,a))
            ambient=lerp(ambient,(.673,.449,.361),smooth(-3,3.5,a))
            ambient=lerp(ambient,sky_colors[j],smooth(2.4,15,a))
            setval(rotate.inputs['Angle'],'default_value',radians((0,87,176,249)[j]+.69*k),f)
            light_state(f,1-smooth(-2.1,4.6,a),ambient)
    sc['Seasons']='1106 / 1202 / 1298 / 1394 • 04:00–23:00 local time, 12 min per frame'
    sc.frame_set(1)

def dedicated_scene(sc):
    # A linked second scene gives the seasons their own playback range.
    s=sc.copy()
    s.use_fake_user=True
    s.name='Reber  |  Four seasons'
    s.sequence_editor_clear()
    s.frame_start=1106
    s.frame_end=1489
    s.render.filepath='//frames/Seasons_'
    s.camera=bpy.data.objects['13   Four seasons   /   East entrance']
    for marker in list(s.timeline_markers):
        if marker.frame<1106:s.timeline_markers.remove(marker)
    s.frame_current=1106
    sc.frame_set(1)
    return s
