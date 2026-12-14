"""Editable furnishings for the Gursahaney Family E-Knowledge Commons.

Coordinates follow the local Reber frame. All dimensions are in metres.
The room shell, west windows and connecting hall belong to the parent model.
"""
import random
from contextlib import contextmanager

import bpy
import numpy as np
from mathutils import Vector
from math import pi, sin, cos, atan2, hypot

TAU = 2*pi


def srgb(h):
    return tuple((int(h[i:i+2], 16)/255)**2.2 for i in (0, 2, 4)) + (1,)


def _work_surface(material,kind):
    """Self-contained printed sheets and screen pixels for the close table."""
    rnd = random.Random(314+kind)
    w,h = (640,840) if kind==2 else (960,570)
    pixels = np.ones((h,w,4),dtype=np.float32)
    def block(x,y,dx,dy,c):
        x,y,dx,dy=map(int,(x,y,dx,dy))
        pixels[y:y+dy,x:x+dx,:3]=[k/255 for k in bytes.fromhex(c)]
    def stroke(x,y,u,v,r,c):
        n=1+int(max(abs(u-x),abs(v-y)))
        for i in range(n+1):
            block(x+(u-x)*i/n,y+(v-y)*i/n,r,r,c)
    def words(x,y,width,inks,step=4,dx=11):
        while width>dx:
            ink=rnd.choice(inks)
            size=min(rnd.randint(1,5)*dx,width)
            for i in range(0,size,step):
                if rnd.random()<.9:
                    block(x+i,y+rnd.randrange(3),step-1,rnd.randrange(3,7),ink)
            x+=size+step
            width-=size+step
    def plot(x,y,dx,dy,pen):
        for i in range(7):
            block(x,y+i*dy/6,dx,1,'bdcbd6')
            block(x+i*dx/6,y,1,dy,'bdcbd6')
        block(x,y,3,dy,'4a627c')
        block(x,y+dy*.5,dx,3,'4a627c')
        for j,c in enumerate(pen):
            for i in range(dx):
                t=i/dx
                k=cos(t*(24+j*4))/(1+4*t)
                block(x+i,y+dy*(.49-.435*k),4,7,c)
    if kind==2:
        block(0,0,w,h,'fcfbf6')
        for y in range(100,h-20,29):
            block(6,y,w-12,1,'bad0d8')
        block(58,0,1,h,'f1a399')
        block(73,56,213,17,'ffe08e')
        words(70,58,226,['29416d'],6,20)
        for i in [0,1,3,4,5,7,8,10,11,13,16,17,18,19,21]:
            y=117+29*i
            for x in range(74,74+rnd.randint(9,17 if 5<=i<=12 else 39)*12,12):
                if rnd.random()>.83: continue
                v=rnd.randint(-4,2)
                stroke(x,y+v,x+6,y+7,2,'2b4b74')
                stroke(x+6,y+7,x+11,y-3+v,2,'2b4b74')
        plot(332,270,245,176,['193c84','be4738'])
        for x,y in [(108,602),(94,721),(430,633)]:
            stroke(x,y,x+104,y+3,3,'ca483b')
    else:
        block(0,0,w,h,'151d2a')
        block(0,0,w,28,'30394b')
        block(0,28,w,29,'505e78')
        block(0,548,w,22,'206da2')
        for k in range(3):
            block(10+k*15,10,8,8,('ed8d85','e1c476','90c087')[k])
        for k in range(8):
            words(18+k*113,37,93,['c8d7e9'])
        codes=('89c5f0','f3c488','a0c8a3','b1accf','d6dde5')
        if kind==0:
            block(0,57,47,491,'25314a')
            for j in range(28):
                if j in (3,11,17,24):continue
                words(16,74+j*16,19,['90a1bb'],3,6)
                words(65+18*(j%3),74+j*16,rnd.randint(90,313),codes)
            block(423,57,537,491,'d5dde5')
            block(432,87,518,348,'c3d2de')
            words(590,103,190,['264461'])
            plot(481,135,427,254,['992d0e','102d6c'])
            block(432,444,518,98,'243143')
            for j in range(5):
                words(444,453+j*16,rnd.randint(110,401),codes)
        else:
            block(0,57,960,491,'aab5c0')
            block(0,57,179,491,'27354a')
            for j in range(19):
                words(14,78+j*22,rnd.randint(65,159),codes)
            block(266,75,591,473,'dbe2ea')
            words(323,113,329,['1a3b67'],6,22)
            block(323,133,470,3,'356783')
            for j in range(21):
                if j in (4,13,17): continue
                width=193 if 5<=j<=12 else 464
                words(323,155+j*18,rnd.randint(width-78,width),['394153'])
            plot(552,244,223,137,['155a91'])
    image=bpy.data.images.new('Commons | '+('Response simulation','Lab report','Class notes')[kind],width=w,height=h,alpha=False)
    image.pixels.foreach_set(pixels[::-1].copy().ravel())
    image.update()
    image.pack()
    tree=material.node_tree
    tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=image
    tex.location=(-400,320)
    bs=tree.nodes.get('Principled BSDF')
    tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    if kind!=2:
        tree.links.new(tex.outputs['Color'],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=.64
        bs.inputs['Roughness'].default_value=.24


def palette():
    out = {}
    def mat(key, hexval, rough=.55, metal=0., glow=0., clear=0.):
        m = bpy.data.materials.new("Commons • " + key)
        m.diffuse_color = col = srgb(hexval)
        m.use_nodes = True
        nt = m.node_tree
        bs = nt.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value = col
        bs.inputs['Roughness'].default_value = rough
        bs.inputs['Metallic'].default_value = metal
        if glow:
            bs.inputs['Emission Color'].default_value = col
            bs.inputs['Emission Strength'].default_value = glow
        if clear:
            m.diffuse_color = col[:3]+(1-clear,)
            mix = nt.nodes.new('ShaderNodeMixShader')
            mix.inputs[0].default_value = clear
            tr = nt.nodes.new('ShaderNodeBsdfTransparent')
            mix.location = (340, 80)
            tr.location = (0, 370)
            nt.links.new(bs.outputs[0], mix.inputs[1])
            nt.links.new(tr.outputs[0], mix.inputs[2])
            nt.links.new(mix.outputs[0], nt.nodes.get("Material Output").inputs[0])
        out[key] = m

    for k, h in {
        'Slab':'49505b', 'Steel':'abb4bd', 'Frame':'d3d6d6', 'White':'f2f2ea',
        'Upholstery':'252a32', 'Backrest':'343941', 'Rubber':'15181b', 'Shell':'969ea5',
        'Key':'434851', 'Screen':'111a25', 'Bezel':'1b1e23', 'Rim':'8b5d3f',
        'Ply':'d7a067', 'Honey':'eab980', 'Oak':'c88d53', 'Birch':'e2b079',
        'Mist':'dfdcd4', 'Warm gray':'bbbcb7', 'Nickel':'9b9fa3',
        'Navy':'123259', 'Cyan':'2f8492', 'Denim':'405c76', 'Sage':'598984',
        'Mustard':'e6ab3e', 'Bottle':'398c9c', 'Coral':'ba543e', 'Ice':'e2eff2',
        'Graphite':'374151', 'Coffee':'663f2d', 'Canvas':'ac8a6a',
    }.items():
        mat(k, h)
    for key in ['Honey','Birch','Ply','Oak']:
        nt=out[key].node_tree
        add=nt.nodes.new
        tex=add('ShaderNodeTexCoord');tex.location=(-940,130)
        size=add('ShaderNodeVectorMath');size.location=(-770,130);size.operation='MULTIPLY'
        size.inputs[1].default_value=(1.24,126,52)
        noise=add('ShaderNodeTexNoise');noise.location=(-523,130)
        noise.inputs['Scale'].default_value=1.6
        tint=add('ShaderNodeValToRGB');tint.location=(-294,114)
        bs=nt.nodes.get('Principled BSDF')
        for stop,factor in zip(tint.color_ramp.elements,[.70,1.09]):
            stop.color=tuple(v*factor for v in out[key].diffuse_color[:3])+(1.,)
        nt.links.new(tex.outputs['Object'],size.inputs[0]);nt.links.new(size.outputs[0],noise.inputs[0])
        nt.links.new(noise.outputs[0],tint.inputs[0]);nt.links.new(tint.outputs[0],bs.inputs['Base Color'])
        bs.inputs['Roughness'].default_value=.397
    mat('Clear','adc9d0',.1,.6,clear=.931)
    mat('Frit','f1f6f6',.57,clear=.34)
    mat('Chrome','bfc7cd',.26,.72)
    mat('Satin','939d9f',.38,.4)
    mat('Pendant','fff5dd',glow=4.0)
    mat('Bar','f5f9ff',glow=7.)
    mat('Power','6de6fb',glow=1.8)
    mat('Display','284860',glow=.41)
    mat('Trace','8adceb',glow=.8)
    mat('Editor','e9f1f7',glow=.38)
    for i,key in enumerate(('Simulation','Document','Ruled paper')):
        mat(key,'f7f8ff')
        _work_surface(out[key],i)
    return out


class Mesh:
    """Small local-coordinate mesh builder. One object per editable assembly."""
    def __init__(self, env):
        self.env = env
        self.verts, self.faces, self.index, self.slots = [], [], [], {}
        self.xyza = (0,0,0,0)
        self.uv_faces=[]

    def sheet(self,color,points):
        self.uv_faces.append(len(self.faces))
        n=len(self.verts)
        self.verts.extend(self.pos(*p) for p in points)
        self.faces.append((n,n+1,n+2,n+3))
        self.index.append(self.slots.setdefault(color,len(self.slots)))

    def pos(self, x=0, y=0, z=0):
        X,Y,Z,a = self.xyza
        return X+cos(a)*x-sin(a)*y, Y+sin(a)*x+cos(a)*y, Z+z

    @contextmanager
    def at(self,x=0,y=0,z=0,a=0):
        old = self.xyza
        self.xyza = (*self.pos(x,y,z),old[3]+a)
        try:
            yield
        finally:
            self.xyza = old

    def loft(self, color, rings, caps=True):
        n = len(rings[0])
        base = len(self.verts)
        slot = self.slots.setdefault(color, len(self.slots))
        for j,ring in enumerate(rings):
            self.verts.extend(self.pos(*v) for v in ring)
            s = base+j*n
            if j:
                for i in range(n):
                    k = (i+1)%n
                    self.faces.append((s-n+i,s-n+k,s+k,s+i))
                    self.index.append(slot)
        if caps:
            self.faces.extend([tuple(reversed(range(base,base+n))),tuple(range(s,s+n))])
            self.index.extend([slot,slot])

    def box(self,m,x,y,z,w,d,h,r=0):
        w,d,h = w/2,d/2,h/2
        if r:
            r = min(w,d,r)
            pts = [(x+u*(w-r)+r*cos(q),y+v*(d-r)+r*sin(q))
                   for i,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
                   for q in [(i+t/3)*pi/2 for t in range(4)]]
        else:
            pts = [(x+u*w,y+v*d) for u,v in ((1,1),(-1,1),(-1,-1),(1,-1))]
        self.loft(m,[[(a,b,z+t) for a,b in pts] for t in (-h,h)])

    def rod(self,m,p,q,r,n=10,end_r=None):
        p,q = Vector(p),Vector(q)
        axis = (q-p).normalized()
        ref = Vector((1,0,0)) if abs(axis.x)<.7 else Vector((0,1,0))
        b = axis.cross(ref).normalized()
        c = axis.cross(b)
        ring = [b*cos(i*TAU/n)+c*sin(i*TAU/n) for i in range(n)]
        self.loft(m, [[v+u*radius for u in ring] for v,radius in [(p,r),(q,end_r or r)]])

    def disk(self,m,x,y,z,r,h,n=16):
        self.rod(m,(x,y,z-h/2),(x,y,z+h/2),r,n)

    def label(self,body,x,y,z,size,m):
        # Text faces local -Y. Keep this editable in Blender.
        curve = bpy.data.curves.new('Wayfinding', 'FONT')
        curve.body, curve.size, curve.align_x, curve.align_y = body, size, 'CENTER', 'CENTER'
        curve.extrude = .001
        curve.resolution_u = 4
        curve.materials.append(self.env.mats[m])
        obj = bpy.data.objects.new(body,curve)
        self.env.col.objects.link(obj)
        obj.location = self.pos(x,y,z)
        obj.rotation_euler = (pi/2, 0, self.xyza[3])

    def finish(self,name,x=0,y=0,a=0):
        geo = bpy.data.meshes.new(name)
        geo.from_pydata(self.verts,[],self.faces)
        for key in self.slots:
            geo.materials.append(self.env.mats[key])
        geo.polygons.foreach_set('material_index',self.index)
        if self.uv_faces:
            uv=geo.uv_layers.new(name='Print').data
            for idx in self.uv_faces:
                for loop,point in zip(geo.polygons[idx].loop_indices,((0,0),(1,0),(1,1),(0,1))):
                    uv[loop].uv=point
        geo.update()
        return self.env.place(geo,x,y,a)


class Room:
    def __init__(self,col):
        self.col = col
        self.mats = palette()
        self.rng = random.Random(135)

    def place(self,geo,x,y,a):
        obj = bpy.data.objects.new(geo.name,geo)
        obj.location = (x,y,0)
        obj.rotation_euler.z = a
        self.col.objects.link(obj)
        return obj

    def light(self,name,x,y,z,w,d,watts,color=(1.,.91,.78)):
        data = bpy.data.lights.new(name, 'AREA')
        data.energy = watts
        data.color = color
        data.shape = 'RECTANGLE'
        data.size, data.size_y = w,d
        lamp = bpy.data.objects.new(name,data)
        lamp.location = (x,y,z)
        self.col.objects.link(lamp)


def chair(env,high=False):
    """Four splayed caster legs, upholstered seat and curved mesh back, facing +Y."""
    b = Mesh(env)
    seat = .735 if high else .448
    for i in (-1,1):
        for j in (-1,1):
            x,y = i*.214,j*.198
            if high:
                b.disk('Rubber',x,y,.009,.018,.018,8)
            else:
                b.rod('Rubber',(x-.02,y,.032),(x+.02,y,.032),.032,10)
                b.rod('Satin',(x-.021,y,.032),(x+.021,y,.032),.011,8)
            b.rod('Chrome',(x,y,.014 if high else .048),(i*.152,j*.126,seat-.031),.012,8)
        if high:
            b.rod('Chrome',(i*.192,.175,.292),(i*.192,-.175,.292),.011)
        else:
            b.rod('Bezel',(i*.162,-.136,seat-.05),(i*.162,.136,seat-.05),.018,8)
        b.rod('Graphite',(i*.193,-.146,seat-.03),(i*.215,-.242,seat+.125),.014,8)
    if high:
        b.rod('Chrome',(-.192,.17,.292),(.192,.17,.292),.013)
    b.box('Shell' if high else 'Bezel',0,0,seat-.029,.458,.442,.038,.079)
    b.box('Mist' if high else 'Upholstery',0,.008,seat+.002,.446,.43,.046,.078)
    # Arc in plan with a reclining back. Corners taper toward the top.
    for i in range(10):
        x1,x2 = (i-5)*.046,(i-4)*.046
        rings = []
        for h,scale in [(.062,.86),(.145,.96),(.348,1.),(.378,.95)]:
            rings.append([(x*scale,-.226-h*.165+x*x*.91+dy,seat+h)
                          for x,dy in [(x1,-.013),(x2,-.013),(x2,.013),(x1,.013)]])
        b.loft('Warm gray' if high else ('Bezel' if i in (0,9) else 'Backrest'),rings)
        for x in [x1]:
            b.rod('Frame' if high else 'Rubber',(x*.95,-.304+x*x*.91,seat+.378),
                  (x2*.95,-.304+x2*x2*.91,seat+.378),.009,7)
    if high:
        b.box('Shell',0,-.292,seat+.317,.141,.027,.034,.012)
    return b.finish('Commons | High stool' if high else 'Commons | Caster task chair',-100,0)


def monitor(b,x,y,z,angle=0,active=False):
    with b.at(x,y,z,angle):
        b.box('Bezel',0,0,.012,.231,.183,.023,.017)
        b.box('Graphite',0,.037,.16,.065,.048,.279,.012)
        b.box('Rubber',0,0,.307,.535,.05,.321,.012)
        b.box('Screen' if not active else 'Display',0,-.026,.312,.51,.005,.284)
        b.box('Nickel',0,-.027,.155,.533,.004,.017)
        b.box('Power',.23,-.03,.155,.009,.003,.004)
        if active:
            b.sheet('Simulation' if b.xyza[3]<4 else 'Document',
                    [(-.251,-.029,.174),(.251,-.029,.174),(.251,-.029,.450),(-.251,-.029,.450)])
        b.box('Bezel',0,-.237,.011,.384,.132,.02,.008)
        for row in range(5):
            b.box('Key',0,-.284+row*.024,.024,.364,.017,.007)
        b.box('Graphite',.241,-.234,.012,.067,.097,.023,.031)
        b.rod('Rubber',(.014,.033,.19),(.035,.077,.023),.005,6)
        b.rod('Rubber',(.035,.077,.023),(.174,.099,.003),.005,6)


def laptop(b,x,y,z,a=0,report=False):
    with b.at(x,y,z,a):
        shell='Graphite' if report else 'Satin'
        b.box('Rubber',0,0,.0016,.32,.223,.0032,.014)
        b.box(shell,0,0,.008,.35,.24,.011,.012)
        b.box('Nickel',0,-.072,.0137,.124,.078,.0006,.005)
        b.box('Warm gray',0,-.072,.0142,.121,.075,.0005,.004)
        b.box('Graphite',0,.041,.0136,.32,.123,.001,.006)
        for j in range(6):
            for i in range(14):
                if j==5 and 4<=i<=9:
                    if i==4: b.box('Rubber',0,-.007,.015,.132,.015,.0038,.002)
                    continue
                u=-.14625+i*.0225
                v=.090-j*.0194
                b.box('Bezel',u,v,.015,.0199,.016,.004,.002)
                b.box('Steel',u-.003,v+.003,.0171,.003,.0016,.00025)
        b.rod('Bezel',(-.153,.112,.013),(.153,.112,.013),.007,12)
        def page(m,left,right,low,high,dy,th):
            b.loft(m,[[(x,.111+h*.235+dy+t,h) for x,t in [(left,0),(right,0),(right,th),(left,th)]]
                    for h in (low,high)])
        page(shell,-.176,.176,.013,.234,0,.0055)
        page('Rubber',-.174,.174,.015,.232,-.001,.001)
        page('Bezel',-.169,.169,.023,.228,-.0015,.0005)
        b.sheet('Document' if report else 'Simulation',
                [(u,.109+h*.235,h) for u,h in [(-.168,.025),(.168,.025),(.168,.225),(-.168,.225)]])
        page('Screen',-.002,.002,.227,.231,-.002,.001)
        for y1 in (-.062,-.042,.069):
            b.box('Bezel',-.175,y1,.007,.0008,.011,.004)
        if report:
            # Small research group and trail stickers on the back of the lid.
            page('Ice',-.141,-.044,.046,.083,.0056,.0004)
            page('Navy',-.138,-.047,.049,.080,.0061,.0004)
            for i in range(9):
                h=.053+.009*(1+sin(.69*i))
                page('Trace',-.131+i*.009,-.126+i*.009,h,h+.004,.0066,.0004)
            page('Mustard',.023,.092,.168,.188,.0056,.0005)
            page('Graphite',.029,.078,.174,.18,.0062,.0004)
            page('Coral',.109,.139,.041,.071,.0056,.0005)
            page('Ice',.112,.136,.053,.059,.0062,.0004)


def books(b,x,y,z,a=0):
    rng = b.env.rng
    with b.at(x,y,z,a):
        for i in range(rng.randint(1,3)):
            cover = rng.choice(['Sage','Coral','Denim','Navy','Mustard'])
            with b.at(0,0,.0315*i,rng.uniform(-.22,.22)):
                b.box(cover,0,0,.016,.21,.273,.031,.004)
                b.box('White',.003,0,.016,.206,.274,.023)
                b.box('Mist',0,.062,.032,.156,.011,.001)
                b.box('Mist',-.029,.037,.032,.098,.006,.001)
                b.box('Ice',.014,-.138,.016,.075,.001,.013)


def notes(b,x,y,z,a=0,loose=False):
    with b.at(x,y,z,a):
        if loose:
            with b.at(-.013,.01,0,.113):
                b.box('White',0,0,.00045,.209,.277,.0009)
            h=.0009
        else:
            b.box('Navy',0,0,.0008,.215,.284,.0016,.003)
            b.box('White',0,0,.006,.204,.279,.009)
            for j in range(19):
                b.rod('Graphite',(-.108,.126-.014*j,.006),(-.091,.126-.014*j,.012),.00085,6)
            h=.0105
        b.box('White',0,0,h+.00018,.205,.278,.00036)
        b.sheet('Ruled paper',[(-.102,-.138,h+.00044),(.102,-.138,h+.00044),
                               (.102,.138,h+.00044),(-.102,.138,h+.00044)])
        if not loose:
            with b.at(.031,-.020,h+.0045,-.87):
                b.rod('Navy',(0,-.062,0),(0,.064,0),.004,10)
                b.rod('Chrome',(0,-.062,0),(0,-.073,0),.004,10,.00045)
                b.rod('Chrome',(0,.059,0),(0,.070,0),.003,10)
                b.rod('Chrome',(0,.025,.004),(0,.06,.004),.0009,6)


def drink(b,x,y,z):
    if b.env.rng.random()<.52:
        b.rod('White',(x,y,z),(x,y,z+.11),.033,16,.044)
        b.rod('Canvas',(x,y,z+.034),(x,y,z+.082),.037,16,.042)
        b.disk('Coffee',x,y,z+.114,.046,.014)
        b.disk('Rubber',x,y,z+.122,.041,.007)
    else:
        color = b.env.rng.choice(['Bottle','Coral','Sage','Denim'])
        b.disk(color,x,y,z+.107,.038,.214)
        b.rod(color,(x,y,z+.214),(x,y,z+.233),.038,16,.029)
        b.disk('Chrome',x,y,z+.235,.03,.008)
        b.disk('Bezel',x,y,z+.247,.031,.019)
        b.disk('Ice',x,y,z+.094,.0384,.027)


def backpack(b,x,y,a):
    with b.at(x,y,0,a):
        col = b.env.rng.choice(['Denim','Navy','Canvas','Sage'])
        def bag_shell(c,y0,profiles):
            rings=[]
            for z,w,d in profiles:
                ring=[]
                for t in range(20):
                    ct=cos(t*TAU/20)
                    st=sin(t*TAU/20)
                    ring.append((w*(1 if ct>0 else -1)*abs(ct)**.647,
                                 y0+d*(1 if st>0 else -1)*abs(st)**.647+.04*z,z))
                rings.append(ring)
            b.loft(c,rings)
        bag_shell(col,0,[(.02,.143,.071),(.085,.161,.093),(.255,.154,.091),
                         (.342,.15,.087),(.389,.134,.079),(.419,.103,.065),(.434,.058,.033)])
        bag_shell('Graphite',0,[(.003,.133,.076),(.011,.154,.091),(.073,.161,.094)])
        bag_shell(col,-.076,[(.088,.11,.034),(.106,.137,.054),(.212,.129,.058),
                             (.246,.126,.05),(.27,.091,.029)])
        b.box('Bezel',0,-.12,.227,.196,.006,.011)
        b.box('Canvas',0,-.075,.333,.079,.01,.037)
        b.rod('Chrome',(.064,-.131,.23),(.072,-.134,.203),.004,6)
        for h in (.31,.333,.353):
            b.box('Coffee',0,-.081,h,.045,.002,.003)
        for sign in [-1,1]:
            b.rod('Graphite',(.072*sign,.067,.055),(.099*sign,.126,.26),.018,7)
            b.rod('Graphite',(.099*sign,.126,.26),(.069*sign,.061,.392),.018,7)
            b.rod('Rubber',(.054*sign,0,.414),(.054*sign,0,.464),.009,6)
        b.rod('Rubber',(.054,0,.464),(-.054,0,.464),.009,6)


def islands(env):
    """Four triads of individual computer workstations, separated by pinboards."""
    for j,x in enumerate([7.55,11.68,15.81,19.94]):
        b = Mesh(env)
        rng = env.rng
        for i in range(3):
            with b.at(0,0,0,i*TAU/3+j*pi*.5+.18):
                # Wedge-shaped tops form three gently scalloped edges.
                shape = [(-.758,-.57),(-.72,-.934),(-.67,-.989),(-.59,-1.012),
                         (-.31,-.972),(-.137,-.927),(.137,-.927),(.31,-.972),
                         (.59,-1.012),(.67,-.989),(.72,-.934),(.758,-.57),
                         (.742,-.456),(0,-.025),(-.742,-.456)]
                for material,z,h in [('Rim',.702,.016),('Ply',.718,.029)]:
                    b.loft(material,[[(px,py,t) for px,py in shape] for t in [z,z+h]])
                for side in [-1,1]:
                    b.box('Satin',side*.664,-.836,.35,.044,.046,.7)
                    b.box('Rubber',side*.664,-.836,.011,.048,.05,.022)
                    b.box('Satin',side*.664,-.674,.678,.036,.424,.046)
                b.rod('Chrome',(0,-.083,.06),(0,-.083,.704),.033)
                with b.at(0,0,0,-pi/6):
                    b.box('Mist',.444,0,.911,.887,.028,.331,.008)
                    b.box('Satin',.444,0,.759,.887,.034,.022)
                    b.box('Steel',.444,0,1.076,.887,.033,.009)
                monitor(b,0,-.453,.747,active=(j+i)%3==0 or (i,j) in [(2,0),(0,3),(2,2)])
                if (j+i)%3==1:
                    notes(b,-.428,-.652,.747,a=.22)
                if (i+3*j)%4==1:
                    drink(b,.456,-.719,.747)
                if (i+j)%4==1:
                    backpack(b,-.484,-1.086,-.14)
                p=b.pos(rng.uniform(-.09,.09),rng.uniform(-1.38,-1.17),0)
                env.place(env.task,x+p[0],12.83+p[1],b.xyza[3]+rng.uniform(-.22,.22))
        b.finish('Commons | Triad %02d'%(j+1),x,12.83)


def tables(env):
    for j in range(2):
        for i in range(5):
            x = 5.05+3.87*i+.42*j
            y = 5.476+3.024*j
            a = -.225
            # Long tables run across the field of view near the photo viewpoint.
            if i == 4:
                x,y,a = (20.97,7.035,1.14) if j==0 else (23.91,8.87,1.14)
            b = Mesh(env)
            rng = env.rng
            b.box('Rim',0,0,.711,2.471,1.096,.021,.047)
            b.box('Honey' if (j+i)%3 else 'Birch',0,0,.734,2.472,1.098,.026,.048)
            for sign in (-1,1):
                b.box('Satin',0,.394*sign,.671,2.262,.043,.063)
                for side in (-1,1):
                    b.box('Satin',1.116*side,.431*sign,.352,.044,.044,.704,.007)
                    b.box('Rubber',1.116*side,.431*sign,.01,.047,.047,.02,.006)
            for side in (-1,1):
                b.box('Satin',side*.52,0,.766,.193,.103,.057,.018)
                for sign in (-1,1):
                    for dx in (-.056,.056):
                        b.box('Rubber',side*.52+dx,sign*.053,.772,.031,.005,.023)
                with b.at(0,0,0,0 if side<0 else pi):
                    for k in (-1,0,1):
                        with b.at(k*.766,0):
                            u,v,_ = b.pos(rng.uniform(-.072,.072),rng.uniform(-.921,-.716),0)
                            env.place(env.task,x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),
                                      a+b.xyza[3]+rng.uniform(-.28,.28))
                            t = rng.random()
                            angle = rng.uniform(-.17,.17)
                            if i==4 and j==0:
                                if side==1 and k==1:
                                    laptop(b,-.095,-.348,.747,-.146,report=True)
                                if side==1 and k==0:
                                    # One stainless insulated flask. The other end stays clear.
                                    with b.at(.118,-.257,.747):
                                        b.disk('Coral',0,0,.099,.037,.198,32)
                                        b.rod('Coral',(0,0,.198),(0,0,.219),.037,32,.028)
                                        b.disk('Chrome',0,0,.222,.029,.007,32)
                                        b.disk('Rubber',0,0,.237,.031,.023,32)
                                        b.disk('Bezel',0,0,.25,.026,.004,32)
                                if side==-1 and k==1:
                                    laptop(b,-.052,-.319,.747,.194)
                                    with b.at(.242,-.343,.747,.134):
                                        b.box('Graphite',0,0,.004,.077,.152,.008,.008)
                                        b.box('Screen',0,0,.0082,.071,.145,.001,.006)
                                        b.box('Bezel',0,.062,.0088,.023,.005,.0003,.002)
                                if side==-1 and k==0:
                                    notes(b,.139,-.287,.747,-.271,True)
                                    with b.at(-.063,-.324,.747,-.61):
                                        b.rod('Navy',(0,-.066,.004),(0,.07,.004),.004)
                                        b.rod('Steel',(0,-.078,.004),(0,-.066,.004),.0007,8,.004)
                                        b.rod('Chrome',(0,.02,.008),(0,.066,.008),.0011,7)
                                continue
                            if t < .163 and (i,j)!=(3,0):
                                laptop(b,-.025,-.339,.747,angle,report=(i+k)%2==0)
                            elif .163<=t<.282 and (i,j)!=(3,0):
                                notes(b,-.018,-.321,.747,angle,loose=k<0)
                            elif .282<=t<.384:
                                books(b,.003,-.322,.747,angle)
                            if t<.427 and rng.random()<.566:
                                if k!=0 and t<.16:
                                    drink(b,.273,-.223,.747)
                            if t<.12:
                                if k:
                                    backpack(b,k*.643,-.575,angle+k*pi/2)
                                else:
                                    backpack(b,0,-.316,angle)
            b.finish('Commons | Shared maple table %d.%d'%(j+1,i+1),x,y,a)


def study_rooms(env):
    """Offset glazed fronts with painted teal soffits and five private group tables."""
    # The corridor opening at x=2.15 is the side entry of the first room.
    for i in range(5):
        b = Mesh(env)
        x0 = 2.185+4.625*i
        x1 = x0+4.625
        left = x0-(.705 if i else -.018)
        right = x1-.981
        y0,y1 = 18.595,17.345
        a = atan2(y1-y0,right-left)
        length = hypot(right-left,y1-y0)
        with b.at(left,y0,0,a):
            # Sliding glass door with full-height offset pull and dotted frit.
            b.box('Clear',length*.5,0,1.47,length,.013,2.94)
            for x in [0,1.042,(1.042+length)/2,length]:
                b.box('Satin',x,0,1.47,.041,.084,2.94)
            for z in [.042,.844,2.3,2.86]:
                b.box('Satin',length/2,0,z,length,.076,.062)
            for x in [.048,.991]:
                b.box('Frame',x,-.057,1.136,.028,.051,2.17)
            for z in [.132,2.214]:
                b.box('Frame',.522,-.057,z,.963,.049,.041)
            b.disk('Chrome',.886,-.142,1.091,.013,.69,8)
            for z in [.827,1.374]:
                b.rod('Chrome',(.886,-.14,z),(.886,-.07,z),.011,7)
            b.box('Frit',length/2,-.011,.466,length-.071,.003,.669)
            b.box('Mist',length/2,.036,.435,length-.056,.036,.712)
            for j in range(int((length-.1)/.12)):
                b.box('Frit',.066+j*.12,-.012,1.074,.058,.003,.034)
            # Etched room identifier.
            u = .24+length*.66
            for k in range(42):
                p,q = TAU*k/42, TAU*(k+1)/42
                b.rod('Frit',(u+.414*cos(p),-.013,1.626+.414*sin(p)),
                      (u+.414*cos(q),-.013,1.626+.414*sin(q)),.0095,5)
            b.label('0'+str(i+1),u,-.015,1.669,.393,'Frit')
            b.label('S T U D Y',u,-.015,1.416,.079,'Frit')
            start = .059 if i==0 else -.039
            b.box('Cyan',(length+.039+start)/2,-.083,2.945,length+.039-start,.428,.169)
            for x in [.495,length-.41]:
                b.disk('Bar',x,-.174,2.851,.056,.024)
        # Left return wall shared with the preceding room.
        if i:
            startx,starty = left-.276, y1
            ang = atan2(21.84-starty,x0-startx)
            L = hypot(21.84-starty,x0-startx)
            with b.at(startx,starty,0,ang):
                b.box('Cyan',L*.5,0,2.945,L,.381,.169)
                b.box('Mist',L*.5,0,1.186,L,.095,2.372)
                b.box('Clear',L*.5,0,2.63,L,.012,.555)
                b.box('Satin',L*.5,0,.074,L,.11,.148)
                b.box('Satin',L*.5,0,2.386,L,.105,.046)
                for t in [.01,L/2,L-.039]:
                    b.box('Satin',t,0,1.451,.047,.106,2.901)
                display(b,L*.599,-.065,1.68)
        if i == 4:
            startx,starty = right,y1
            ang = atan2(21.818-starty,x1-startx)
            L = hypot(21.818-starty,x1-startx)
            with b.at(startx,starty,0,ang):
                b.box('Cyan',L*.5,.127,2.945,L,.33,.169)
                b.box('Mist',L*.5,0,1.419,L,.077,2.838)
                b.box('Satin',L*.5,.008,.068,L,.094,.136)
        # Ribbed acoustic ceiling and annular pendant.
        polygon = [(left,y0),(right,y1),(x1,21.84),(x0,21.84)]
        b.loft('Frame',[[(x,y,z) for x,y in polygon] for z in (2.952,3.021)])
        cx = (x0+x1)*.5-.42
        cy = 19.791
        if i == 0:
            display(b,cx,21.733,1.684)
        b.disk('Satin',cx,cy,2.824,.018,.254)
        b.disk('Frame',cx,cy,2.68,.566,.177,40)
        b.disk('Pendant',cx,cy,2.595,.55,.026,40)
        b.disk('White',cx,cy,2.547,.448,.088,40)
        b.disk('Pendant',cx,cy,2.503,.436,.013,40)
        env.light('Commons | Study room drum',cx,cy,2.482,1.17,1.17,67)
        b.disk('Chrome',cx,cy,.022,.429,.043,30)
        b.disk('Satin',cx,cy,.51,.116,.95)
        b.disk('Rim',cx,cy,1.012,.766,.036,42)
        b.disk('Ply',cx,cy,1.037,.768,.023,42)
        b.disk('Bezel',cx,cy,1.051,.108,.006,20)
        for j in range(5):
            q = TAU*j/5+.22
            env.place(env.stool,cx+1.047*sin(q),cy-1.047*cos(q),q+env.rng.uniform(-.092,.092))
        if i%2:
            notes(b,cx,cy-.473,1.0485,-.326)
            drink(b,cx-.285,cy-.258,1.0485)
        else:
            laptop(b,cx-.12,cy-.445,1.0485,-.176)
            books(b,cx+.418,cy+.073,1.0485,.415)
        b.finish('Commons | Group room 0%d'%(i+1))


def display(b,x,y,z):
    b.box('Graphite',x,y,z,1.016,.097,.43)
    b.box('Rubber',x,y-.081,z,1.403,.076,.829,.026)
    b.box('Screen',x,y-.121,z,1.363,.007,.779)
    b.box('Power',x+.6,y-.125,z-.396,.015,.004,.005)
    b.box('Satin',x,y-.083,z-.419,.143,.046,.018)


def overhead(env):
    """Exposed deck, paired stanchions, ducts, suspended bars and wood clouds."""
    b = Mesh(env)
    b.box('Slab',13.755,12.71,3.496,23.169,18.302,.04)
    for x in [3.852,8.502,13.152,17.802,22.452]:
        b.box('Steel',x,12.71,3.398,.167,18.302,.145)
        b.box('Steel',x,12.71,3.307,.313,18.302,.045)
        for y in [10.061,15.641]:
            b.box('Steel',x,y,1.636,.185,.155,3.27,.005)
            for sign in [-1,1]:
                b.box('Steel',x+sign*.098,y,1.636,.019,.209,3.27)
                b.box('Satin',x+sign*.106,y,.116,.032,.242,.232)
                for k in (-1,1):
                    for z in (.045,.168):
                        b.rod('Nickel',(x+sign*.122,y+k*.067,z),
                              (x+sign*.138,y+k*.067,z),.015,6)
            b.box('Satin',x,y,.016,.278,.289,.032)
    for y in [4.31,6.83,10.061,12.789,15.641,18.12,20.77]:
        b.box('Satin',13.753,y,3.214,23.165,.15,.131)
        b.box('Steel',13.753,y,3.155,23.165,.226,.028)
    for y,r in [(4.643,.096),(9.656,.108),(10.672,.034),(10.87,.034),
                (11.113,.02),(11.19,.02),(11.267,.02),(11.344,.02),(11.421,.02),
                (12.34,.14),(14.765,.049),(15.186,.059),(16.332,.121)]:
        b.rod('Frame' if r<.075 else 'Steel',(2.181,y,2.975),(25.329,y,2.975),r,16)
        for j in range(9):
            x=2.95+j*2.671
            b.rod('Satin',(x,y,2.975),(x+.046,y,2.975),r+.008,16)
    for i in range(8):
        x = 3.117+i*3.022
        b.box('Satin',x,13.08,2.815,.047,7.737,.035)
        for y in [9.255,16.87]:
            b.disk('Satin',x,y,3.041,.012,.473,7)
    b.finish('Commons | Painted structure and services')

    for i in range(3):
        b=Mesh(env)
        x0=2.43+i*7.683
        # Staggered timber panels, with a dark reveal between tiles.
        b.box('Rim',x0+3.547,6.923,2.934,7.103,5.627,.067)
        for ix in range(7):
            for iy in range(6):
                x,y=x0+.506+ix*1.013,4.574+iy*.936
                b.box(env.rng.choice(['Birch','Ply','Ply','Ply']),x,y,2.881,1.006,.929,.069)
                if ix%2 and iy in (0,2,4):
                    b.disk('White',x,y,2.844,.121,.008)
                    b.disk('Pendant',x,y,2.839,.098,.009)
        for y in [5.547,8.424]:
            env.light('Commons | Reading lights',x0+3.547,y,2.797,6.11,1.877,166.)
        for dx in (1.39,5.631):
            b.disk('Steel',x0+dx,6.916,3.16,.028,.414)
        b.finish('Commons | Suspended oak ceiling %d'%(i+1))

    for j,y in enumerate([10.935,13.206,15.938]):
        b=Mesh(env)
        for i in range(5):
            x = 4.178+i*4.514+.406*(j%2)
            for sign in (-1,1):
                b.disk('Satin',x+sign*1.281,y,2.958,.007,.768,6)
            b.box('Frame',x,y,2.601,3.463,.131,.137,.015)
            b.box('Bar',x,y,2.535,3.453,.117,.02,.012)
            env.light('Commons | Suspended strip',x,y,2.509,3.457,.49,61.,(.93,.963,1.))
        b.finish('Commons | Linear lighting %d'%(j+1))
    b=Mesh(env)
    for x in [6.031,15.564]:
        y=9.53
        b.disk('Bezel',x,y,2.66,.026,.41)
        b.box('Rubber',x,y,2.421,.41,.296,.131,.049)
        b.rod('Bezel',(x,y-.16,2.413),(x,y-.197,2.413),.048,16)
        b.rod('Display',(x,y-.196,2.413),(x,y-.199,2.413),.041,16)
        b.box('Power',x+.14,y+.15,2.424,.012,.005,.006)
    b.finish('Commons | Projection units')


def wall_elements(env):
    b=Mesh(env)
    with b.at(25.27,12.49,0,-pi/2):
        b.box('Navy',0,0,2.944,10.114,.103,.617)
        b.label('E - K N O W L E D G E    C O M M O N S',0,-.056,2.969,.159,'White')
        b.box('Cyan',0,-.055,2.674,10.085,.018,.055)
        for where in (-3.316,3.316):
            b.box('Warm gray',where,-.309,.449,3.703,.57,.883)
            b.box('Graphite',where,-.301,.056,3.721,.531,.112)
            b.box('Rim',where,-.324,.916,3.824,.652,.062)
            for n in range(6):
                x=where+(n-2.5)*.606
                for l in range(3):
                    b.box('Mist',x,-.612,.244+l*.248,.599,.026,.236)
                    b.box('Chrome',x,-.64,.291+l*.248,.166,.032,.011)
            for pos,color in [(-.93,'Navy'),(0,'Denim'),(.93,'Sage')]:
                x=where+pos
                b.box('Frame',x,-.019,1.703,.755,.025,1.163)
                b.box(color,x,-.038,1.704,.713,.017,1.123)
                order = {-0.93:3,0:5,0.93:6}[pos]
                for j in range(17):
                    p0=j*TAU/17
                    p1=(j+order)*TAU/17
                    b.rod('Ice' if j%2 else 'Mustard',
                          (x+.267*cos(p0),-.061,1.841+.267*sin(p0)),
                          (x+.267*cos(p1),-.061,1.841+.267*sin(p1)),.006,6)
                title = {-0.93:'DYNAMICS',0:'DESIGN',.93:'ROBOTICS'}[pos]
                b.label(title,x,-.051,1.485,.072,'White')
                for j in range(4):
                    b.box('Ice',x,-.049,1.401-j*.043,.48-.017*j,.002,.009)
        b.box('Mist',4.072,-.377,1.076,.471,.335,.251,.037)
        b.box('Graphite',4.072,-.56,1.097,.398,.051,.056)
        b.box('Ice',4.072,-.516,1.034,.301,.261,.012)
    b.finish('Commons | Resource counter and wayfinding')


def furnish(collection):
    env=Room(collection)
    # Reuse the chair meshes while keeping individual chairs movable.
    task,stool = chair(env),chair(env,True)
    env.task,env.stool = task.data,stool.data
    study_rooms(env)
    tables(env)
    islands(env)
    overhead(env)
    wall_elements(env)
    bpy.data.objects.remove(task,do_unlink=True)
    bpy.data.objects.remove(stool,do_unlink=True)
