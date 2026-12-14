"""Reber's rear vestibule and two computer labs, in local building coordinates.

Call furnish(collection) in Blender. Layout is an interpretation of the plan
and interior photos. All dimensions in metres. Floor levels 0 and -0.72.
"""
import math

import bpy
from mathutils import Vector

PI = math.pi
Z = Vector((0, 0, 1))


def _mat(name, rgb, rough=.48, metal=0, emission=0, grain=0, glazing=False):
    """Room finishes, using only native nodes and generated coordinates."""
    name = "Lobby | " + name
    if (mat := bpy.data.materials.get(name)):
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*rgb, 1)
    tree = mat.node_tree
    add = tree.nodes.new
    connect = tree.links.new
    p = tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = mat.diffuse_color
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emission:
        p.inputs["Emission Color"].default_value = mat.diffuse_color
        p.inputs["Emission Strength"].default_value = emission
    if glazing:
        # Straight-through transmission keeps the two labs visible in Cycles.
        clear = add("ShaderNodeBsdfTransparent")
        clear.location = (0, 560)
        clear.inputs[0].default_value = (.977, .988, .994, 1)
        fresnel = add("ShaderNodeFresnel")
        fresnel.location = (-320, 680)
        fresnel.inputs[0].default_value = 1.51
        mix = add("ShaderNodeMixShader")
        mix.location = (270, 480)
        connect(fresnel.outputs[0], mix.inputs[0])
        connect(clear.outputs[0], mix.inputs[1])
        connect(p.outputs[0], mix.inputs[2])
        out = tree.nodes.get("Material Output")
        out.location = (500, 480)
        connect(mix.outputs[0], out.inputs[0])
        mat.diffuse_color = (*rgb, .17)
        mat.surface_render_method = 'BLENDED'
    elif grain:
        uv = add("ShaderNodeTexCoord")
        uv.location = (-1060, 350)
        tex = add("ShaderNodeTexNoise")
        tex.location = (-830, 350)
        tex.inputs["Scale"].default_value = grain
        tex.inputs["Detail"].default_value = 2
        connect(uv.outputs["Object"], tex.inputs[0])
        ramp = add("ShaderNodeValToRGB")
        ramp.location = (-595, 340)
        for stop, pos, fac in zip(ramp.color_ramp.elements, (.28, .72), (.6, 1.4)):
            stop.position = pos
            stop.color = (*(c * fac for c in rgb), 1)
        connect(tex.outputs[0], ramp.inputs[0])
        connect(ramp.outputs[0], p.inputs["Base Color"])
        bump = add("ShaderNodeBump")
        bump.location = (-550, 0)
        bump.inputs["Distance"].default_value = .0017
        bump.inputs["Strength"].default_value = .21
        connect(tex.outputs[0], bump.inputs["Height"])
        connect(bump.outputs[0], p.inputs["Normal"])
    return mat


class _Parts:
    """Batch static parts in one editable mesh per assembly."""
    def __init__(self, collection):
        self.collection = collection
        self.reset()

    def reset(self):
        self.v, self.f, self.slots, self.mi, self.sm = [], [], {}, [], []

    def face(self, indices, material, smooth=False):
        self.f.append(indices)
        self.mi.append(self.slots.setdefault(material, len(self.slots)))
        self.sm.append(smooth)

    def panel(self, corners, mat):
        i = len(self.v)
        self.v.extend(corners)
        self.face(tuple(range(i, len(self.v))), mat)

    def box(self, point, size, mat, yaw=0):
        x, y, z = (s / 2 for s in size)
        i = len(self.v)
        u = Vector((math.cos(yaw), math.sin(yaw), 0)) * x
        v = Vector((-math.sin(yaw), math.cos(yaw), 0)) * y
        for h in (-z, z):
            p = Vector(point) + Z * h
            self.v.extend((p-u-v, p+u-v, p+u+v, p-u+v))
        self.face((i+3, i+2, i+1, i), mat)
        self.face((i+4, i+5, i+6, i+7), mat)
        for j in range(4):
            a, b = i+j, i+(j+1) % 4
            self.face((a, b, b+4, a+4), mat)

    def tube(self, start, end, radius, material, n=10):
        p, q = Vector(start), Vector(end)
        t = (q-p).normalized()
        a = t.orthogonal().normalized()
        b = t.cross(a)
        i = len(self.v)
        for origin in (p, q):
            for j in range(n):
                r = j * math.tau / n
                self.v.append(origin + radius * (a * math.cos(r) + b * math.sin(r)))
        self.face(tuple(i + n-1 - j for j in range(n)), material)
        self.face(tuple(i + n + j for j in range(n)), material)
        for j in range(n):
            x, y = i + j, i + (j + 1) % n
            self.face((x, y, y+n, x+n), material, True)

    def finish(self, name):
        mesh = bpy.data.meshes.new("Reber | " + name)
        mesh.from_pydata(self.v, [], self.f)
        for mat in self.slots:
            mesh.materials.append(mat)
        mesh.polygons.foreach_set("material_index", self.mi)
        mesh.polygons.foreach_set("use_smooth", self.sm)
        mesh.update()
        self.reset()
        return mesh

    def place(self, mesh, point=(0, 0, 0), yaw=0):
        obj = bpy.data.objects.new(mesh.name, mesh)
        obj.location = point
        obj.rotation_euler.z = yaw
        self.collection.objects.link(obj)
        return obj

    def save(self, name):
        return self.place(self.finish(name))

    def label(self, text, point, yaw, size, mat, italic=0):
        data = bpy.data.curves.new("Lobby | " + text, 'FONT')
        data.align_x = data.align_y = 'CENTER'
        data.body = text
        data.size = size
        data.extrude = .0006
        data.offset = .015 * size
        data.shear = italic
        data.materials.append(mat)
        obj = bpy.data.objects.new(data.name, data)
        obj.location = point
        obj.rotation_euler = (PI/2, 0, yaw)
        self.collection.objects.link(obj)

    def light(self, x, y, power):
        data = bpy.data.lights.new('Reber | Ceiling bounce', 'AREA')
        data.energy = power
        data.color = (1, .93, .84)
        data.shape = 'DISK'
        data.size = 2.7
        obj = bpy.data.objects.new(data.name, data)
        obj.location = (x, y, 3.28)
        self.collection.objects.link(obj)


def _displays():
    """Packed raster screens. A student report, two simulations and idle desktops."""
    import numpy as np
    from commons import _work_surface
    out = []
    for k,title in enumerate(('Numerical model','Report','Shaft drawing','Blue Ridge','Evening')):
        mat = _mat('LCD • '+title,(.04,.1,.24),.28)
        out.append(mat)
        nt = mat.node_tree
        if any(n.type == 'TEX_IMAGE' for n in nt.nodes):
            continue
        if k < 2:
            _work_surface(mat,k)
            continue
        w,h = 768,432
        v,u = np.mgrid[0:h,0:w]
        pixels=np.ones((h,w,4),dtype=np.float32)
        p=pixels[:,:,:3]
        rand=np.random.default_rng(386+k)
        def rect(x,y,a,b,col):
            p[y:y+b,x:x+a]=col
        if k==2:
            # Orthographic CAD viewport with shaded, chamfered journal and collars.
            p[:]=(.72,.78,.84)
            p[88::18]=(.70,.76,.82)
            p[:,174::18]=(.70,.76,.82)
            rect(0,0,w,62,(.92,.93,.95))
            rect(0,0,w,15,(.17,.25,.34))
            rect(0,63,154,360,(.87,.89,.91))
            for x in range(4,750,25):
                rect(x,31,15,15,rand.uniform(.22,.77,3))
                rect(x,50,18,2,(.37,.4,.41))
            for y in range(85,325,15):
                x=int(rand.integers(1,5))*7
                rect(x,y,6,7,(.34,.61,.75))
                rect(x+12,y+2,int(rand.integers(40,95)),3,(.39,.41,.44))
            for start,end,r in ((-200,-115,40),(-115,-104,64),(-104,-64,70),
                                (-64,-12,94),(-12,62,70),(62,79,85),(79,110,49),(110,197,37)):
                for d in range(start,end+1,2):
                    x,y=461+d,222+int(d*.33)
                    vv,uu=np.mgrid[-r:r+1,-int(r*.6):int(r*.6)+1]
                    mask=(uu/.58)**2+vv**2<=r*r
                    light=1.15+np.cos(vv/r*3+1.48)*.52
                    if d<start+3 or d>=end-1:
                        light=light*.54
                    p[vv[mask]+y,uu[mask]+x]=light[mask,None]*np.array([.44,.49,.53])
        else:
            # Desktop wallpaper with several receding mountain ridges.
            top,base=((.079,.21,.45),(.84,.90,.96)) if k==3 else ((.04,.09,.29),(.94,.67,.49))
            p[:]=np.array(top)+(np.array(base)-top)*(v[:,:,None]/305)
            for i in range(6):
                ridge=185+i*38+39*np.sin(u[0]/116+i*2.1+k)
                for n in (13,35,84,204):
                    ridge+=np.interp(u[0],np.linspace(0,w,n),rand.normal(0,38/(n**.46),n))
                p[v>ridge[None,:]]=np.array([.35,.51,.69])*(1-i*.151)
            for j in range(7):
                rect(14,15+j*48,16,16,(.55,.78,.9) if j%3 else (.96,.78,.32))
                rect(7,36+j*48,30,2,(.78,.86,.91))
        rect(0,413,w,19,(.093,.104,.119))
        for x in range(15,210,23):
            rect(x,418,10,10,rand.uniform(.3,.95,3))
        rect(711,419,37,3,(.79,.84,.87))
        im=bpy.data.images.new('Engineering • '+title,width=w,height=h,alpha=False)
        im.pixels.foreach_set(pixels[::-1].copy().ravel())
        im.update()
        im.pack()
        tex=nt.nodes.new('ShaderNodeTexImage')
        tex.image=im
        tex.location=(-350,260)
        bs=nt.nodes.get('Principled BSDF')
        for channel in ('Base Color','Emission Color'):
            nt.links.new(tex.outputs['Color'],bs.inputs[channel])
        bs.inputs['Emission Strength'].default_value=.78
    out.append(_mat('Sleeping LCD',(.008,.012,.018),.19,.12))
    return out


def furnish(collection):
    m = _Parts(collection)
    box, tube = m.box, m.tube
    paint = _mat("Plaster", (.77, .76, .717), .72)
    blue = _mat("Robin's egg", (.116, .432, .613), .65)
    navy = _mat("Indigo", (.009, .022, .089), .39)
    stone = _mat("Baseboard", (.23, .235, .244))
    frame = _mat("Clear anodized aluminum", (.73, .753, .757), .31, .42)
    inox = _mat("Brushed steel", (.66, .7, .72), .22, .84)
    glass = _mat("Clear glazing", (.69, .79, .86), .095, .77, glazing=True)
    edge = _mat("Polished glass edges", (.12, .38, .38), .12, .5)
    matting = _mat("Entry mat", (.025, .037, .052), .85, grain=185)
    carpet = _mat("Slate loop pile", (.087, .094, .109), .91, grain=197)
    lab_floor = [_mat(f"Flax {i+1}", (.375*k, .325*k, .262*k), .85, grain=155)
                 for i, k in enumerate((.84, 1, .94, 1.11))]
    # Anisotropic variations in the mill weave, aligned with the plank length.
    for tile in lab_floor:
        nt=tile.node_tree
        noise=next(n for n in nt.nodes if n.type=='TEX_NOISE')
        uv=next(n for n in nt.nodes if n.type=='TEX_COORD')
        warp=nt.nodes.new("ShaderNodeVectorMath")
        warp.operation='MULTIPLY'
        warp.location=(-1050,40)
        warp.inputs[1].default_value=(.038,1,.095)
        nt.links.new(uv.outputs['Object'],warp.inputs[0])
        nt.links.new(warp.outputs[0],noise.inputs[0])
    white = _mat("Vinyl labels", (.96, .98, 1), emission=.44)
    red = _mat("Exit lettering", (.88, .027, .012), emission=2)
    led = _mat("Linear luminaire", (1, .95, .88), emission=6)
    black = _mat("Powder coating", (.014, .017, .022), .37, .27)
    tint = _mat("Milk glass",(.792,.881,.976),.45,emission=1.52)
    milk = _mat("Window enamel",(.85,.817,.701),.38,.18)
    dark = _mat("Plastic casing",(.024,.027,.036),.38)
    enamel = _mat("Printer shell",(.698,.69,.655),.41)
    recycle = _mat("Blue recycling bins",(.024,.058,.255),.43)
    # The floor and the steps stop just inside the exterior wall.
    front, rear, foot, head = 22.25, 30.6, 26.80, 25.72
    split, left_front, left_rear = 5.23, -2.72, -5.02
    slope = (left_rear - left_front)/(rear - front)
    def left(y):
        return left_front + (y - front) * slope

    # Raised lab floors have a solid edge beside the lower landing.
    for a, b, lab in ((-11.84, left_front, 1), (split, 11.56, 2)):
        def edge_pair(y):
            return (a, left(y)) if lab == 1 else (a, b)
        # Staggered 10-by-40 inch carpet planks; taper the last tile into the rake.
        for i in range(33):
            y1 = front + (rear-front) * i / 33
            y2 = front + (rear-front) * (i+1) / 33
            x1, x2 = edge_pair(y1)
            x3, x4 = edge_pair(y2)
            mid = x1 + (1.016, .315, .688)[i%3]
            xlo=x1
            j=0
            while True:
                last=mid>min(x2,x4)-.112
                hi1,hi2=(x2,x4) if last else (mid,mid)
                mat=lab_floor[(i*i+2*i+j*j+3*j+i*j+i//4)%4]
                m.panel([(xlo,y1,0),(hi1,y1,0),(hi2,y2,0),(xlo,y2,0)],mat)
                if last:break
                xlo=mid
                mid+=1.016
                j+=1
        x1,x2 = edge_pair(front)
        x3,x4 = edge_pair(rear)
        xl,xr = (x2,x4) if lab == 1 else (x1,x3)
        m.panel([(xl,front,-.85),(xr,rear,-.85),(xr,rear,0),(xl,front,0)], stone)
        # Colour accent on the wall just inside the glass entry.
        box(((a+b)/2,22.411,1.76),(b-a,.03,3.52),blue)
        box(((a+b)/2,22.438,.055),(b-a,.03,.11),stone)
        # Low outlets, brushed covers and a light switch on the blue return.
        direction=-1 if lab==1 else 1
        entrance=b if lab==1 else a
        for j in range(3):
            xx=entrance+direction*(.917+j*2.287)
            box((xx,22.438,.342),(.116,.016,.114),paint)
            for offset in (-.026,.026):
                for z in (.322,.362):
                    for delta in (-.006,.006):
                        box((xx+offset+delta,22.447,z),(.0028,.002,.009),black)
            if not j:
                box((xx,22.439,1.238),(.077,.018,.12),paint)
                box((xx,22.452,1.238),(.035,.009,.063),milk)
        # Line the three-pane recesses behind the two outer brick arches.
        mid = -7.68 if lab==1 else 7.68
        for lo,hi in ((x3,mid-1.45),(mid+1.45,x4)):
            box(((lo+hi)/2,30.58,1.76),(hi-lo,.04,3.52),paint)
        box((mid,30.58,.251),(2.90,.04,.502),paint)
        box((mid,30.58,3.24),(2.90,.04,.56),paint)
        box((mid,30.677,.512),(3.04,.39,.034),frame)
        box((mid,30.68,2.966),(2.90,.27,.09),paint)
        # The outer panes read as translucent from inside the computer studios.
        for j in range(4):
            xx=mid+(j-1.5)*.95
            box((xx,30.697,1.71),(.076,.15,2.37),milk)
        for z in (.548,1.445,2.872):
            box((mid,30.688,z),(2.89,.14,.072),milk)
        box((mid,30.724,1.707),(2.858,.012,2.324),tint)
        for j in range(1,8):
            box((mid,30.712,.56+j*.286),(2.80,.012,.018),frame)
        for j in range(3):
            x=mid+(j-1)*.95
            box((x,30.584,2.864),(.94,.079,.077),frame)
            n=(8,13,11)[j if lab==1 else 2-j]
            for k in range(n):
                box((x,30.589,2.807-k*.024),(.94,.044,.004),paint)
            for side in (-.27,.27):
                tube((x+side,30.566,2.834),(x+side,30.566,2.819-n*.024),.002,stone,5)
            box((x,30.589,2.820-n*.024),(.94,.048,.022),frame)
        for j in range(15):
            gy=22.55+.551*j
            end=left(gy) if lab==1 else b
            box(((a+end)/2,gy,3.507),(end-a,.014,.018),frame)
        for j in range(int((b-a)/.61)):
            xx=a+.31+j*.61
            lo=front
            hi=rear if lab==2 or xx<left_rear else front+(xx-left_front)/slope
            box((xx,(lo+hi)/2,3.505),(.013,hi-lo,.018),frame)

        box(((x3+x4)/2,30.547,.055),(x4-x3,.026,.11),stone)
        x = a+.017 if lab==1 else b-.017
        box((x,26.425,1.76),(.034,8.35,3.52),paint)
        box((x + (.023 if lab==1 else -.023),26.425,.055),(.032,8.35,.11),stone)
        # A floor-standing copier, round refuse can and blue recycling bin at
        # the far end of the entry aisle in each ribbon-cutting photograph.
        facing=1 if lab==1 else -1
        px=a+.43 if lab==1 else b-.43
        py=23.30
        def device(dx,dy,z,w,d,h,mat):
            box((px+facing*dx,py+dy,z),(w,d,h),mat)
        device(0,0,.068,.575,.576,.098,dark)
        device(0,0,.453,.622,.603,.726,enamel)
        for j in range(4):
            z=.203+j*.114
            device(.319,0,z,.019,.527,.108,dark)
            device(.330,0,z+.032,.007,.291,.015,stone)
        device(.317,0,.673,.014,.492,.109,black)
        device(-.032,0,.801,.539,.645,.076,dark)
        device(.051,0,.852,.534,.583,.05,enamel)
        device(.081,-.094,.886,.428,.327,.022,dark)
        device(.287,.17,.827,.164,.194,.036,dark)
        device(.305,.161,.846,.091,.122,.007,blue)
        for side in (-1,1):
            for r in (-1,1):
                tube((px+.237*side,py+.234*r,0),(px+.237*side,py+.234*r,.053),.031,black,9)
        for side,mat in ((-1,recycle),(1,stone)):
            xx,yy=px+.05*facing,py+side*.548
            tube((xx,yy,0),(xx,yy,.596),.173,mat,24)
            tube((xx,yy,.56),(xx,yy,.604),.189,black if side==1 else recycle,24)
            tube((xx,yy,.601),(xx,yy,.606),.158,black,24)
    m.save("Computer labs • carpet tile and finishes")
    # Shared corridor opening is kept clear on the south side.
    for a,b in ((-11.84,-1.18),(1.18,11.56)):
        box(((a+b)/2,22.325,1.76),(b-a,.15,3.52),paint)
        box(((a+b)/2,22.401,.051),(b-a,.021,.102),stone)
    for a,b in ((left_rear,-3.56),(-1.56,1.56),(3.56,split)):
        box(((a+b)/2,30.57,1.4),(b-a,.06,4.24),paint)
        box(((a+b)/2,30.533,-.664),(b-a,.025,.112),stone)
    for x in (-2.56,2.56):
        box((x,30.57,2.6),(2,.06,1.84),paint)
        box((x,30.475,1.946),(.407,.135,.225),stone)
        box((x,30.4,1.946),(.394,.018,.212),white)
        m.label("EXIT",(x,30.386,1.946),0,.145,red)
        box((x,29.68,-.713),(2.13,1.69,.014),matting)
        for i in range(37):
            box((x,28.868+i*.045,-.704),(2.10,.007,.004),carpet)
    m.save("Lobby • wall lining, exit signs and mats")

    def landing(y0,y1,z):
        xa,xb = left(y0),left(y1)
        m.panel([(xa,y0,z),(split,y0,z),(split,y1,z),(xb,y1,z)],carpet)
        m.panel([(xb,y1,-.85),(xb,y1,z),(split,y1,z),(split,y1,-.85)],carpet)
    landing(front,head,0)
    for i in range(3):
        y = head+.36*i
        landing(y,y+.36,-.18*(i+1))
    for i in range(4):
        y = head+.36*i
        a = left(y)
        box(((a+split)/2,y-.023,-.18*i-.006),(split-a-.018,.052,.018),frame)
        box(((a+split)/2,y-.058,-.18*i+.002),(split-a-.05,.023,.004),matting)
    landing(foot,rear,-.72)
    m.save("Lobby • four risers and landings")

    # Guard rails use independent glass infill and brushed steel standoffs.
    stations = [(25.05,0),(25.63,0),(26.89,-.72),(27.47,-.72)]
    for x in (-3.09,0,4.44):
        for y,z in stations:
            tube((x,y,z),(x,y,z+.909),.042,inox,16)
            tube((x,y,z+.889),(x,y,z+1.015),.018,inox,12)
            tube((x,y,z),(x,y,z+.033),.086,inox,16)
            for zz in (.20,.72):
                tube((x-.072,y,z+zz),(x+.072,y,z+zz),.019,inox)
        for (a,u),(b,v) in zip(stations,stations[1:]):
            tube((x,a,u+1.015),(x,b,v+1.015),.033,inox,16)
            tube((x,a,u+.80),(x,b,v+.80),.019,inox,12)
            dx = .056 if x > 1 else -.056
            pts = [(x+dx,a,u+.106),(x+dx,b,v+.106),(x+dx,b,v+.88),(x+dx,a,u+.88)]
            m.panel(pts,glass)
            tube(pts[2],pts[3],.005,edge,6)
    m.save("Lobby • stainless rails and glass")
    # Donor plaque and recessed return grille between the two exit doors.
    def plaque(y, w, h, depth, mat):
        contour = []
        for sign_x,sign_z,offset in ((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)):
            for step in range(7):
                a = PI/2 * (offset + step/6)
                x = sign_x*(w/2-.112) + .112 * math.cos(a)
                z = sign_z*(h/2-.112) + .112 * math.sin(a)
                contour.append(Vector((x,y,.845+z)))
        back = [p+Vector((0,depth,0)) for p in contour]
        m.panel(contour,mat)
        m.panel(list(reversed(back)),mat)
        for i,p in enumerate(contour):
            m.panel([p,contour[i-1],back[i-1],back[i]],mat)
    plaque(30.47,2.26,1.084,.072,navy)
    plaque(30.446,2.24,1.066,.025,paint)
    m.label("FirstEnergy",(0,30.442,1.019),0,.403,black,.24)
    m.label("F o u n d a t i o n",(-.062,30.442,.596),0,.215,black,.22)
    for i in range(34):
        def stripe(n):
            t = n/34
            return -1+1.92*t,30.439,.789+.041*math.sin(t*PI)
        tube(stripe(i),stripe(i+1),.016,navy,6)
    box((0,30.515,-.245),(1.91,.06,.45),frame)
    box((0,30.479,-.245),(1.69,.02,.32),black)
    for i in range(15):
        box((0,30.463,-.39+i*.021),(1.688,.024,.008),stone)
    box((.43,30.47,1.77),(.144,.129,.182),red)
    box((.43,30.4,1.78),(.095,.021,.109),white)
    m.save("Lobby • plaque and grille")

    # Glazed partitions are laid out in local coordinates along the wall.
    for lab,x0,y0,x1,y1 in ((1,left(22.425),22.425,left_rear,rear),
                             (2,split,rear,split,22.425)):
        angle = math.atan2(y1-y0,x1-x0)
        tangent = Vector((math.cos(angle),math.sin(angle),0))
        normal = tangent.cross(Z)
        span = math.hypot(x1-x0,y1-y0)
        def pt(s,d,h):
            return Vector((x0,y0,h)) + s*tangent + d*normal
        def bar(s,d,h,w,t,b,mat=frame):
            box(pt(s,d,h),(w,t,b),mat,angle)
        width = span/7
        door = 0 if lab == 1 else 6
        for i in range(8):
            bar(i*width,0,1.76,.057,.092,3.52)
            for side in (-1,1):
                bar(i*width+side*.032,0,1.76,.009,.077,3.52,black)
        for i in range(7):
            s = (i+.5)*width
            w = width-.072
            bar(s,0,2.398,w,.099,.068)
            bar(s,0,3.485,w,.099,.069)
            def pane(zlo,zhi):
                m.panel([pt(s-w/2,0,zlo),pt(s+w/2,0,zlo),
                         pt(s+w/2,0,zhi),pt(s-w/2,0,zhi)],glass)
            pane(2.424,3.46)
            if i != door:
                pane(.403,2.375)
                bar(s,0,.221,w,.036,.361,stone)
                bar(s,0,.39,w,.084,.042)
                bar(s,0,.047,w,.099,.094)
            else:
                side = 1 if lab == 1 else -1
                pane(.143,2.33)
                for j in (-1,1):
                    bar(s+(w/2-.042)*j,0,1.18,.078,.062,2.35)
                for z,h in ((.086,.159),(1.02,.154),(2.302,.117)):
                    bar(s,0,z,w-.161,.061,h)
                bar(s-side*.282,.066,2.265,.37,.082,.075,inox)
                tube(pt(s-side*.29,.095,2.29),pt(s,.043,2.38),.012,inox)
                h = s+side*(w/2-.113)
                for sign in (-1,1):
                    tube(pt(h,0,1),pt(h,sign*.103,1),.019,inox)
                    tube(pt(h,sign*.103,1),pt(h-side*.19,sign*.103,1),.014,inox)
                bar(s,.033,1.03,w-.12,.008,.098,frame)
        bar(span/2,0,-.35,span,.101,.70,stone)
        bar(span/2,.052,.013,span,.014,.028,inox)
        # Numberplate at eye height and a second, clear acrylic dedication panel.
        room = '120' if lab==1 else '119'
        field = 'NUCLEAR ENGINEERING' if lab==1 else 'MECHANICAL ENGINEERING'
        sign=width*(1 if lab==1 else 6)+(.257 if lab==1 else -.257)
        bar(sign,.013,1.562,.347,.024,.137,stone)
        for side in (-1,1):
            bar(sign,.021,1.562+side*.069,.354,.037,.008,frame)
            bar(sign+side*.167,.023,1.562,.014,.024,.132,frame)
        m.label(room,pt(sign-.096,.026,1.580),angle,.058,paint)
        # Raised position and number symbols in the same sequence as the numerals.
        for j,cell in enumerate(([3,4,5,6],[1],[1,2],[2,4,5]) if lab==1
                                else ([3,4,5,6],[1],[1],[2,4])):
            for dot in cell:
                u=sign-.127+.014*j+.005*((dot-1)//3)
                z=1.536-.005*((dot-1)%3)
                tube(pt(u,.025,z),pt(u,.027,z),.0018,black,7)
        sign+=.036 if lab==1 else -.036
        bar(sign,.044,.683,.391,.008,.391,glass)
        for side in (-1,1):
            bar(sign+side*.195,.044,.683,.0013,.009,.392,frame)
            bar(sign,.044,.683+side*.195,.392,.009,.0013,frame)
            for up in (-1,1):
                u,z=sign+side*.163,.683+up*.163
                tube(pt(u,.001,z),pt(u,.051,z),.011,inox,12)
                tube(pt(u,.049,z),pt(u,.063,z),.014,frame,16)
        for line,z,h in ((field,.726,.022),('ALUMNI SOCIETY',.696,.024),
                         ('COMPUTER STUDIO',.660,.016)):
            m.label(line,pt(sign,.049,z),angle,h,black)
        m.label('Penn State',pt(sign-.081,.049,.611),angle,.014,black)
        m.label('College of Engineering',pt(sign-.081,.049,.598),angle,.009,black)
        bar(sign,.049,.605,.0009,.001,.027,black)
        m.label('MECHANICAL AND',pt(sign+.084,.049,.611),angle,.010,black)
        m.label('NUCLEAR ENGINEERING',pt(sign+.084,.049,.598),angle,.010,black)
        m.save(f"Studio {room} • storefront, plaque and door")

    # Each workstation and chair is shared between instances.
    screens = _displays()
    ice = _mat("Power LED",(.23,.63,.98),emission=2.5)
    keys = _mat("Key caps",(.045,.051,.058),.51)
    shell = _mat("Monitor housing",(.022,.025,.029),.4)
    pad = _mat("Wrist rest",(.043,.05,.061),.76,grain=209)
    surface = _mat("Pearl melamine",(.74,.728,.665),.39,grain=121)
    divider = _mat("Deep teal baffle",(.015,.112,.123),.73,grain=187)
    for cx in (-10.09,10.11):
        tube((cx,30.56,2.49),(cx,30.491,2.49),.19,black,32)
        tube((cx,30.494,2.49),(cx,30.482,2.49),.172,paint,32)
        def hand(a,r):
            return cx+r*math.sin(a),30.478,2.49+r*math.cos(a)
        for j in range(12):
            tube(hand(j*PI/6,.14),hand(j*PI/6,.157),.004,black,6)
        tube(hand(0,0),hand(-.93,.09),.008,black,8)
        tube(hand(0,0),hand(1.05,.14),.005,black,8)
    m.save("Lab clocks")

    # Shared linked meshes keep the banks editable even at keyboard detail.
    pitch = .889  # 35-inch bays keep the towers on the desktop
    box((0,0,.743),(pitch-.003,.758,.035),surface)
    box((0,-.379,.741),(pitch-.003,.005,.033),frame)
    box((0,.017,.712),(pitch-.046,.677,.026),frame)
    box((0,.316,.542),(pitch-.044,.031,.313),divider)
    box((0,.239,.611),(pitch-.1,.145,.027),black)
    box((0,.174,.632),(pitch-.1,.022,.054),keys)
    for x in (-.394,.394):
        for y in (-.328,.328):
            box((x,y,.369),(.048,.048,.700),frame)
            tube((x,y,0),(x,y,.023),.023,black)
        box((x,0,.693),(.046,.675,.058),frame)
    # Half-height privacy screens with edge extrusion and cable trough.
    box((0,.357,.944),(pitch-.007,.023,.367),divider)
    box((0,.357,1.128),(pitch-.006,.023,.008),stone)
    for x in (-.426,.426):
        box((x,.348,.943),(.018,.042,.368),divider)
    tube((.218,.212,.759),(.218,.212,.764),.038,keys,18)
    tube((.218,.212,.763),(.218,.212,.765),.028,black,18)

    # Thin display pedestal and small-form-factor PC at the side, as in the photo.
    box((-.074,.182,.767),(.254,.191,.013),black)
    box((-.074,.194,.942),(.059,.052,.343),shell)
    box((-.074,.223,.933),(.043,.008,.26),keys)
    box((.351,.133,.936),(.141,.348,.351),shell)
    box((.351,-.044,.936),(.14,.009,.344),black)
    for i in range(17):
        box((.351,-.049,.788+.012*i),(.121,.003,.006),keys)
    box((.351,-.050,1.075),(.122,.005,.014),keys)
    tube((.308,-.048,1.021),(.308,-.053,1.021),.009,ice,10)
    for x in (.399,.384,.369):
        box((x,-.049,1.017),(.008,.006,.019),stone)
    box((.365,-.051,.858),(.062,.003,.017),paint)
    for i in range(12):
        box((.339+.0045*i,-.053,.858),(.0015+i%3*.0005,.001,.011),black)

    # Full-size wired keyboard, including arrows and number pad.
    box((-.084,-.197,.768),(.467,.171,.016),black)
    box((-.084,-.279,.776),(.451,.012,.006),keys)
    for row in range(6):
        for j in range(22):
            if j in (14,18) or (row==0 and 3<=j<=8):continue
            if j in (15,17) and row in (1,2):continue
            x = -.300+j*.02035
            y = -.255+row*.023+(row==5)*.009
            box((x,y,.779),(.0181,.019,.007),keys)
            if row and (j+row)%3:
                box((x-.003,y+.002,.7827),(.004,.001,.0005),frame)
    box((-.188,-.255,.779),(.117,.019,.007),keys)
    box((.247,-.191,.762),(.194,.213,.003),pad)
    # Oval mouse body and notched scroll wheel.
    for k in range(4):
        start=len(m.v)
        tube((.235,-.188,.763+k*.008),(.235,-.188,.772+k*.008),.034-.002*k**1.5,black,14)
        for p in m.v[start:]: p.y=-.188+(p.y+.188)*1.55
    box((.235,-.167,.797),(.006,.019,.004),keys)
    for line in (
            ((.235,-.144,.775),(.259,-.103,.767),(.264,-.057,.764),(.232,.022,.764),(.235,.114,.764),(.218,.212,.764)),
            ((-.084,-.111,.77),(-.093,-.068,.765),(.042,-.019,.764),(.119,.049,.764),(.172,.16,.764),(.218,.212,.764)),
            ((.347,.294,.86),(.323,.318,.795),(.275,.285,.771),(.218,.212,.764)),
            ((-.065,.175,1.024),(-.078,.229,.887),(-.021,.257,.806),(.105,.253,.773),(.218,.212,.764))):
        for i in range(len(line)-1):
            tube(line[i],line[i+1],.0024,black,5)
    desk=m.finish("Lab desk • PC and accessories")
    # The 27-inch measurement refers to the LCD diagonal, excluding the bezel.
    inch=.0254
    unit=27*inch/math.hypot(16,9)
    w,h=16*unit,9*unit
    box((0,0,0),(w+.027,.039,h+.038),black)
    box((0,.021,0),(.553,.018,.316),shell)
    box((0,.036,0),(.188,.036,.151),keys)
    box((0,-.020,-h/2-.006),(w+.025,.004,.023),shell)
    for i in range(28):
        box((-.211+.0155*i,.030,.119),(.007,.003,.046),black)
    box((.285,-.022,-h/2-.008),(.009,.002,.003),ice)
    monitor=m.finish("Lab • LCD 27 inch")
    states=[]
    for k,mat in enumerate(screens):
        m.panel([(u*w/2,-.0201,v*h/2+.006) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]],mat)
        mesh=m.finish("Lab • "+mat.name)
        uv=mesh.uv_layers.new(name='Display')
        for i,a in enumerate(((0,0),(1,0),(1,1),(0,1))):
            uv.data[i].uv=a
        states.append(mesh)

    seat = _mat("Graphite upholstery",(.035,.039,.043),.77,grain=57)
    # Splayed steel tube legs with four double-wheel swivel casters.
    for sign in (-1,1):
        x=.188*sign
        tube((x,-.153,.418),(x,.156,.418),.014,inox,10)
        for end in (-1,1):
            u,v=sign*.223,end*.245
            tube((x,.153*end,.418),(u,v,.077),.014,frame,10)
            tube((u,v,.052),(u,v,.093),.018,black,9)
            tube((u-.027,v+.009,.035),(u+.027,v+.009,.035),.035,black,12)
            tube((u-.028,v+.009,.035),(u+.028,v+.009,.035),.014,keys,10)
    # Round the upholstered seat and slope the top of the mesh back.
    rings=[]
    for z,scale in ((.415,.91),(.428,1),(.465,1),(.482,.94),(.488,.83)):
        ring=[]
        for i in range(24):
            a=math.tau*i/24
            def sq(t):return math.copysign(abs(t)**.48,t)
            ring.append((.235*scale*sq(math.cos(a)),.223*scale*sq(math.sin(a)),z))
        rings.append(ring)
    m.panel(rings[0][::-1],seat)
    m.panel(rings[-1],seat)
    for r,s in zip(rings,rings[1:]):
        for i in range(24):
            m.panel([r[i-1],r[i],s[i],s[i-1]],seat)
    for side in (-1,1):
        x=.228*side
        tube((x,-.145,.432),(x,-.243,.892),.014,black)
        tube((x,-.219,.781),(x,-.250,.896),.016,black,10)
    for i in range(12):
        def back(j,z):
            a=j/12-.5
            return .456*a,-.23-(z-.542)*.19+.194*a*a,z-.075*a*a
        m.panel([back(i,.536),back(i+1,.536),back(i+1,.916),back(i,.916)],seat)
        for z in (.534,.918):
            tube(back(i,z),back(i+1,z),.012,black,7)
    chair=m.finish("Lab chair • swivel")
    serial=0
    def station(room,side,index,x,y,yaw,state):
        nonlocal serial
        serial+=1
        def pt(u,v,h):
            return (x+u*math.cos(yaw)-v*math.sin(yaw),y+u*math.sin(yaw)+v*math.cos(yaw),h)
        obj=m.place(desk,(x,y,0),yaw)
        obj['lab_workstation']=serial
        obj['room']=room
        obj['run']=side
        obj['station_number']=index+1
        obj['station_width_m']=pitch
        obj.name=f'{room} | {side} | desk {index+1:02d}'
        pos=pt(-.074,.138,1.118+.025*math.sin(serial*1.473))
        swivel=yaw+.074*math.cos(serial*1.16)
        for part in (monitor,states[state]):
            screen=m.place(part,pos,swivel)
            screen.rotation_euler.x=-.058
            if part!=monitor:screen["lcd_diagonal_in"]=27.0
        distance=.632+.082*math.sin(serial*2.19)
        m.place(chair,pt(-.058+.031*math.cos(serial),-distance,0),yaw+.207*math.sin(serial*1.62))

    # Preserve the documented overall count. The long shared bench and the
    # separate wall run leave an uninterrupted aisle along the blue wall.
    # The exact split and desk pitch are estimates, not measurements.
    for room,centre,wall,near,far,perimeter in (
            (120,-7.526,-11.379,(5,2,5,0,5,3),(5,0,5,5,4,5),(5,3,1,5)),
            (119, 7.849, 11.099,(0,5,1,5,5,4),(3,5,5,2,5,5),(1,5,5,0))):
        toward=1 if room==120 else -1
        for side,sign,states_in_row in [('Glass',toward,near),('Inner',-toward,far)]:
            for i,state in enumerate(states_in_row):
                station(room,side,i,centre+sign*.384,24.448+i*pitch,sign*PI/2,state)
        for i,state in enumerate(perimeter):
            station(room,'Wall',i,wall,25.169+i*pitch,toward*PI/2,state)
    assert serial == 32

    # Crossed suspended linear fittings in each lab and paired bars in the lobby.
    for x in (-7.91,8.394):
        # Broad diffuse strip at the translucent panes.
        m.light(x,29.95,144)
        for y in (24.44,28.58):
            for a in (-.57,.57):
                z = 3.421+.044*a
                box((x,y,z),(4.71,.092,.045),frame,a)
                box((x,y,z-.026),(4.686,.082,.009),led,a)
                for k in (-1,1):
                    p = (x+1.78*k*math.cos(a), y+1.78*k*math.sin(a))
                    tube((*p,z),(*p,3.518),.0055,inox,5)
            m.light(x,y,211)
    for x in (-1.664,2.452):
        for y in (24.692,28.694):
            box((x,y,3.482),(.339,1.786,.068),frame)
            box((x,y,3.443),(.289,1.736,.014),led)
            m.light(x,y,139)
    m.save("Rear lobby and labs • ceiling luminaires")
