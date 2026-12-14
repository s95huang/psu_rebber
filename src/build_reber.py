"""Reber Building, University Park. Run with Blender 4.5 LTS in background mode."""
import bpy, os, sys, random, math
from pathlib import Path
from math import sin,cos,pi,radians,sqrt,atan2,asin
from mathutils import Vector, Matrix
SRC=Path(__file__).resolve().parent
ROOT=SRC.parent
sys.path.insert(0,str(SRC))
sys.dont_write_bytecode=True
rng=random.Random(1921)
import packed_assets
bpy.ops.wm.read_factory_settings(use_empty=True)
packed_assets.load(ROOT)
sc=bpy.context.scene
sc.name='Reber  |  Back to class'
sc.unit_settings.system='METRIC'
sc.unit_settings.length_unit='METERS'
sc.render.engine='CYCLES'
sc.cycles.samples=64
sc.cycles.pixel_filter_type="BLACKMAN_HARRIS"
sc.cycles.filter_width=1.22
sc.cycles.use_denoising=True
sc.cycles.max_bounces=6
sc.cycles.diffuse_bounces=3
sc.cycles.glossy_bounces=3
sc.cycles.transparent_max_bounces=12
sc.cycles.sample_clamp_indirect=6
sc.cycles.use_adaptive_sampling=True
sc.cycles.adaptive_threshold=.028
sc.render.fps=24
sc.render.resolution_x=1920
sc.render.resolution_y=1080
sc.render.resolution_percentage=100
sc.render.use_persistent_data=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.filepath='//frames/Reber_'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
def group(name,parent=None):
    c=bpy.data.collections.new(name)
    (parent or sc.collection).children.link(c)
    return c
EXT=group('01   /   Reber Building')
wing=group('01A   •   Red brick wings',EXT)
hall=group('01B   •   Burrowes Road arcade',EXT)
back=group('01C   •   East addition',EXT)
roof=group('01D   •   Coping and skylights',EXT)
INS=group('02   /   First floor')
public=group('02A   •   Hall & department',INS)
lec=group('02B   •   Reber 135',INS)
com=group('02C   •   Gursahaney Family E-Knowledge Commons',INS)
lob=group('02D   •   FirstEnergy lobby & computer labs',INS)
site=group('03   /   University Park')
pave=group('03A   •   Paths, steps & planting beds',site)
land=group('03B   •   Trees & gardens',site)
props=group('03C   •   Campus furniture',site)
rig=group('04   /   Cameras & sunlight')
def put(name,data,c):
    o=bpy.data.objects.new(name,data)
    c.objects.link(o)
    return o
def col(h):
    return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1.,)
def material(name,h,rough=.56,metal=0,emit=0,variation=None):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.diffuse_color=col(h)
    t=m.node_tree
    n=t.nodes
    p=n.get('Principled BSDF')
    p.inputs['Base Color'].default_value=col(h)
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    if emit:
        p.inputs['Emission Color'].default_value=col(h)
        p.inputs['Emission Strength'].default_value=emit
    if variation:
        tint,scale,bump=variation
        xyz=n.new('ShaderNodeTexCoord');xyz.location=(-850,80)
        noise=n.new('ShaderNodeTexNoise');noise.location=(-640,80)
        noise.inputs['Scale'].default_value=scale
        noise.inputs['Detail'].default_value=4
        t.links.new(xyz.outputs['Object'],noise.inputs['Vector'])
        ramp=n.new('ShaderNodeValToRGB');ramp.location=(-390,160)
        a,b=ramp.color_ramp.elements
        a.position=.25;a.color=col(tint)
        b.position=.76;b.color=col(h)
        t.links.new(noise.outputs[0],ramp.inputs[0]);t.links.new(ramp.outputs[0],p.inputs['Base Color'])
        if bump:
            bm=n.new('ShaderNodeBump');bm.location=(-300,-160)
            bm.inputs['Distance'].default_value=bump;bm.inputs['Strength'].default_value=.38
            t.links.new(noise.outputs[0],bm.inputs['Height']);t.links.new(bm.outputs[0],p.inputs['Normal'])
    return m

def coursed(name,base,alt,mortar,width,height,depth):
    m=material(name,base,.77)
    n=m.node_tree.nodes;link=m.node_tree.links.new
    p=n.get('Principled BSDF')
    # Project in facade space. All wall meshes use horizontal U, vertical Z.
    xyz=n.new('ShaderNodeTexCoord');xyz.location=(-1180,80)
    split=n.new('ShaderNodeSeparateXYZ');split.location=(-1000,80)
    remap=n.new('ShaderNodeCombineXYZ');remap.location=(-840,80)
    link(xyz.outputs['Object'],split.inputs[0])
    link(split.outputs[0],remap.inputs[0]);link(split.outputs[2],remap.inputs[1])
    brick=n.new('ShaderNodeTexBrick');brick.location=(-650,260)
    brick.offset=.5 if width<.4 else 0;brick.offset_frequency=2
    for k,v in {'Color1':col(base),'Color2':col(alt),'Mortar':col(mortar),'Scale':1.,
           'Mortar Size':depth,'Mortar Smooth':.22,'Brick Width':width,'Row Height':height}.items():
        brick.inputs[k].default_value=v
    link(remap.outputs[0],brick.inputs['Vector'])
    noise=n.new('ShaderNodeTexNoise');noise.location=(-610,-220);noise.inputs['Scale'].default_value=6.6
    link(xyz.outputs['Object'],noise.inputs[0])
    mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.location=(-310,320);mix.inputs[0].default_value=.34
    link(brick.outputs[0],mix.inputs[1]);link(noise.outputs[0],mix.inputs[2]);link(mix.outputs[0],p.inputs['Base Color'])
    bm=n.new('ShaderNodeBump');bm.location=(-300,-80);bm.invert=True
    bm.inputs['Distance'].default_value=.006;bm.inputs['Strength'].default_value=.23
    link(brick.outputs['Fac'],bm.inputs['Height']);link(bm.outputs[0],p.inputs['Normal'])
    return m
brick=coursed('01  |  Centre County red brick','9b503d','582c2b','a28a78',.221,.077,.0045)
ashlar=coursed('02  |  Buff limestone ashlar','eedfc5','d6c4ac','ad9d8d',1.36,.57,.004)
limestone=material('03  |  Cut limestone','e9d8b9',variation=('c8b9a2',4,.004))
slate=material('04  |  Dark coping','4e5257',.39,.28)
frame=material('05  |  Powder coated aluminum','ece8d9',.31,.42)
nickel=material('06  |  Satin steel','adb4b7',.25,.82)
charcoal=material('07  |  Graphite','292e32',.37,.38)
bronze=material('08  |  Aged bronze','72523b',.31,.58)
navy=material('09  |  Midnight blue','142a50',.45)
blue=material('10  |  Nittany blue','225384')
aqua=material('11  |  Light blue','61b7cc')
white=material('12  |  Enamel','f5f3ea',.38)
gold=material('13  |  Brass','c7924d',.28,.65)
alum=material('14  |  Clear anodized','b5b8b4',.36,.6)
stone=material('15  |  Plinth','9b9386',variation=('736f65',3,.015))
pavement=material('16  |  Sidewalk','c2b7a8',variation=('a0968b',9,.007))
tarmac=material('17  |  Asphalt','56575a',.84,variation=('31363c',22,.004))
grass=material('18  |  Spring lawn','7c9141',.9,variation=('4e682f',.68,.025))
bark=material('19  |  Mulch','493427',variation=('241d16',14,.03))
wood=material('20  |  Honey oak','b17544',.36,variation=('8b502d',4,.002))
plaster=material('21  |  Warm white plaster','e5dfcf',.65)
tile=material('22  |  Polished terrazzo','dbccaf',.238,variation=('b5a892',38,.001))
vinyl=material('23  |  Edge trim','524a46')
carpet=material('24  |  Lecture carpet','6a6358',.9,variation=('34322f',112,.001))
runner=material('25  |  Entry mat','343e44',variation=('161a22',42,.004))
lit=material('26  |  Ceiling diffusers','fff1dc',.35,emit=6)
exitlit=material('27  |  Exit lettering','42de8a',.4,emit=1.8)
red=material('28  |  Lacquer','b72d28')
paper=material('29  |  Paper','fff8e7')
glass=material('30  |  Clear glazing','8fb0bc',.09)
def make_pane(mat,amount):
    tree=mat.node_tree;n=tree.nodes
    pr=n.get('Principled BSDF')
    pr.inputs['Metallic'].default_value=.66
    pr.location=(-400,0)
    transparent=n.new('ShaderNodeBsdfTransparent');transparent.location=(-390,180)
    transparent.inputs[0].default_value=(.94,.98,1,1)
    mix=n.new('ShaderNodeMixShader');mix.location=(20,130);mix.inputs[0].default_value=amount
    tree.links.new(transparent.outputs[0],mix.inputs[1]);tree.links.new(pr.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],n.get('Material Output').inputs[0])
    mat.diffuse_color=(.14,.31,.40,.18)
    mat.surface_render_method='BLENDED'
make_pane(glass,.115)
tint=material('31  |  Low-E windows','62899b',.108)
make_pane(tint,.29)
opaque=[material('32  |  Upper sash '+str(i),h,.16,.62) for i,h in enumerate(('425965','35454c','667785','2f4351','536976'))]
import worn_surfaces as worn
worn.scanned(brick,'red_brick_03',(.92,.92,.94),(1.,.78,.80),.975,.011,.24)
worn.scanned(tarmac,'asphalt_01',(.36,.36,.36),(1.51,1.68,1.90),.872,.008,.22)
worn.scanned(pavement,'concrete_floor_01',(.61,.61,.61),(1.828,1.805,2.053),.285,.003,.15)
worn.scanned(stone,'concrete_floor_01',(.53,.53,.53),(.82,.94,1.06),.19,.004,.18)
parking_glass=worn.parking_glass(material)
archbrick=[material('33  |  Soldier '+str(i),h) for i,h in enumerate(('713b31','63332d','783c2f','694238','7c453d'))]

def area(name,xyz,size,power,c=public,color=(1.,.862,.68),target=None,ratio=1.0):
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='RECTANGLE';data.size=size;data.size_y=size*ratio
    data.color=color
    ob=put(name,data,c);ob.location=xyz
    if target:ob.rotation_euler=(Vector(target)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
    return ob
class Batch:
    """Accumulate individual parts in one editable mesh with local U/D/Z coordinates."""
    def __init__(self,coll,name,origin=(0,0,0),angle=0):
        self.c=coll;self.name=name;self.pos=origin;self.a=angle
        self.v=[];self.f=[];self.m=[];self.mi=[]
    def world(self,x,y,z):
        return (self.pos[0]+x*cos(self.a)-y*sin(self.a),self.pos[1]+x*sin(self.a)+y*cos(self.a),self.pos[2]+z)
    def poly(self,pts,faces,mat):
        off=len(self.v);self.v.extend(pts)
        if mat not in self.m:self.m.append(mat)
        self.f.extend([tuple(i+off for i in face) for face in faces])
        self.mi.extend([self.m.index(mat)]*len(faces))
    def quad(self,pts,m):
        self.poly(pts,[tuple(range(len(pts)))],m)
    def box(self,x,y,z,w,d,h,m):
        if min(w,d,h)<.00001:return
        u=w/2;v=d/2;r=h/2
        self.poly([(x+s*u,y+t*v,z+p*r) for p in (-1,1) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))],
            [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    def span(self,l,r,y0,y1,z0,z1,m):
        self.box((l+r)/2,(y0+y1)/2,(z0+z1)/2,r-l,y1-y0,z1-z0,m)
    def prism(self,pts,y0,y1,m):
        # Counterclockwise faces as seen from outside.
        n=len(pts)
        self.poly([(u,y,z) for y in (y0,y1) for u,z in pts],
            [tuple(range(n)),tuple(reversed(range(n,n*2)))]+[(j,j+n,n+(j+1)%n,(j+1)%n) for j in range(n)],m)
    def pipe(self,start,end,r,m,n=12,r2=None):
        a=Vector(start);b=Vector(end)
        if (a-b).length<.00001:return
        d=(b-a).normalized();p=d.orthogonal().normalized();q=d.cross(p)
        self.poly([tuple(v+t*(p*cos(i*2*pi/n)+q*sin(i*2*pi/n))) for v,t in [(a,r),(b,r if r2 is None else r2)] for i in range(n)],
           [tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)
    def finish(self,bev=0):
        if not self.v:return
        me=bpy.data.meshes.new(self.name)
        me.from_pydata(self.v,[],self.f)
        for m in self.m:me.materials.append(m)
        me.polygons.foreach_set('material_index',self.mi)
        me.update()
        o=put(self.name,me,self.c);o.location=self.pos;o.rotation_euler.z=self.a
        if bev:
            mod=o.modifiers.new('Eased edges','BEVEL')
            mod.width=bev;mod.segments=2;mod.limit_method='ANGLE';mod.angle_limit=.61
            mod.harden_normals=True
        return o
    def label(self,text,x,y,z,width,mat=white,font='sans',height=None):
        return lettering(self.c,text,self.world(x,y,z),width,mat,font,self.a,height)
fonts={}
for k,v in [('sans','Sans-Regular'),('bold','Sans-Bold'),('serif','Serif-Regular')]:
    fonts[k]=packed_assets.font('Liberation'+v+'.ttf')
def lettering(c,text,pos,w,m,font='sans',angle=0,h=None):
    f=bpy.data.curves.new(text,'FONT');f.body=text
    f.align_x='CENTER';f.align_y='CENTER'
    if font in fonts:f.font=fonts[font]
    f.resolution_u=5;f.extrude=.0025
    ob=put(text,f,c);ob.location=pos
    ob.rotation_euler=(pi/2,0,angle);f.materials.append(m)
    # Read local bounds once per newly-created sign.
    bpy.context.view_layer.update()
    xs=[p[0] for p in ob.bound_box];ys=[p[1] for p in ob.bound_box]
    k=w/max(.01,max(xs)-min(xs))
    ob.scale=(k,k if not h else min(k,h/max(.01,max(ys)-min(ys))),min(.75,k))
    return ob

# Windows are actual openings through the envelope. Local +Y points into the building.
def arch_pt(x,z,r,rise,t):
    return (x+r*cos(t),z+rise*sin(t))
def ring(b,x,z,w,rise,thick,d0,d1,mat,n=26):
    for i in range(n):
        t=pi*i/n;u=pi*(i+1)/n
        if isinstance(mat,list):t+=.005;u-=.005
        b.prism([arch_pt(x,z,w/2,rise,t),arch_pt(x,z,w/2+thick,rise+thick,t),
                 arch_pt(x,z,w/2+thick,rise+thick,u),arch_pt(x,z,w/2,rise,u)],
                 d0,d1,rng.choice(mat) if isinstance(mat,list) else mat)

def sash(b,x,w,z0,z1,rise=0,cols=3,rows=3,transparent=False,depth=.142,dark=False):
    m=charcoal if dark else frame
    pane=tint if transparent else rng.choice(opaque)
    if transparent and dark:pane=glass
    l=x-w/2;r=x+w/2;d=depth
    b.quad([(l,d,z0),(r,d,z0),(r,d,z1),(l,d,z1)],pane)
    if rise:
        b.quad([(*[x+w*.5*cos(i*pi/24),d,z1+rise*sin(i*pi/24)],) for i in range(25)],pane)
        ring(b,x,z1,w-.108,rise-.055,.066,d-.055,d+.04,m)
    for u in (l+.032,r-.032):
        b.box(u,d-.01,(z0+z1)/2,.073,.105,z1-z0,m)
    for z in (z0+.029,z1-.029):
        b.box(x,d-.02,z,w,.09,.066,m)
    for i in range(1,cols):
        u=l+i*w/cols;zt=z1+rise*sqrt(1-(2*i/cols-1)**2)
        b.box(u,d-.025,(z0+zt)/2,.035 if w<2 else .05,.075,zt-z0,m)
    for j in range(1,rows):
        b.box(x,d-.027,z0+(z1-z0)*j/rows,w,.077,.04,m)
    if rise>.7 and cols>3:
        for a in (pi/4,pi/2,3*pi/4):
            b.pipe((x,d-.07,z1),(x+w/2*cos(a),d-.07,z1+rise*sin(a)),.022,m,8)
    b.box(x,-.028,z0-.037,w+.18,.29,.09,limestone)

def doors(b,x,w,z0,height,opened=False,oak=False):
    z1=z0+height;m=wood if oak else frame
    for s in [-1,1]:
        b.box(x+s*(w/2-.034),.19,(z1+z0)/2,.076,.22,height,m)
    b.box(x,.19,z1-.032,w,.22,.074,m)
    b.box(x,.14,z0+.006,w,.34,.018,nickel)
    for s in [-1,1]:
        a=(s*1.48 if opened else 0)
        u=x+s*(w/2-.082)
        leaf=Batch(b.c,'Door leaf • '+b.name,b.world(u,.131,z0),b.a+a)
        length=w/2-.084;cx=-s*length/2
        for off in (.042,length-.042):
            leaf.box(-s*off,0,height*.5-.044,.084,.055,height-.086,m)
        for z,h in ((.135,.255),(height-.135,.116),(1.,.102)):
            leaf.box(cx,0,z,length,.062,h,m)
        leaf.box(cx,-.033,.112,length,.008,.21,nickel)
        leaf.quad([(cx+v*length*.47,0,z) for v,z in [(-1,.19),(1,.19),(1,height-.15),(-1,height-.15)]],parking_glass if b.c==back else glass)
        for j in [-1,1]:
            leaf.pipe((-s*(length-.123),j*.072,.91),(-s*(length-.123),j*.072,1.32),.015,nickel)
            for z in (.935,1.295):leaf.pipe((-s*(length-.123),0,z),(-s*(length-.123),j*.072,z),.015,nickel)
        door=leaf.finish(.004)
        if opened and b.name.startswith('Arcade /'):
            for f,amt in [(1,0),(139,0),(167,1),(201,1),(240,0)]:
                door.rotation_euler.z=b.a+a*amt
                door.keyframe_insert('rotation_euler',index=2,frame=f)
def head(b,x,w,z,rise,top,ma,d0=0,d1=.35):
    for i in range(24):
        u,v=arch_pt(x,z,w/2,rise,pi*i/24)
        s,t=arch_pt(x,z,w/2,rise,pi*(i+1)/24)
        b.prism([(s,t),(u,v),(u,top),(s,top)],d0,d1,ma)
def block(b,l,r,z0,z1,ma,inner=True,th=.35):
    b.span(l,r,0,th,z0,z1,ma)
    if inner:b.span(l,r,th,th+.009,z0,min(z1,3.52),plaster) if z0>=0 else None
def burrowes_portal(b,x,left,right,w,depth):
    """Main entrance based on Penn State World Campus's 2020 photograph."""
    silver=material('Entry • Silver blue fascia','bccada',.39,.32)
    cast=material('Entry • Raised cast lettering','44495a',.30,.56)
    reveal=material('Entry • Worked limestone','e5d5bd',.67,variation=('cbb99f',7,.004))
    l,r=x-w/2,x+w/2
    for a,d in ((left,l),(r,right)):
        block(b,a,d,0,7.77,ashlar,True,depth)
    head(b,x,w,6.065,1.392,7.77,ashlar,0,depth)
    t=Batch(b.c,'Burrowes | Entrance • rusticated jambs',b.world(x,0,0),b.a)
    for s in (-1,1):
        # Sloping faces carve a recessed horizontal joint between the courses.
        for j in range(11):
            z0,z1=.672*j,.672*(j+1)
            profile=[(-.203,z0+.005),(-.28,z0+.078),(-.28,z1-.078),
                     (-.203,z1-.005),(.002,z1-.005),(.002,z0+.005)]
            u,v=sorted((s*(w/2+.349),s*2.899))
            t.poly([(a,y,z) for a in (u,v) for y,z in profile],
                   [tuple(range(6)),tuple(reversed(range(6,12)))]+
                   [(k,k+6,(k+1)%6+6,(k+1)%6) for k in range(6)],reveal)
        t.box(s*(w/2+.177),-.079,3.034,.356,.186,6.068,limestone)
        for dx,y,d in ((.039,-.14,.062),(.086,-.123,.031),(.315,-.153,.055)):
            t.box(s*(w/2+dx),y,3.034,.037,d,6.068,reveal)
        t.box(s*2.36,-.175,7.52,1.128,.213,.27,limestone)
    for dr,th,front in ((0,.345,-.158),(.039,.044,-.191),(.29,.046,-.19)):
        ring(t,0,6.065,w+dr*2,1.392+dr,th,front,.012,limestone,36)
    t.prism([(-.134,7.392),(.134,7.392),(.174,7.77),(-.174,7.77)],-.23,.01,reveal)
    t.finish(.006)
    # Side lights frame a clear two-metre opening. Both leaves stand open
    # toward the steps, preserving the first-person path through the left half.
    t=Batch(b.c,'Burrowes | White enamel entry and transom',b.world(x,0,0),b.a)
    opening=2.186
    doors(t,0,opening,0,2.242,True,False)
    for s in (-1,1):
        u,v=sorted((s*opening/2,s*w/2))
        t.quad([(u,.175,.056),(v,.175,.056),(v,.175,2.211),(u,.175,2.211)],glass)
        t.box(s*(w/2-.026),.165,1.109,.056,.113,2.218,white)
        t.box((u+v)/2,.162,.068,v-u,.118,.136,frame)
        for z in (.28,1.138,2.032):
            t.box(s*(opening/2-.071),.067,z,.033,.065,.115,nickel)
    # Six overlights, with the substantial vertical divisions at thirds.
    for bottom,top in ((2.223,3.621),(4.487,6.065)):
        if bottom>4:
            t.quad([(-w/2,.226,bottom),(w/2,.226,bottom),(w/2,.226,top),(-w/2,.226,top)],opaque[1])
            t.quad([(w/2*cos(i*pi/36),.226,top+1.392*sin(i*pi/36)) for i in range(37)],opaque[1])
            ring(t,0,top,w-.122,1.331,.066,.085,.186,white,36)
            for j in range(54):
                z=bottom+.042+j*.054
                span=w*sqrt(max(0.,1-(max(0.,z-top)/1.392)**2))
                t.box(0,.211,z,span,.013,.013,slate)
        t.quad([(-w/2,.16,bottom),(w/2,.16,bottom),(w/2,.16,top),(-w/2,.16,top)],tint)
        for j in range(7):
            dx=(j-3)*w/6
            if j in (0,6):dx*=.978
            high=top
            if bottom>4 and 0<j<6:high+=1.392*sqrt(1-(dx*2/w)**2)
            t.box(dx,.12,(bottom+high)/2,.073 if j%2==0 else .023,.082,high-bottom,white)
        for j in range(4):
            t.box(0,.119,bottom+(top-bottom)*j/3,w,.102,.078 if j in (0,3) else .025,white)
    t.box(0,.18,4.054,w,.324,.866,stone)
    t.box(0,-.004,4.063,w-.012,.061,.777,silver)
    for s in (-1,1):
        t.box(s*(w/2-.235),-.042,4.063,.11,.027,.749,silver)
        t.box(s*(w/2-.328),-.036,4.063,.012,.016,.746,alum)
    lettering_obj=t.label('REBER  BUILDING',0,-.055,4.072,w*.681,cast,'bold',.19)
    lettering_obj.data.extrude=.042
    lettering_obj.data.bevel_depth=.003
    # Compact rectangular wall light immediately below the sign.
    t.box(0,-.044,3.477,.357,.218,.25,charcoal)
    t.box(0,-.167,3.47,.302,.039,.177,white)
    t.box(0,-.099,3.605,.389,.242,.037,slate)
    for j in range(-6,7):t.box(j*.021,-.188,3.47,.004,.006,.166,alum)
    t.finish(.003)

def row(b,left,right,centers,style='wing',door=None,depth=.35,main=False):
    arcade=style=='arcade'
    ma=ashlar if arcade else brick
    bounds=[left]+[(x+y)/2 for x,y in zip(centers,centers[1:])]+[right]
    for j,x in enumerate(centers):
        a,e=bounds[j:j+2];isdoor=door==j
        special=(isdoor or (style=='end' and j==2))
        w=2.91 if arcade else 1.74
        if isdoor:w=3.02 if main else (2.42 if arcade else 2.04)
        l=x-w/2;r=x+w/2
        b.span(a,e,0,depth,-3.6,-1.61,stone)
        basewin=main or (style=='south' and j<3)
        if basewin:
            b.span(a,l,0,depth,-1.61,-.57,stone)
            b.span(r,e,0,depth,-1.61,-.57,stone)
            sash(b,x,w,-1.61,-.57,cols=4 if arcade else 3,rows=2)
        else:b.span(a,e,0,depth,-1.61,-.57,stone)
        b.span(a,e,0,depth,-.57,0,stone)
        b.box((a+e)*.5,-.04,-.16,e-a,.14,.19,limestone)
        if style=='passage' and abs(x)<2:
            for p,q in [(a,-1.18),(1.18,e)]:block(b,p,q,0,3.52,plaster)
            block(b,a,e,2.67,7.77,brick,False)
            b.span(a,e,0,depth,7.77,8.60,ma)
            b.span(a,x-.795,0,depth,8.60,10.47,ma)
            b.span(x+.795,e,0,depth,8.60,10.47,ma)
            sash(b,x,1.59,8.60,10.47,cols=2,rows=1)
            b.span(a,e,0,depth,10.47,12.08,ma)
            continue
        if main and isdoor:
            burrowes_portal(b,x,a,e,w,depth)
            b.span(a,e,0,depth,7.77,8.60,ma)
            b.span(a,x-.93,0,depth,8.60,10.47,ma)
            b.span(x+.93,e,0,depth,8.60,10.47,ma)
            sash(b,x,1.86,8.60,10.47,cols=2,rows=1)
            b.span(a,e,0,depth,10.47,12.08,ma)
            continue
        for p,q in [(a,l),(r,e)]:block(b,p,q,0,7.77,ma,True,depth)
        if special and not arcade:
            for s in [-1,1]:b.box(x+s*(w/2+.198),-.028,3.08,.405,.125,6.16,limestone)
        second=6.06 if arcade else (6.15 if special else 6.67)
        rise=1.38 if arcade else (1.00 if special else .36)
        head(b,x,w,second,rise,7.77,ma,0,depth)
        if not arcade:
            if special:ring(b,x,second,w,rise,.405,-.1,.034,limestone)
            else:ring(b,x,second,w,rise,.216,-.024,.02,archbrick,23)
        else:
            ring(b,x,second,w,rise,.175,-.10,.02,limestone)
            ring(b,x,second,w+.35,rise+.175,.042,-.14,.02,limestone)
        if isdoor:
            doors(b,x,w,0,2.38,main,oak=main)
            sash(b,x,w,2.38,3.14,cols=5 if main else 3,rows=1,transparent=True)
            for s in (-1,1):
                u=x+s*(w/2+.55)
                b.box(u,-.12,2.48,.18,.18,.36,charcoal)
                b.box(u,-.228,2.49,.12,.076,.25,lit)
                b.box(u,-.23,2.65,.25,.22,.055,charcoal)
        else:
            block(b,l,r,0,.77,ma,True,depth)
            sash(b,x,w,.77,3.14,cols=5 if arcade else 3,rows=3,transparent=True)
            if not arcade and not special:
                for k in range(-7,8):
                    b.box(x+k*w/15,-.01,3.26,w/15-.009,.047,.228,rng.choice(archbrick))
                b.prism([(x-.11,3.14),(x+.11,3.14),(x+.144,3.48),(x-.144,3.48)],-.055,0,limestone)
        block(b,l,r,3.14,4.59,limestone if special else ma,True,depth)
        if arcade:
            for s in (-1,1):
                b.box(x+s*(w/2+.06),-.038,second/2,.135,.13,second,limestone)
            if not isdoor:
                for k in range(5):
                    b.box(x+(k-2)*w/5,-.033,3.89,w/5-.046,.076,1.14,limestone)
                    b.box(x+(k-2)*w/5,-.082,3.89,w/5-.13,.044,1.02,ashlar)
        sash(b,x,w,4.59,second,rise,cols=5 if arcade else 3,rows=2 if special or arcade else 3)
        if special or arcade:
            b.prism([(x-.126,second+rise-.04),(x+.126,second+rise-.04),
                     (x+.18,second+rise+.336),(x-.18,second+rise+.336)],-.165,.02,limestone)
        if isdoor:
            b.box(x,-.115,3.85,w+.68,.25,.98,limestone)
            b.box(x,-.24,4.35,w+.89,.16,.108,limestone)
            b.label('REBER' if not main else 'REBER  BUILDING',x,-.254,3.91,w*.88,bronze,'serif',.245)
            if main:b.label('MECHANICAL   ENGINEERING',x,-.26,3.62,1.89,navy,'bold',.092)
            xp=x+w/2+.87
            b.box(xp,-.055,1.57,.69,.136,.71,navy)
            b.label('Penn State',xp,-.13,1.78,.48,white,'serif')
            b.box(xp,-.133,1.65,.53,.012,.01,white)
            b.label('Reber',xp,-.13,1.54,.42,white,'bold')
            b.label('Building',xp,-.13,1.38,.42)
        w3=1.86 if arcade else 1.59
        b.span(a,e,0,depth,7.77,8.60,ma)
        b.span(a,x-w3/2,0,depth,8.60,10.47,ma)
        b.span(x+w3/2,e,0,depth,8.60,10.47,ma)
        sash(b,x,w3,8.60,10.47,cols=2,rows=1)
        b.span(a,e,0,depth,10.47,12.08,ma)
    belt(b,left,right)
def belt(b,l,r):
    for z,d,h,m in [(7.73,.15,.094,limestone),(7.88,.269,.23,limestone),(8.035,.4,.11,limestone),
                    (8.129,.422,.086,slate),(12.055,.11,.076,slate)]:
        b.span(l-.074,r+.074,-d,.18,z-h/2,z+h/2,m)
def frontages():
    # Local street facade on -Y. North-west wing at negative X.
    for name,l,r,y0,y1,cy in [('North',-42,-26,.30,25.16,-34.05),('South',25.45,41.94,0,25.42,33.68)]:
        is_n=name=='North'
        for face,yy,sgn in [('west',y0,1),('east',y1,-1)]:
            b=Batch(wing,name+' / '+face,(0,yy,0),0 if sgn==1 else pi)
            centers=sorted(sgn*u for u in (cy-4.4,cy,cy+4.4))
            row(b,min(l*sgn,r*sgn)+.004,max(l*sgn,r*sgn)-.004,centers,'south' if not is_n and sgn==1 else 'wing',
                1 if is_n or sgn<0 else None,main=False)
            b.finish()
        b=Batch(wing,name+' / 5 bays', (l if is_n else r,0,0),-pi/2 if is_n else pi/2)
        if is_n:row(b,-y1+.001,-y0-.001,[-21.98,-17.36,-12.77,-8.08,-3.44],'end')
        else:row(b,y0+.001,y1-.001,[3.36,8.03,12.7,17.35,21.96],'end')
        b.finish()
        b=Batch(wing,name+' / returns',(r if is_n else l,0,0),pi/2 if is_n else -pi/2)
        for u,v in [(y0,3.21),(22.18,y1)]:
            if not is_n:u,v=-v,-u
            b.span(u,v,0,.32,-3.8,0,stone);b.span(u,v,0,.32,0,12.08,brick);belt(b,u,v)
        b.finish()
    c=Batch(hall,'Burrowes Road / central eleven bays',(0,3.2,0))
    row(c,-26,25.45,[i*4.62 for i in range(-5,6)],'arcade',5,main=True)
    for i in range(-5,5):
        u=(i+.5)*4.62
        c.box(u,-.075,3.85,.45,.24,7.7,ashlar)
        c.box(u,-.147,7.44,.71,.25,.22,limestone)
        c.box(u,-.144,.16,.65,.28,.32,limestone)
    c.finish()
    c=Batch(hall,'East wall / above the addition',(0,22.20,0),pi)
    row(c,-25.45,26,[i*4.62 for i in range(-5,6)],'passage')
    c.finish()
    # Parking facade. Four deeply inset semi-circular arches share one red brick
    # wall. The 2018 Street View frames establish the grilles, sidelights and sign.
    lamp_glass=material('Arcade / ribbed diffuser','d6d4be',.34)
    c=Batch(back,'Parking lot / four brick arches',(0,31.78,0),pi)
    centers=(-7.68,-2.56,2.56,7.68)
    w=2.93
    archbase=5.91
    rise=w/2
    facepaint=material('Arcade / silver sash','c9c7b9',.36,.37)
    vent=material('Arcade / shadow in air intake','111817',.49)
    louver=material('Arcade / weathered louvers','595f56',.41,.34)
    panel=material('Arcade / sheet metal','94958a',.53,.15,variation=('7b8276',4,.001))
    glazing=material('Arcade / translucent green-gray panes','889b96',.098,.65)
    spandrel=material('Arcade / blind behind the window','6e8481',.166,.58)
    signmat=material('Arcade / building letters','d9dbcf',.39,.34)
    c.span(-20.88,21.30,0,1.16,-3.9,-.72,stone)
    edge=-20.88
    for x in centers:
        l=x-w/2;r=x+w/2
        c.span(edge,l,0,1.16,-.719,.023,stone)
        c.span(edge,l,0,1.16,.023,8.13,brick)
        edge=r
        head(c,x,w,archbase,rise,8.13,brick,0,1.16)
        # Three radial, mortared bands of brick span the head.
        for j in range(3):
            t=.118*j
            ring(c,x,archbase,w+2*t,rise+t,.118,-.022,.012,stone,56)
            ring(c,x,archbase,w+2*t+.018,rise+t+.009,.098,-.036,.001,archbrick,58+4*j)
        for sign in [-1,1]:
            jamb=Batch(back,'Arcade / running bond return',(-x+sign*w/2,31.21,0),-sign*pi/2)
            jamb.box(0,.011,2.953,1.14,.031,5.888,brick)
            jamb.finish()
    c.span(edge,21.3,0,1.16,-.719,.023,stone)
    c.span(edge,21.3,0,1.16,.023,8.13,brick)
    c.span(-20.88,21.3,0,.28,8.12,9.25,brick)
    for z,y,d,h,m in [(7.97,-.03,.19,.093,limestone),(8.104,-.083,.29,.208,limestone),
                       (8.243,-.152,.398,.085,slate),(9.259,.059,.39,.062,slate)]:
        c.box(.21,y,z,42.41,d,h,m)
    for x in [-11.97,11.97]:
        c.box(x,-.043,4.641,.164,.163,9.24,slate)
        for i in range(6):c.box(x,-.055,.55+1.59*i,.191,.174,.047,bronze)
    for x in [-5.12,5.12]:
        c.box(x,-.089,3.64,.407,.201,.264,slate)
        c.box(x,-.188,3.601,.33,.072,.136,lamp_glass)
        for z in [3.55,3.61,3.67]:c.box(x,-.228,z,.346,.03,.016,slate)
    c.box(0,-.058,3.93,2.03,.109,.505,navy)
    c.label('REBER  BUILDING',0,-.119,3.93,1.78,signmat,'sans',.191)
    c.box(0,-.05,1.036,1.005,.089,.532,navy)
    c.label('Mechanical Engineering',0,-.099,1.173,.865,white,'bold')
    c.label('GURSAHANEY  FAMILY',0,-.099,1.037,.713,white)
    c.label('E-Knowledge Commons',0,-.099,.91,.876,white)
    c.finish()
    for x in centers:
        f=Batch(back,'Arcade / windows and air intakes',(0,30.91,0),pi)
        # Upper and lower levels are separated by a continuous metal spandrel.
        left=x-w/2;right=x+w/2
        f.span(left,right,.109,.21,4.397,archbase,vent)
        f.quad([(x+w/2*cos(i*pi/42),.138,archbase+rise*sin(i*pi/42)) for i in range(43)],vent)
        for i in range(43):
            z=4.419+.068*i
            width=2*sqrt(max(0,(w/2)**2-max(z-archbase,0)**2))
            f.box(x,.078,z,width,.115,.024,louver)
        for dx in [-w/2+.03,-.526,0,.526,w/2-.03]:
            f.box(x+dx,.018,5.151,.076,.14,1.516,facepaint)
        for z in [4.399,5.91]:f.box(x,.018,z,w,.149,.084,facepaint)
        f.box(x,.018,6.64,.082,.14,1.46,facepaint)
        ring(f,x,archbase,w-.156,rise-.078,.078,-.038,.119,facepaint,36)
        f.span(left,right,-.045,.21,3.575,4.375,panel)
        for z in (3.582,4.365):f.box(x,-.07,z,w,.188,.093,facepaint)
        bottom=1.529 if abs(x)<4 else .094
        if abs(x)<4:
            doors(f,x,1.904,-.72,2.255,x<0)
            for s in [-1,1]:
                u=x+s*1.21
                f.quad([(u+dx,.148,z) for dx,z in [(-.23,-.644),(.23,-.644),(.23,1.531),(-.23,1.531)]],parking_glass)
                f.box(u,.12,-.63,.549,.118,.186,facepaint)
                f.box(x+s*1.417,.147,.386,.095,.168,2.23,facepaint)
                f.box(x+s*.96,.134,.386,.07,.159,2.23,facepaint)
            f.box(x,.125,-.729,w,.52,.05,alum)
        else:
            f.span(left,right,-.03,.21,-.72,.094,stone)
            f.box(x,-.041,.059,w+.12,.225,.124,limestone)
        for j in range(3):
            u=x+(j-1)*w/3
            h=3.531-bottom
            f.box(u,.17,bottom+h/2,w/3-.034,.013,h,glazing if j!=1 else spandrel)
            f.box(u,.114,bottom+h/2,.03,.043,h,facepaint)
            for k in range(1,5 if bottom>1 else 9):
                z=bottom+h*k/(5 if bottom>1 else 9)
                f.box(u,.119,z,w/3,.055,.022,facepaint)
        for j in range(4):
            f.box(x+(j-1.5)*(w-.057)/3,.098,(bottom+3.55)/2,.073,.115,3.55-bottom,facepaint)
        for z in [bottom,3.527,(bottom+3.525)/2]:f.box(x,.106,z,w,.118,.085,facepaint)
        f.finish()
    c=Batch(back,'Arcade / infill and roof closure')
    c.span(-20.83,21.26,30.85,31.77,8.12,8.2,slate)
    for x in [-21.30,20.88]:
        t=Batch(back,'East wing / return face',(x,27,0),-pi/2 if x<0 else pi/2)
        t.box(0,.017,4.49,9.57,.06,9.45,brick)
        t.box(0,-.098,8.112,9.79,.224,.235,limestone)
        t.box(0,-.045,8.246,9.87,.38,.072,slate)
        t.finish()
    c.finish()
    c=Batch(back,'Returns / courtyards')
    for l,r in [(-21.30,-20.95),(20.53,20.88)]:
        c.span(l,r,22.2,30.94,-3.3,8.28,stone)
        c.span(l-.13,r+.13,22.2,31,8.07,8.3,limestone)
    for x in [-11.96,11.70]:c.box(x,26.4,1.46,.24,8.4,4.07,plaster)
    c.span(-21.26,20.87,22.2,30.78,3.52,3.82,plaster)
    c.span(-21.26,20.87,22.2,30.94,7.75,7.96,slate)
    c.finish()
    r=Batch(roof,'Flat roofs & rooflights')
    for l,h,u,v in [(-42,-26,.3,25.16),(25.45,41.94,0,25.42),(-26,25.45,3.2,22.20)]:
        r.span(l+.05,h-.05,u+.05,v-.05,11.2014,11.58,slate)
        for z in [3.9624,7.7724]:r.span(l+.28,h-.28,u+.28,v-.28,z-.185,z,stone)
    for x in (-16.05,-3.7,3.7,15.55):
        sz=3.8 if abs(x)<8 else 6.75
        r.box(x,26.43,8.205,sz,5.5,.53,alum)
        r.box(x,26.43,8.50,sz-.17,5.35,.085,opaque[0])
        for i in range(7):r.box(x+sz*(i/6-.5),26.43,8.56,.065,5.5,.08,frame)
        for i in range(5):r.box(x,26.43+(i-2)*1.348,8.56,sz,.064,.08,frame)
    for x in (-37,-27,-16,-5,6,17,28,39):
        for y in (6.8,18.1):
            r.box(x,y,11.695,.78,.78,.26,alum)
            r.pipe((x,y,11.8),(x,y,12.12),.22,slate)
            r.pipe((x,y,12.09),(x,y,12.18),.31,alum)
    r.finish(.012)
def grade(x,y):
    street=max(-2.9,min(-.40,-2.04-.046*x))
    k=min(1,max(0,(y-2)/23))
    return (1-k)*street-.72*k

def paving():
    b=Batch(pave,'Grading / Burrowes to alumni lot')
    def patch(x0,x1,y0,y1,mat,h=0,slope=0):
        b.quad([(x,y+x*slope,grade(x,y+x*slope)+h) for x,y in
               [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]],mat)
        if mat==pavement or (mat==tarmac and slope):
            for y,s in ((y0,1),(y1,-1)):
                u=y+x0*slope
                v=y+x1*slope
                pts=[(x0,u,grade(x0,u)+h-.16),(x1,v,grade(x1,v)+h-.16),
                     (x1,v,grade(x1,v)+h),(x0,u,grade(x0,u)+h)]
                b.quad(pts if s==1 else pts[::-1],stone)
    for x in range(-120,120,2):
        for y in [-130,-28,-12,2,*range(4,26,2),25,37,170]:
            if y==170:continue
            z={-130:-28,-28:-12,-12:2,24:25,25:37,37:170}.get(y,y+2)
            patch(x,x+2,y,z,grass,-.052)
        patch(x,x+2,-21.4,-12.6,tarmac,.007,.067)
        for y in [-21.51,-12.51]:
            patch(x,x+2,y-.12,y+.12,pavement,.08,.067)
        for y in [-10,-8.81,-23.6]:
            patch(x,x+1.985,y,y+1.18,pavement,.056,.067)
        if x%6==0:patch(x,x+2,-17.05,-16.95,limestone,.024,.067)
        for y in [.05,-.14]:
            patch(x,x+2,-17+y,-16.935+y,gold,.03,.067)
    for x in range(-46,45,2):
        patch(x,x+1.99,30.63,34,pavement,.004)
        patch(x,x+2,34,72,tarmac,.012)
        if x%10==0:
            for i in range(4):
                for y in (34.4,46,51.5,64.5):patch(x+i*2.5,x+i*2.5+.082,y,y+5,frame,.024)
    for y in range(-14,72):
        patch(44,51,y,y+1,tarmac,.015)
        patch(42.12,44,y,y+.994,pavement,.065)
        patch(-50.18,-47.83,y,y+.994,pavement,.065)
        patch(-65,-56,y,y+1,tarmac,.011)
    for x in range(-49,43,2):
        patch(x,x+1.98,27.4,29.26,pavement,.026)
    for x in range(-50,-35):
        patch(x,x+.994,-2.37,-.56,pavement,.038)
    for x in range(-24,24):
        patch(x,x+1,-.75,3.23,bark,-.016)
    for l,r in [(-42,-35.6),(-32.4,-25.9),(25.4,42)]:
        patch(l,r,-1.07,.34,bark,.025)
    for i in range(5):
        patch(-2.09,2.09,-9.24+i,-8.244+i,pavement,.084)
    b.finish()
    def stairs(name,x,y,w,count,direction=1,flat=1.18,split=0,extra=0):
        t=Batch(pave,name,(x,y,0),0 if direction==1 else pi)
        h=-grade(x,y)/count
        def distance(i):return flat+i*.342+(extra if split and i>=split else 0)
        for i in range(count+1):
            l=0 if i==0 else distance(i-1)
            r=distance(i)
            z=-h*i
            t.span(-w/2,w/2,-r,-l,z-3.5,z,pavement)
            t.box(0,-r,z-.036,w+.06,.09,.083,limestone)
            if i!=count:t.box(0,-r+.03,z+.002,w-.11,.057,.012,slate)
            for s in (-1,1):
                X=s*(w/2+.16)
                t.span(X-.19,X+.19,-r,-l,z-3.3,z+.34,stone)
                t.span(X-.215,X+.215,-r,-l,z+.34,z+.408,limestone)
        for sign in ([-1,0,1] if w>3.25 else [-1,1]):
            X=sign*(w/2-.085)
            pts=[(.16,.95),(flat-.17,.95)]
            if split:pts.extend([(distance(split)-extra,-h*split+.95),(distance(split),-h*split+.95)])
            pts.extend([(distance(count),.95-h*count),(distance(count)+.31,.95-h*count)])
            for (u,z),(v,g) in zip(pts,pts[1:]):
                for dz in (0,-.36):t.pipe((X,-u,z+dz),(X,-v,g+dz),.031 if dz==0 else .018,nickel)
                for i in range(max(1,math.ceil((v-u)/1.12))):
                    f=i/max(1,math.ceil((v-u)/1.12));Y=-u-f*(v-u);Z=z+f*(g-z)
                    t.pipe((X,Y,Z-1.06),(X,Y,Z),.023,nickel)
            Y=-pts[-1][0]
            t.pipe((X,Y,pts[-1][1]-.37),(X,Y,pts[-1][1]),.029,nickel)
        t.finish(.009)
    stairs('Burrowes / stone steps',0,3.2,3.67,12,1,1.42,4,1.96)
    stairs('Reber 135 / stoop',-34.05,.30,2.64,3,1,1.43)
    for x,y in [(-34.05,25.16),(33.68,25.42)]:stairs('East / steps',x,y,2.59,4,-1,1.34)
    b=Batch(pave,'Back walkway')
    for i in range(13):
        b.span(.061,2.437,34+i*1.511,35.5+i*1.511,-.87,-.689,pavement)
    for x1,x2 in [(-40,0),(2.5,40)]:
        b.span(x1,x2,34.0,34.442,-.87,-.65,grass)
        b.span(x1,x2,34.442,34.561,-.87,-.62,pavement)
    for i in range(32):
        for j in range(12):b.box(.28+i*.061,34.017+j*.05,-.684,.02,.02,.022,stone)
    b.span(-21.30,20.88,30.52,34,-1,-.7102,pavement)
    b.span(-35.6,-32.5,25.13,29,-1,-.71,pavement)
    b.span(32.1,35.1,25.36,29,-1,-.71,pavement)
    b.finish()
def garden():
    from vegetation import plant
    def tree(k,x,y,h):
        plant(k,(x,y,grade(x,y)-.085),h,rng.randint(1,15000),land)
    for x,y,h in [(-44.6,16.2,9.4),(-45.1,2.9,7.5),(-20,-5.3,7.7),(24.3,-4,8.1),
                  (39,-4,7.4),(-26.5,31.46,7.3),(40,31,6.3)]:
        tree('blossom',x,y,h)
    for x,y,h in [(-31.9,-6.55,13.4),(-52.9,-3,17),(33,-5,15.4),(-51.8,11.13,12.1),(48.3,-8,13),
                   (2,53,13),(-31,51,12),(33,51,12),(-82,-24,14),(56,-31,15)]:
        tree('maple',x,y,h)
    for x,y in [(-39,-1),(-29,-1),(-24,1),(-6,1.16),(7,1),(16,.7),(28,-1),(37,-.7),
                (-43,21),(-40,26),(38,26),(33,32),(-23,26)]:
        tree('pine',x,y,rng.uniform(6.45,7.4) if abs(x) in (6,7) else rng.uniform(2.5,4.4))
    for x in range(-41,42):
        if abs(x)<3 or abs(x+34)<2:continue
        y=1.45 if abs(x)<25 else -.42
        tree('shrub',x+rng.uniform(-.24,.24),y+rng.uniform(-.46,.46),rng.uniform(.78,1.59))
    for x in range(62,97,4):
        tree('maple',x,rng.uniform(-20,-9),rng.uniform(9,15))
    for side in (-1,1):
        for k in range(20):
            x=side*(42.5+rng.random()*.45+(.86 if side<0 and k<10 else 0.))
            tree('shrub',x,k*1.18+1,rng.uniform(1,1.8))
    for k in range(43):
        t=2*pi*k/43
        tree('maple',rng.uniform(101,114)*cos(t),15+rng.uniform(105,117)*sin(t),rng.uniform(11,23))
def furniture():
    for x,y in [(-42,-10.75),(-16,-9.8),(18,-8.03),(38,-7.16),(-44.4,26.5),(27,32),(-26,32)]:
        t=Batch(props,'Walkway light',(x,y,grade(x,y)))
        t.pipe((0,0,-.12),(0,0,.32),.145,charcoal,16)
        t.pipe((0,0,.2),(0,0,5.58),.076,charcoal,12,.048)
        t.box(0,-.22,5.5,.119,.5,.1,charcoal)
        t.box(0,-.59,5.5,.357,.57,.145,charcoal)
        t.box(0,-.59,5.42,.3,.51,.027,white)
        t.finish(.014)
    for x,y in [(-12,-5.42),(12,-4.6),(-30,30),(30,30)]:
        t=Batch(props,'Bench',(x,y,grade(x,y)))
        for s in (-1,1):
            for yy in (-.22,.22):t.box(s*.82,yy,.19,.085,.095,.56,charcoal)
            t.box(s*.82,.22,.6,.063,.065,.6,charcoal)
            t.box(s*.82,0,.41,.1,.64,.069,charcoal)
        for i in range(6):t.box(0,-.25+i*.089,.47,2,.077,.046,wood)
        for i in range(3):t.box(0,.181,.629+i*.105,2,.042,.085,wood)
        t.finish(.01)
    s=Batch(props,'Reber Building / campus sign',(5.1,-5.2,grade(5.1,-5.2)),-.13)
    for x in [-.88,.88]:s.box(x,0,.765,.104,.103,1.74,slate)
    s.box(0,0,1.15,2,.13,.978,navy)
    s.box(0,-.068,.977,1.84,.014,.016,frame)
    s.label('Reber Building',0,-.079,1.31,1.62,white,'bold',.19)
    s.label('Penn State',-.407,-.079,.813,.87,white,'serif',.135)
    s.finish(.009)

def sunshine():
    # Approximate NOAA solar equations. Local X bearing 135 deg. Day 112, EDT.
    sun=bpy.data.lights.new('Spring sun / University Park','SUN')
    sun.angle=radians(3.28)
    ob=put('Sun  •  22 April',sun,rig)
    ob.location=(0,-5,32)
    def pose(hr,f):
        g=2*pi/365*(111+(hr-12)/24)
        eq=229.18*(.000075+.001868*cos(g)-.032077*sin(g)-.014615*cos(2*g)-.040849*sin(2*g))
        dec=.006918-.399912*cos(g)+.070257*sin(g)-.006758*cos(2*g)+.000907*sin(2*g)-.002697*cos(3*g)+.00148*sin(3*g)
        ha=radians(hr*15+eq/4-77.86443+60-180);lat=radians(40.79347)
        n=cos(lat)*sin(dec)-sin(lat)*cos(dec)*cos(ha);e=-cos(dec)*sin(ha)
        z=sin(lat)*sin(dec)+cos(lat)*cos(dec)*cos(ha)
        direction=Vector(((e-n)/sqrt(2),(e+n)/sqrt(2),z))
        ob.rotation_euler=(math.acos(z),0,atan2(direction.x,-direction.y))
        ob.keyframe_insert('rotation_euler',frame=f)
        sun.color=(1,.72+.19*z,.49+.32*z)
        sun.energy=(1.61 if f<865 else 5.35)*max(.05,z)**.33
        for key in ['color','energy']:sun.keyframe_insert(key,frame=f)
    pose(8.52,1);pose(8.52,864)
    for i in range(21):pose(8+i/2,865+12*i)
    world=bpy.data.worlds.new('Soft blue / Happy Valley')
    sc.world=world;world.use_nodes=True
    t=world.node_tree
    n=t.nodes
    link=t.links.new
    bg=n.get('Background')
    env=n.new('ShaderNodeTexEnvironment')
    env.image=packed_assets.image('sky.hdr')
    env.location=(-765,190)
    # Keep sky and glazing detail. The keyed sun determines the direct light.
    sky=n.new('ShaderNodeVectorMath');sky.operation='SCALE'
    sky.inputs['Scale'].default_value=1.92
    sky.location=(-458,208)
    link(env.outputs['Color'],sky.inputs[0])
    glossy=n.new('ShaderNodeLightPath');glossy.location=(-650,-170)
    select=n.new('ShaderNodeMath');select.operation='MAXIMUM';select.location=(-385,-150)
    link(glossy.outputs['Is Camera Ray'],select.inputs[0]);link(glossy.outputs['Is Glossy Ray'],select.inputs[1])
    cap=n.new('ShaderNodeVectorMath');cap.operation='MINIMUM';cap.inputs[1].default_value=(6.,6.,6.);cap.location=(-230,219)
    link(sky.outputs[0],cap.inputs[0])
    mix=n.new('ShaderNodeMixRGB');mix.location=(10,135)
    mix.inputs[1].default_value=(.686,.759,.851,1)
    link(select.outputs[0],mix.inputs[0]);link(cap.outputs[0],mix.inputs[2]);link(mix.outputs[0],bg.inputs['Color'])
    bg.location=(231,200);n.get('World Output').location=(512,180)
def cam(name,xyz,aim,lens=32,shift=0):
    data=bpy.data.cameras.new(name);o=put(name,data,rig);data.lens=lens;data.clip_start=.03;data.clip_end=450
    data.passepartout_alpha=1;data.shift_y=shift
    o.location=xyz;o.rotation_euler=(Vector(aim)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
    return o
def floor_plan():
    b=Batch(public,'First floor / structure')
    for l,r,u,v in [(-42,-26,.33,25.14),(25.45,41.93,.06,25.4),(-26,25.45,3.2,22.17)]:
        b.span(l+.092,r-.092,u+.097,v-.097,-.25,-.008,tile)
        b.span(l+.09,r-.09,u+.092,v-.086,3.52,3.70,plaster)
    b.span(-41.68,-26.35,.6,10.97,-.01,0,carpet)
    b.span(-41.66,2.12,11,13.90,-.009,0,tile)
    b.span(-2.02,2.12,3.45,22.25,-.008,.001,tile)
    # Striped carpet tiles. Long dimension changes direction in alternating squares.
    shades=[material('Commons / woven stripe '+str(i),h,.84,variation=('353b42',45,.002))
            for i,h in enumerate(['656363','5e6972','766f66','484d51','494e59','4e6468','616268','706d63'])]
    for i in range(26):
        for j in range(21):
            for k in range(7):
                x=2.13+i*.9;y=3.47+j*.9
                x0=x+(0 if (i+j)%2 else k*.9/7);y0=y+(k*.9/7 if (i+j)%2 else 0)
                x1=min(25.38,x0+(.9 if (i+j)%2 else .9/7));y1=min(21.9,y0+(.9/7 if (i+j)%2 else .9))
                if x0<x1 and y0<y1:b.quad([(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)],rng.choice(shades))
    # Setback behind 135 and corridor partitions, with a full-width doorway.
    for l,r in [(-41.68,-35.325),(-32.775,-26.34)]:
        b.span(l,r,10.95,11.15,0,3.52,plaster)
        b.span(l,r,11.14,11.18,0,.115,vinyl)
    b.span(-35.325,-32.775,10.95,11.15,2.45,3.52,plaster)
    b.span(-26.4,-26.10,.61,10.96,0,3.52,plaster)
    for x in [-35.325,-32.775]:
        b.box(x,11.05,1.19,.114,.24,2.39,wood)
    b.box(-34.05,11.05,2.419,2.68,.25,.122,wood)
    b.box(-34.05,11.065,.007,2.58,.243,.014,nickel)
    # Doors fold flat against the corridor face.
    for s in [-1,1]:
        u=-34.05+s*1.99
        b.box(u,11.355,1.169,1.223,.075,2.31,wood)
        b.box(u,11.397,.166,1.18,.018,.29,nickel)
        for k in (-.45,.45):b.box(u+k,11.432,.933,.106,.071,.115,alum)
        b.pipe((u-.49*s,11.455,.933),(u+.49*s,11.455,.933),.026,nickel)
    # At 135 the main passage turns towards the stair on the parking side.
    b.span(-41.68,-35.325,11.15,13.86,0,3.52,plaster)
    b.span(-35.33,-32.77,13.75,24.85,-.009,0,tile)
    b.span(-35.53,-35.325,13.81,24.81,0,3.52,plaster)
    b.span(-32.775,-32.59,13.85,21.85,0,3.52,plaster)
    b.span(-32.775,-1.8,13.85,14.03,0,3.52,plaster)
    b.span(-32.775,-1.8,13.83,13.87,0,.115,vinyl)
    b.span(-2.04,-1.83,3.53,11.14,0,3.52,plaster)
    b.span(-2.04,-1.83,13.85,21.91,0,3.52,plaster)
    for a,d in [(3.53,11.14),(13.85,21.91)]:b.span(-1.85,-1.79,a,d,0,.136,vinyl)
    b.span(-26.34,-1.91,10.96,11.15,0,3.52,plaster)
    b.span(-26.34,-1.91,11.13,11.168,0,.115,vinyl)
    b.span(25.35,25.55,3.53,11.15,0,3.52,plaster)
    b.span(25.35,25.55,13.85,21.91,0,3.52,plaster)
    b.span(25.35,25.55,11.15,13.85,2.58,3.52,navy)
    for y in (11.06,13.92):b.box(32.1,y,1.77,13.4,.185,3.54,plaster)
    b.span(38.65,38.87,11,14,0,3.52,plaster)
    for x in [-26,-19,-12,-5,31.5,36.6]:
        b.box(x,17.91,1.76,.15,7.76,3.52,plaster)
    for x in [-22,-17.6,-13,-8.5,-4.2]:
        b.box(x,7.36,1.76,.146,7.22,3.52,plaster)
    b.span(-1.82,2.06,21.78,22.28,-.121,.004,tile)
    b.span(-1.86,-1.18,21.80,22.25,0,3.52,plaster)
    b.span(1.18,2.15,21.80,22.25,0,3.52,plaster)
    for x in (-1.18,1.18):b.box(x,21.83,1.33,.084,.32,2.66,alum)
    b.box(0,21.9,2.676,2.4,.38,.092,alum)
    for y0,y1,n in [(3.53,11.14,6),(13.85,18.45,4),(20.45,21.84,1)]:
        b.span(1.97,2.15,y0,y1,0,.41,wood)
        b.span(1.97,2.15,y0,y1,2.72,3.52,navy)
        b.quad([(2.04,y0,.39),(2.04,y1,.39),(2.04,y1,2.77),(2.04,y0,2.77)],glass)
        for j in range(n+1):
            b.box(2.056,y0+j*(y1-y0)/n,1.558,.145,.057,2.39,alum)
        for z in (.42,2.36,2.725):b.box(2.048,(y0+y1)/2,z,.15,y1-y0,.063,alum)
        for z in (.997,1.13):b.box(2.042,(y0+y1)/2,z,.01,y1-y0,.022,frame)
    for a,d in [(11.14,13.85),(18.45,20.45)]:
        b.span(1.97,2.15,a,d,2.72,3.52,navy)
        b.box(2.055,(a+d)*.5,.005,.195,d-a,.015,alum)
    b.span(-1.31,1.31,3.42,6.77,.001,.013,runner)
    for x0 in (-1.72,1.64):b.box(x0,12.51,.012,.125,18.14,.023,vinyl)
    b.finish()
    # Concealed grid down the long corridor, exposed pipes in the entrance hall.
    t=Batch(public,'Ceiling grid & light troughs')
    for l,r in [(25.4,38.65)]:
        for i in range(math.floor((r-l)/.61)+1):
            t.box(l+i*.61,12.50,3.057,.019,2.73,.022,alum)
        for j in range(5):t.box((l+r)/2,11.28+j*.61,3.057,r-l,.019,.022,alum)
        t.span(l,r,11.145,13.85,3.062,3.132,plaster)
        count=round((r-l)/3.34)
        for i in range(count):
            x=l+(i+.5)*(r-l)/count
            t.box(x,12.5,3.027,1.22,.59,.066,frame)
            t.box(x,12.50,2.989,1.18,.55,.019,lit)
            for j in range(-3,4):t.box(x+j*.151,12.50,2.971,.011,.545,.025,alum)
            area('Corridor / overhead', (x,12.5,2.94),1.18,56,ratio=.52)
    for x,r in [(-1.45,.102),(-1.18,.054),(-.97,.045),(.86,.054),(1.32,.16)]:
        t.pipe((x,3.63,3.239),(x,21.9,3.239),r,frame)
        for y in range(4,22,2):
            t.pipe((x,y,3.239),(x,y+.061,3.239),r+.013,alum)
    for y in [5.22,8.41,11.65,15.05,18.52,21.09]:
        t.box(.04,y,3.012,1.7,.177,.11,white)
        t.box(.04,y,2.952,1.66,.156,.017,lit)
        area('Entrance / pendant',(.04,y,2.91),1.93,79,ratio=.25)
        for x in [-.62,.62]:t.pipe((x,y,3.04),(x,y,3.55),.006,nickel)
    t.finish()
def wayfinding():
    import hallway
    hallway.furnish(sys.modules[__name__])
    for x,y,z,a in [(0,3.62,2.542,pi),(25.23,12.5,2.76,-pi/2),(0,21.72,2.787,0)]:
        t=Batch(public,'Exit',(x,y,z),a)
        t.box(0,0,0,.425,.088,.21,vinyl)
        t.label('EXIT',0,-.053,0,.348,exitlit,'bold')
        t.finish()
    t=Batch(public,'E-Knowledge Commons signage',(1.92,12.5,0),-pi/2)
    t.label('GURSAHANEY  FAMILY',0,-.012,3.22,1.98,frame,'bold',.11)
    t.label('E-Knowledge Commons',0,-.012,2.98,3.48,white,'bold',.213)
def interiors():
    floor_plan()
    wayfinding()
    student_life()

def student_life():
    t=Batch(public,'Drinking fountain & fire cabinet',(-1.80,6.69,0),pi/2)
    t.box(0,-.088,.935,.672,.169,1.05,nickel)
    t.box(0,-.177,1.093,.528,.03,.566,slate)
    t.box(0,-.319,.736,.59,.511,.25,alum)
    t.box(0,-.328,.874,.615,.548,.05,nickel)
    t.box(0,-.329,.897,.502,.399,.016,slate)
    t.pipe((-.203,-.512,.888),(-.203,-.512,.956),.026,nickel)
    t.box(0,-.255,1.382,.55,.222,.108,nickel)
    t.box(0,-.372,1.382,.3,.022,.067,navy)
    t.box(-.87,-.052,1.28,.542,.144,.793,alum)
    t.box(-.87,-.129,1.28,.448,.016,.702,charcoal)
    t.pipe((-.87,-.15,1.039),(-.87,-.15,1.437),.113,red,24)
    t.box(-.87,-.203,1.237,.181,.14,.104,frame)
    t.pipe((-.87,-.15,1.446),(-.87,-.15,1.566),.035,nickel)
    t.box(-.871,-.154,1.572,.218,.042,.043,slate)
    t.finish(.013)
    t=Batch(lob,'Lobby • threshold')
    t.span(-1.227,1.227,22.232,22.314,2.653,3.52,plaster)
    for x in [-1.185,1.185]:t.box(x,22.073,1.312,.084,.584,2.628,frame)
    t.box(0,22.062,2.644,2.415,.568,.088,frame)
    t.box(0,22.372,2.65,2.396,.06,.075,frame)
    bluewall=material('Lobby | sky blue painted wall','61aecb',.58,variation=('61a9c5',60,.00035))
    for a,d in [(-2.762,-1.227),(1.227,5.23)]:
        t.span(a,d,22.409,22.437,.102,3.52,bluewall)
        t.span(a,d,22.412,22.446,.001,.102,alum)
    for x in (-1.96,1.88,4.741):
        t.box(x,22.455,1.29,.089,.035,.118,white)
        t.box(x,22.475,1.29,.034,.012,.05,frame)
    t.box(1.803,22.517,2.32,.185,.165,.143,slate)
    t.pipe((1.803,22.529,2.23),(1.803,22.529,2.179),.062,charcoal)
    for x in (-1.18,1.18):
        t.box(x,22.369,1.31,.084,.091,2.611,frame)
    t.finish()
    for l,r in [(-2.18,-1.785),(1.964,2.18)]:
        t=Batch(public,'Corridor reveal')
        for y in (11.095,13.92):
            t.box((l+r)/2,y,1.755,r-l,.214,3.51,plaster)
        t.finish()
def context():
    # Lot sign, raised pedestrian crossing, and tree wells.
    t=Batch(props,'Parking / accessible bay',(-.38,34.124,-.72),pi)
    t.pipe((0,0,0),(0,0,1.91),.029,alum,8)
    t.box(0,0,1.59,.461,.043,.632,frame)
    t.box(0,-.023,1.488,.357,.008,.303,blue)
    t.label('RESERVED',0,-.028,1.805,.372,navy,'bold')
    t.label('PARKING',0,-.028,1.704,.339,navy,'bold')
    for j in range(17):
        a,b=j*.246+.76,(j+1)*.246+.76
        t.pipe((.084*cos(a)-.022,-.032,1.46+.082*sin(a)),(.084*cos(b)-.022,-.032,1.46+.082*sin(b)),.009,white,6)
    t.pipe((-.024,-.032,1.586),(-.024,-.045,1.586),.021,white,12)
    for p,q in [((-.024,1.556),(-.004,1.47)),((0,1.47),(.068,1.47)),((.068,1.47),(.103,1.409))]:
        t.pipe((p[0],-.038,p[1]),(q[0],-.038,q[1]),.01,white,6)
    t.finish()
    # Distant, simplified background buildings to avoid blank windows and horizons.
    b=Batch(pave,'Campus beyond / massing only')
    for x,y,w,d,h in [(-22,91,41,16,12),(18,94,28,19,9),(69,57,14,101,12),
                       (-86,19,27,71,17),(87,-37,17,51,14),(-97,-45,24,29,13)]:
        b.box(x,y,h*.5-2,w,d,h+3,stone)
        b.box(x,y,h-.38,w+.32,d+.32,.223,limestone)
        for i in range(int(h/3.7)):
            z=i*3.7+1
            for s in (-1,1):
                b.box(x,y+s*(d/2+.04),z,w-.8,.11,1.71,opaque[1])
                b.box(x+s*(w/2+.04),y,z,.11,d-.8,1.71,opaque[2])
                for v in range(-int(w/2)+1,int(w/2),3):
                    b.box(x+v,y+s*(d/2+.11),z,.32,.1,1.81,limestone)
                for v in range(-int(d/2)+1,int(d/2),3):
                    b.box(x+s*(w/2+.11),y+v,z,.1,.32,1.81,limestone)
    b.finish()
    from vegetation import plant
    for i in range(55):
        x=rng.uniform(-79,80);y=rng.uniform(74,81)
        if i%3==1:x,y=rng.choice((-1,1))*rng.uniform(58,63),rng.uniform(-13,64)
        elif i%3==2:x,y=rng.uniform(-39,58),rng.uniform(-43,-31)
        if (x<3 and y<0 and x< -10) or (y<0 and x<13):continue
        plant('maple',(x,y,grade(x,y)-.11),rng.uniform(9,21),rng.randint(0,3000),land)

def photography():
    sc.frame_start=1
    sc.frame_end=1105
    def cut(title,f,lens,poses):
        c=cam(title,*poses[0][1:3],lens)
        mark=sc.timeline_markers.new(title,frame=f);mark.camera=c
        for key,place,look in poses:
            c.location=place
            v=Vector(look)-Vector(place)
            pitch=pi/2+atan2(v.z,math.hypot(v.x,v.y))
            yaw=atan2(-v.x,v.y)
            if key!=f:
                yaw+=round((c.rotation_euler.z-yaw)/(2*pi))*2*pi
            c.rotation_euler=(pitch,0,yaw)
            if len(poses)>1:
                c.keyframe_insert('location',frame=key)
                c.keyframe_insert('rotation_euler',frame=key)
        if c.animation_data:
            for fc in c.animation_data.action.fcurves:
                for k in fc.keyframe_points:
                    k.interpolation='BEZIER'
                    k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
            # Very small gait motion on travelling shots, with no tilt or blur.
            if f in (81,223,461,535):
                for fc in c.animation_data.action.fcurves:
                    if fc.data_path!='location' or fc.array_index!=2:continue
                    end=poses[-1][0]
                    steps=[(k,fc.evaluate(k)+.0081*sin(2*pi*(k-3)/13.72)*min(1,(k-f)/6,(end-k)/6))
                           for k in range(f+2,end,2)]
                    for k,v in steps:fc.keyframe_points.insert(k,v,options={'FAST'})
                    fc.update()
        return c
    opening=cut('01   Alumni lot',1,15.91,[
        (1,(-4.35,43.98,1.987),(3.05,30.87,3.14)),
        (80,(.76,41.49,1.13),(1.25,31.24,2.54))])
    cut('02   Reber  /  east doors',81,21,[
        (81,(1.27,39.5,.927),(1.65,31.46,1.786)),
        (131,(1.42,35.42,.915),(2.15,30.38,1.091)),
        (160,(2.28,32.923,.93),(2.43,29.4,1.023)),
        (187,(2.51,30.73,.94),(1.96,26.29,1.084)),
        (222,(1.64,27.76,.94),(.83,23.29,1.58))])
    cut('03   Lobby steps',223,21,[
        (223,(1.64,27.74,.94),(.83,23.29,1.58)),
        (235,(1.388,26.918,1.013),(-.254,22.438,1.57)),
        (245,(1.145,26.148,1.292),(-2.704,23.452,1.476)),
        (257,(.776,25.376,1.585),(-5.215,24.537,1.37))])
    cut('03b   Right from parking  /  120',258,18.6,[
        (258,(-3.45,23.193,1.585),(-8.39,25.783,1.266)),
        (311,(-4.603,23.603,1.536),(-8.791,26.426,1.14))])
    cut('04   Left from parking  /  119',312,19.3,[
        (312,(5.459,23.21,1.583),(9.455,25.844,1.213)),
        (366,(5.754,24.101,1.552),(9.056,26.916,1.127))])
    cut('05   Study break  /  photo view',367,28,[
        (367,(23.68,5.85,1.54),(7,13.63,1.49)),(415,(23.39,5.69,1.52),(7,13.64,1.52))])
    cut('06   Commons  /  tables',416,24,[
        (416,(3.14,11.38,1.54),(10.6,16,1.34)),(460,(3.25,11.03,1.55),(11.2,14.3,1.32))])
    cut('07   On the way to 135',461,25,[
        (461,(-23.95,12.83,1.575),(-34.7,12.25,1.51)),
        (496,(-25.98,12.722,1.571),(-34.54,12.05,1.49)),
        (534,(-28.27,12.465,1.594),(-34,11.64,1.579))])
    cut('08   Open door',535,20,[
        (535,(-29.935,12.535,1.6),(-34.19,11.02,1.54)),
        (571,(-33.52,12.31,1.61),(-35.35,8.19,1.39)),
        (605,(-34.06,10.32,1.64),(-37.57,5.93,1.39))])
    cut('09   Before class',606,25,[
        (606,(-30.24,9.007,1.65),(-39.6,5.8,1.36)),(648,(-30.38,8.44,1.57),(-39.93,5.68,1.42))])
    cut('10   Fourth row',649,23,[
        (649,(-34.27,5.94,1.54),(-41.3,5.8,1.55)),(688,(-34.27,5.94,1.199),(-41.3,5.77,1.46)),
        (720,(-34.258,5.934,1.23),(-41.3,5.707,1.646)),
        (747,(-34.288,5.920,1.246),(-41.3,5.741,1.769)),
        (775,(-34.306,5.906,1.251),(-41.3,5.907,1.805))])
    cut('11   Following the lecture',776,39,[
        (776,(-34.561,5.643,1.361),(-41.3,6.182,1.968)),
        (814,(-34.549,5.731,1.345),(-41.3,6.44,1.938)),
        (864,(-34.548,5.769,1.334),(-41.3,6.646,1.922))])
    sc.timeline_markers.new('Slide 6   /   Displacement',frame=721)
    cut('12   April sunlight  •  08:00 EDT',865,25,[
        (865,(-31,-60,18.2),(-3.9,6.2,3.2))])
    for hr in range(10,19,2):
        sc.timeline_markers.new('%02d:00 EDT'%hr,frame=865+24*(hr-8))
    cam('Still   •   Conference view',(-36.015,5.725,1.277),(-41.3,6.925,1.88),28.5)
    cam('Still   •   Lab I',(-5.319,30.036,1.568),(-8.529,25.88,1.094),20.8)
    cam('Still   •   Lab II',(5.628,30.083,1.535),(8.895,25.292,1.1),20.3)
    cam('Still   •   119 number',(4.251,24.06,1.503),(7.592,24.396,1.221),25)
    cam('Still   •   120 number',(-1.974,24.558,1.51),(-6.891,23.92,1.159),25)
    cam('Still   •   Along the lot',(4.22,40.68,1.585),(-8.43,32.20,1.83),15.8)
    cam('Still   •   Parking elevation',(0,46.02,1.83),(0,30.97,3.54),20.4)
    cam('Still   •   Burrowes Road',(-54.1,-25.85,2.9),(-29.8,4.4,4.78),27)
    cam('Still   •   West steps',(-.42,-7.24,1.14),(0,3.25,3.46),32)
    cam('Still   •   North corner',(-56.84,41.88,1.72),(-34.8,21.3,5.8),28)
    cam('Still   •   Street',(-18.7,-18.42,.36),(-2.7,2.04,4.01),24)
    cam('Still   •   Rear entry',(-1.42,24.48,1.58),(1.08,30.63,.814),28)
    cam('Still   •   Commons',(23.9,11.6,1.63),(9,13.6,1.36),23)
    cam('Still   •   View out',(0,11.9,1.62),(0,3,1.65),21)
    sc.camera=opening
    sc.frame_set(1)
    sc['Location']='University Park, PA  |  40.79347 N, 77.86443 W'
    sc['Coordinates']='Local +X SE, +Y NE, Z=0 at first floor. Approximate.'
    sc['Tour']='1-720 • spring semester | 721-864 • vibrations | 865-1105 • Apr 22, 08-18 EDT'
    sc['Sources']='See the text block START HERE and README.md'
    sc.sync_mode='FRAME_DROP'
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_perspective='CAMERA'
            space.region_3d.view_camera_zoom=9
            space.region_3d.view_distance=19
            space.region_3d.view_location=(0,5,3)
            space.clip_start=.035
            space.clip_end=600
            space.overlay.show_overlays=False
            space.shading.type='SOLID'
            space.shading.color_type='MATERIAL'
            space.shading.light='STUDIO'
            space.shading.studio_light='paint.sl'
            space.shading.show_cavity=True
            space.shading.cavity_type='WORLD'
            space.shading.curvature_ridge_factor=.55
            space.shading.curvature_valley_factor=.67
            space.shading.show_specular_highlight=True
            space.shading.background_type='VIEWPORT'
            space.shading.background_color=(.41,.59,.74)
        if area.type=='PROPERTIES':area.spaces.active.context='SCENE'

def free_view():
    # A separate perspective viewport keeps the shot cameras safe while walking.
    screen=bpy.data.screens.get('Modeling')
    work=bpy.data.workspaces.get('Modeling')
    if not (work and screen):return
    work.name=screen.name='Walk   /   Reber'
    for area in screen.areas:
        if area.type!='VIEW_3D':continue
        s=area.spaces.active
        s.overlay.show_overlays=False
        s.shading.type='SOLID'
        s.shading.color_type='MATERIAL'
        s.shading.light='STUDIO'
        s.shading.studio_light='paint.sl'
        s.shading.show_cavity=True
        s.clip_start=.028
        s.clip_end=500.
        s.lens=31
        r=s.region_3d
        origin=Vector((1.25,38.49,.926))
        direction=(Vector((2.48,30.6,1.43))-origin).normalized()
        r.view_rotation=direction.to_track_quat('-Z','Y')
        r.view_perspective='PERSP'
        r.view_distance=4.
        r.view_location=origin+direction*4.

def build():
    import commons,classroom,lobby
    frontages()
    paving()
    garden()
    import lot_context
    lot_context.accents(props,Batch,material,grade)
    worn.walkway(pave,Batch,material)
    import landscape_detail
    landscape_detail.enrich(land,grade)
    if (SRC/'parking_cars.py').is_file():
        import parking_cars
        parking_cars.furnish(group('03D   •   Parking lot',site))
    furniture()
    context()
    sunshine()
    interiors()
    commons.furnish(com)
    lobby.furnish(lob)
    classroom.furnish(lec)
    if not os.environ.get('EMPTY_ROOMS'):
        if os.environ.get('REBER_CHARACTER_DIR'):
            # Optional artist workflow for user-supplied character sources.
            import students,gaze,lecturer
            people=group('05   /   Students')
            students.people(people,com)
            gaze.motion(people)
            lecturer.teach(group('02E   •   Instructor',INS))
        else:
            packed_assets.add_people(sc,INS)
    packed_assets.add_sound(sc)
    photography()
    free_view()
    import seasons
    seasons.build(sys.modules[__name__])
    bpy.context.view_layer.update()
    seasons.dedicated_scene(sc)
    bpy.context.view_layer.update()
    from reber_metadata import refresh
    refresh(ROOT)
    for purpose,value in [('Department','Mechanical Engineering'),('Campus','University Park')]:sc[purpose]=value
    bpy.context.preferences.filepaths.save_version=1
    print(sc.statistics(bpy.context.view_layer),flush=True)
    dest=Path(os.getenv('REBER_FILE',str(ROOT/'blender'/'Reber_edit.blend')))
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)

if __name__=='__main__':build()
