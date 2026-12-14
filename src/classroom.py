"""Reber 135 lecture furnishings. Run furnish(collection) in Blender 4.5.

Coordinates are in metres, +Z up and students face -X. The 2020 seat plan
sets the row counts and accessible bays. Furniture details, illustrations,
lighting and lecture content are original reconstructions. The chalk lettering uses the bundled OFL Caveat font.
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

PI = math.pi
TAU = 2 * PI
cos, sin = math.cos, math.sin
IDENTITY = Matrix.Identity(4)


def _material(name, hex_rgb, roughness=.55, metal=0., glow=0., wood=False):
    mat = bpy.data.materials.new('135 | ' + name)
    srgb = [int(hex_rgb[i:i+2], 16) / 255 for i in (0, 2, 4)]
    color = tuple(c/12.92 if c < .04045 else ((c+.055)/1.055)**2.4 for c in srgb) + (1.,)
    mat.diffuse_color = color
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = color
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = metal
    if glow:
        bsdf.inputs['Emission Color'].default_value = color
        bsdf.inputs['Emission Strength'].default_value = glow
        mat.cycles.emission_sampling = 'NONE'
    if wood:
        coord = nodes.new('ShaderNodeTexCoord')
        scale = nodes.new('ShaderNodeVectorMath')
        scale.operation = 'MULTIPLY'
        scale.inputs[1].default_value = (105, 4, 40)
        noise = nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = 1.
        noise.inputs['Detail'].default_value = 1.5
        ramp = nodes.new('ShaderNodeValToRGB')
        for e, val in zip(ramp.color_ramp.elements, (.53, 1.19)):
            e.color = tuple(min(1., c*val) for c in color[:3]) + (1.,)
        links.new(coord.outputs['Object'],scale.inputs[0])
        links.new(scale.outputs[0],noise.inputs[0])
        links.new(noise.outputs['Fac'],ramp.inputs[0])
        links.new(ramp.outputs[0],bsdf.inputs['Base Color'])
    return mat


class _Batch:
    """One indexed mesh per fixture group, with shared material slots."""
    def __init__(self, collection):
        self.co = collection
        self.transform = IDENTITY
        self.v, self.f, self.mats, self.ids, self.smooth = [], [], {}, [], []

    def finish(self, name):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.v, [], self.f)
        for mat in self.mats:
            mesh.materials.append(mat)
        mesh.polygons.foreach_set('material_index', self.ids)
        mesh.polygons.foreach_set('use_smooth', self.smooth)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        self.co.objects.link(obj)
        self.__init__(self.co)
        return obj

    def _rings(self, mat, rings, smooth=False):
        # Rings wind counterclockwise when viewed from the final cap.
        n, start = len(rings[0]), len(self.v)
        mid = self.mats.setdefault(mat, len(self.mats))
        for ring in rings:
            if self.transform is IDENTITY:
                self.v.extend(ring)
            else:
                self.v.extend(tuple(self.transform @ Vector(p)) for p in ring)
        self.f.append(tuple(range(start+n-1, start-1, -1)))
        self.smooth.append(False)
        for k in range(len(rings)-1):
            a = start + n*k
            for i in range(n):
                j = (i+1) % n
                self.f.append((a+i, a+j, a+n+j, a+n+i))
            self.smooth.extend([smooth]*n)
        b = start + n*(len(rings)-1)
        self.f.append(tuple(range(b,b+n)))
        self.smooth.append(False)
        self.ids.extend([mid]*(2 + n*(len(rings)-1)))

    def box(self, m, p, dims, radius=0., tilt=0.):
        x,y,z = p
        a,b,c = (d*.5 for d in dims)
        if radius:
            r = min(a*.99,b*.99,radius)
            xy = [(sx*(a-r)+r*cos(t), sy*(b-r)+r*sin(t))
                  for j,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
                  for t in (PI*j/2, PI*(j+.5)/2, PI*(j+1)/2)]
        else:
            xy = [(-a,-b),(a,-b),(a,b),(-a,b)]
        self._rings(m, [[(x+i+dz*tilt,y+j,z+dz) for i,j in xy] for dz in (-c,c)],bool(radius))

    def tube(self, m, a, b, r, n=8, r2=None):
        a, b = Vector(a), Vector(b)
        z = (b-a).normalized()
        x = z.cross(Vector((0,0,1) if abs(z.z)<.98 else (0,1,0))).normalized()
        y = z.cross(x)
        basis = [x*cos(TAU*i/n)+y*sin(TAU*i/n) for i in range(n)]
        self._rings(m, [[tuple(p+v*r0) for v in basis] for p,r0 in ((a,r),(b,r2 or r))],True)

    def place(self, origin, angle=0.):
        self.transform = Matrix.Translation(Vector(origin)) @ Matrix.Rotation(angle,4,'Z')

    def text(self, mat, p, body, size, align='LEFT', slant=0.):
        # Bfont faces +X. Local type baseline points along world Y.
        data = bpy.data.curves.new('135 | '+body, type='FONT')
        data.body = body
        data.size, data.align_x, data.shear = size, align, slant
        data.resolution_u = 4
        data.materials.append(mat)
        ob = bpy.data.objects.new('135 | '+body, data)
        self.co.objects.link(ob)
        ob.matrix_world = self.transform @ Matrix.Translation(Vector(p)) @ Matrix(
            ((0.,0.,1.,0.), (1.,0.,0.,0.), (0.,1.,0.,0.), (0.,0.,0.,1.)))
        return ob


def furnish(collection):
    rng = random.Random(303135)
    batch = _Batch(collection)
    box, tube, text = batch.box, batch.tube, batch.text
    mat = _material
    graphite = mat('Graphite enamel','262d35',.34,.4)
    black = mat('Rubber','141821')
    aluminum = mat('Brushed aluminum','acb7bc',.31,.72)
    walnut = mat('Lectern walnut','875335',.44,wood=True)
    oak = mat('Maple veneer','e4bb87',.43,wood=True)
    trim = mat('Plywood edges','ae8051',.45)
    shell = mat('Armchair shells','514f45',.39)
    fabric = mat('Warm grey upholstery','535047',.89)
    pearl = mat('Acoustic tile edges','c4c5bd')
    ice = mat('Chalk white','f3f4ee',.8,.0,.25)
    cream = mat('Opal glass','f3f7f3',.32,0,3.15)
    cyan = mat('Cyan indicator','80eaff',.4,0.,1.5)
    orange = mat('Saffron','f3a543')
    brick = mat('Persimmon','b7513e')
    denim = mat('Denim','446d92')
    pine = mat('Pine','26645f')
    navy = mat('Penn blue','142e53')
    steel_blue = mat('Blue steel','3476a1',.32,.44)
    gray = mat('Titanium','606975',.32,.6)
    kraft = mat('Kraft paper','b48458')
    paper = mat('Paper','eeeadd',.84)
    ink = mat('Notebook lines','839aa7')
    chalk = mat('Chalkboard','243e3e',.85)
    chalk_blue = mat('Sky chalk','91d6f4',.82,0,.25)
    chalk_gold = mat('Ochre chalk','f3c76a',.82,0,.3)
    lettering = mat('Silver transfer','d1dae3',.54)
    warm = mat('Projector white','e0eeff',.64,0,.92)
    ink_blue = mat('Slide ink','153864',.7,0,.32)
    slide_blue = mat('Slide curve','156eb1',.65,0,.42)
    slide_orange = mat('Slide highlights','e57938',.65,0,.72)
    palette = (navy, brick, pine, denim, kraft, graphite, orange)

    # Reading from the chart, one grid increment spans adjacent seats.
    # A and E also have five removable seats in the wheelchair positions.
    rows = [('A', -37.19, 2), ('B', -36.27, 2), ('C', -35.35, 3),
            ('D', -34.43, 3), ('E', -33.51, 1), ('F', -31.56, 3),
            ('G', -30.61, 5), ('H', -29.67, 5), ('J', -28.73, 5),
            ('K', -27.79, 5), ('L', -26.85, 6)]
    positions = [(letter,x,5.94+i*.70,i) for letter,x,high in rows
                 for i in range(high, -8 if letter=='L' else -3 if letter=='E' else -6,-1)]
    mobile = [('A',-37.09,8.32,3)] + [('E',-33.23,y,i) for i,y in
                                     ((3,8.28),(2,7.39),(-3,3.40),(-4,2.47))]
    assert len(positions)==105

    from lecture_seating import make_chair
    chair_materials=dict(shell=shell,fabric=fabric,graphite=graphite,aluminum=aluminum,
                         black=black,gray=gray,trim=trim,oak=oak)
    for seats,name in ((positions,'135 | Fixed seats (105)'),(mobile,'135 | Removable seats (5 accessible bays)')):
        for letter,x,y,i in seats:
            batch.place((x,y,0),rng.uniform(-.08,.08) if seats is mobile else 0)
            make_chair(batch,seats is mobile,letter,i,chair_materials)
        obj = batch.finish(name)
        obj['seat_count'] = len(seats)

    def cup(x,y,z):
        tube(paper,(x,y,z),(x,y,z+.136),.034,14,.044)
        tube(kraft,(x,y,z+.038),(x,y,z+.092),.0385,14,.042)
        tube(black,(x,y,z+.134),(x,y,z+.145),.047,14)
        tube(graphite,(x,y,z+.145),(x,y,z+.151),.043,14,.041)

    def book(x,y,z,color,thick=.024):
        for offset in (.002,thick-.002):
            box(color,(x,y,z+offset),(.232,.172,.004),.004)
        box(paper,(x,y+.002,z+thick/2),(.223,.164,thick-.006))
        box(color,(x,y-.084,z+thick/2),(.232,.004,thick))
        box(paper,(x-.052,y-.015,z+thick+.0006),(.052,.102,.001))
        for k in range(3):
            box(navy,(x-.062+k*.009,y-.028,z+thick+.0013),(.002,.058,.0005))

    def notes():
        box(paper,(0,0,.743),(.226,.307,.011),.004)
        for side in (-1,1):
            box(paper,(0,.078*side,.749),(.222,.148,.002),.004)
            for i in range(15):
                box(ink,(-.078+i*.012,side*.078,.7504),(.00065,.124,.0004))
            for i in range(8):
                y0 = side*.078 - .052
                for j in range(rng.randint(2,4)):
                    a = -.076+i*.012
                    tube(navy,(a,y0,.7508),(a+.002,y0+.018,.7508),.0008,4)
                    y0 += .026
        for j in range(11):
            tube(gray,(-.10+j*.02,-.008,.751),(-.10+j*.02,.008,.751),.0016,5)
        tube(orange,(.02,.05,.755),(.09,.158,.755),.004,7)
        tube(walnut,(.02,.05,.755),(.013,.039,.755),.004,7,.0008)

    def backpack(x,y,color):
        batch.place((x,y,.01),rng.uniform(-.12,.16))
        box(color,(0,0,.167),(.212,.287,.334),.068)
        box(color,(0,0,.339),(.185,.237,.072),.065)
        box(graphite,(.088,0,.118),(.108,.218,.205),.046)
        box(color,(.116,0,.112),(.068,.215,.196),.033)
        box(kraft,(.152,0,.132),(.005,.066,.041))
        for s in (-1,1):
            tube(black,(-.065,.073*s,.33),(-.15,.104*s,.177),.017)
            tube(black,(-.15,.104*s,.177),(-.085,.09*s,.044),.017)
            tube(graphite,(0,.046*s,.37),(0,.027*s,.42),.009)
        tube(black,(0,-.027,.42),(0,.027,.42),.009)
        batch.transform = IDENTITY

    from students import OCCUPIED
    for row,x,y,i in positions:
        if (row,i) in OCCUPIED:continue
        batch.place((x-.294,y+.052,0),rng.uniform(-.075,.075))
        kind = rng.random()
        if i==0 and row in 'BD':
            notes()
            if row in 'BDF':
                cup(-.072,.181,.737)
        elif kind < .047:
            notes()
        elif kind < .11:
            book(0,-.052,.737,rng.choice(palette))
            if rng.random()<.33:
                book(.007,-.04,.761,rng.choice(palette),.018)
            if rng.random()<.20:
                cup(-.06,.128,.737)
        elif kind < .143:
            cup(-.04,.128,.737)
        elif kind < .167 and abs(i)>1:
            box(gray,(0,0,.745),(.226,.307,.015),.013)
            box(black,(0,0,.753),(.157,.266,.002),.004)
            for k in range(5):
                box(gray,(-.066+k*.025,0,.7545),(.002,.26,.001))
            box(gray,(-.14,0,.847),(.011,.307,.19),.005,-.29)
            box(black,(-.132,0,.847),(.006,.293,.18),.002,-.29)
            box(steel_blue,(-.128,0,.85),(.003,.28,.157),.001,-.29)
        if (row,i) in (('A',-5),('B',2),('C',-5),('F',3),('F',-5),('G',5),('H',-5),('J',5)):
            backpack(x,y+(.452 if i>0 else -.452),rng.choice(palette))
    batch.finish('135 | Study materials and bags')

    # Lecture wall, acoustic drape and low timber platform.
    box(graphite,(-40.26,5.80,.083),(2.69,10.17,.166))
    box(walnut,(-40.26,5.80,.177),(2.69,10.17,.025))
    box(trim,(-38.912,5.80,.151),(.018,10.17,.066))
    for i in range(14):
        box(trim,(-41.52+i*.19,5.80,.19),(.003,10.17,.001))
    # Flat paint above the continuous, almost black board, with a slim
    # champagne aluminium surround visible in the conference photograph.
    enamel=mat('Board surround','c7c3ab',.34,.33)
    upper=mat('Fabric wall panels','c6b491',.85)
    seam=mat('Panel joint','95896d',.71)
    box(upper,(-41.553,5.8,1.772),(.061,10.3,3.535))
    for i in range(8):
        box(seam,(-41.52,1.516+i*1.224,2.955),(.004,.004,1.026))
    box(enamel,(-41.435,5.8,1.672),(.083,9.575,1.707))
    box(chalk,(-41.386,5.8,1.672),(.019,9.487,1.625))
    for y in (1.098,1.224,3.766,5.51,7.824,9.889,10.509):
        box(enamel,(-41.359,y,1.674),(.033,.037,1.65))
    box(enamel,(-41.353,5.8,2.532),(.073,9.632,.045))
    for yc in (2.53,9.07):
        box(enamel,(-41.345,yc,.849),(.18,3.04,.033))
        for i,color in enumerate((ice,chalk_blue,chalk_gold)):
            tube(color,(-41.314,yc-.7+i*.19,.875),(-41.321,yc-.6+i*.19,.875),.009)
        box(walnut,(-41.324,yc+.8,.888),(.084,.167,.048))
        box(black,(-41.324,yc+.8,.87),(.088,.17,.015))
    # Under-window convector, grille, mechanical raceway, and a partly raised shade.
    box(pearl,(-38.45,.694,.454),(1.918,.252,.524),.009)
    for i in range(25):
        box(gray,(-39.272+i*.067,.821,.61),(.046,.006,.071))
    for i in range(6):
        box(gray,(-38.45,.62+.031*i,.717),(1.716,.012,.005))
    box(pearl,(-38.45,.678,.769),(1.947,.296,.048),.006)
    box(pearl,(-38.45,.698,3.191),(1.94,.164,.139),.021)
    box(paper,(-38.45,.708,2.947),(1.793,.01,.392))
    box(gray,(-38.45,.708,2.746),(1.797,.021,.019))
    tube(ice,(-37.53,.737,1.699),(-37.534,.737,3.152),.002)
    box(pearl,(-41.486,5.8,.521),(.107,10.127,.134))
    for y in (1.58,3.64,5.70,8.42,10.11):
        box(gray,(-41.426,y,.52),(.017,.082,.112))
        for z in (.497,.542):
            tube(black,(-41.42,y,z),(-41.414,y,z),.016)
    # Projection panel, speakers and classroom wall clock.
    box(black,(-41.329,5.80,2.159),(.068,3.942,2.493))
    box(pearl,(-41.293,5.80,2.157),(.01,3.835,2.448))
    box(warm,(-41.281,5.80,2.219),(.012,3.757,2.218))
    box(pearl,(-41.334,5.80,3.432),(.204,4.013,.123),.031)
    tube(black,(-41.301,3.806,.921),(-41.301,7.794,.921),.021,16)
    box(pearl,(-41.286,5.8,.921),(.026,.112,.029))
    tube(pearl,(-41.38,10.209,3.51),(-41.38,10.209,3.351),.012,8)
    box(pearl,(-41.38,10.209,3.333),(.103,.148,.067))
    tube(black,(-41.329,10.21,3.334),(-41.311,10.21,3.334),.023,16)
    def line(m,x,y0,z0,y1,z1,r=.008):
        tube(m,(x,y0,z0),(x,y1,z1),r,6)
    def poly(m,x,points,r=.008):
        for a,b in zip(points,points[1:]):
            line(m,x,*a,*b,r)
    cy,cz=1.825,3.037
    for x,rad,color in ((-41.361,.238,graphite),(-41.346,.214,ice)):
        tube(color,(x-.025,cy,cz),(x,cy,cz),rad,44)
    for i in range(12):
        s,c = sin(i*PI/6),cos(i*PI/6)
        line(graphite,-41.341,cy+.166*s,cz+.166*c,cy+.199*s,cz+.199*c)
    for t,length,r,color in ((10.29/12,.111,.012,graphite),(.29,.152,.008,black)):
        line(color,-41.333,cy,cz,cy+sin(TAU*t)*length,cz+cos(TAU*t)*length,r)
    batch.finish('135 | Stage, chalkboards and projection roll')
    line(brick,0,0,-.04,0,.177,.003)
    hand=batch.finish('135 | Second hand')
    hand.location=(-41.328,cy,cz)
    for frame in (1,1489):
        hand.rotation_euler.x=-TAU*(.14+(frame-1)/1440)
        hand.keyframe_insert('rotation_euler',index=0,frame=frame)
    for key in hand.animation_data.action.fcurves[0].keyframe_points:key.interpolation='LINEAR'
    # Lesson on underdamped oscillations. m = 2 kg, c = 4 N s/m, k = 32 N/m.
    # The plotted curve solves x''+2 x'+16 x = 0 with zero initial velocity.
    xp = -41.266
    line(ink,xp,4.127,2.92,7.428,2.92,.002)
    text(ink_blue,(xp,4.164,3.012),'ME  370',.133)
    text(ink_blue,(xp,4.179,2.649),"m x'' + c x' + k x = 0",.149)
    text(ink_blue,(xp+.008,7.417,3.008),'Damped free vibration',.161,'RIGHT')
    text(ink_blue,(xp+.008,4.169,1.188),'6',.068)
    text(ink_blue,(xp,4.269,2.253),'Displacement',.144)
    text(ink_blue,(xp,4.275,2.068),'x / x(0)',.117)
    text(ink_blue,(xp,4.275,1.660),'x(0)  =  12 cm',.131)
    text(ink_blue,(xp,4.275,1.48),'v(0)  =  0',.131)
    text(ink_blue,(xp,7.31,1.245),'t (s)',.096,'RIGHT')
    seconds_per_plot = 6
    graph_scale = 1.992 / seconds_per_plot
    for i in range(seconds_per_plot+1):
        yy=5.31+i*graph_scale
        line(ink,xp,yy,1.443,yy,2.403,.0021)
        text(ink_blue,(xp,yy,1.326),str(i),.096,'CENTER')
    for i in (-1,0,1):
        zz=1.924+i*.424
        line(ink,xp,5.31,zz,7.328,zz,.003)
        text(ink_blue,(xp,5.225,zz-.026),str(i),.095,'RIGHT')
    line(ink_blue,xp+.003,5.31,1.922,7.33,1.922,.005)
    line(ink_blue,xp+.003,5.31,1.434,5.31,2.409,.005)
    mass, damping, stiffness = 2., 4., 32.
    alpha = damping / (2*mass)
    wd = math.sqrt(stiffness/mass-alpha**2)
    def response(t):
        return math.exp(-alpha*t)*(cos(t*wd)+alpha*sin(t*wd)/wd)
    def graph(t):
        return 5.31+graph_scale*t, 1.924+.424*response(t)
    poly(slide_blue,xp+.009,[graph(i/30) for i in range(181)],.010)
    for side in (-1,1):
        for i in range(19):
            poly(slide_orange,xp+.006,[(5.31+graph_scale*t,1.924+side*.438*math.exp(-t))
                                      for t in (.3*i,.3*i+.174)],.006)
    import lecture_board
    lecture_board.board_surface(chalk)
    lecture_board.teach(batch,mat)
    batch.finish('135 | Free vibration lecture illustrations')

    # Lectern, audiovisual equipment and chairs on the platform.
    batch.place((-39.91,9.25,.191),-.415)
    box(graphite,(0,0,.056),(.679,1.52,.11),.04)
    ply=mat('Honey oak trim','b57b42',.39,wood=True)
    box(ply,(0,0,.533),(.633,1.47,.91),.012)
    for side in (-1,1):
        box(walnut,(.32,side*.646,.557),(.006,.011,.731))
        box(walnut,(.32,0,.557+side*.366),(.006,1.303,.011))
    text(graphite,(.329,0,.601),'College of Engineering',.095,'CENTER')
    box(ply,(0,0,.986),(.756,1.576,.056),.026)
    box(trim,(0,0,1.02),(.73,1.56,.017),.022)
    box(graphite,(.145,.32,1.047),(.221,.274,.031),.018)
    tube(gray,(.145,.32,1.036),(.145,.32,1.354),.036)
    box(black,(.145,.32,1.345),(.053,.552,.34),.024,.16)
    box(gray,(.184,.32,1.328),(.038,.249,.121),.01,.16)
    box(black,(-.146,.292,1.04),(.161,.472,.018),.014)
    tube(graphite,(.11,-.635,1.029),(.11,-.635,1.076),.068)
    for a,b in [((.11,-.635,1.061),(.124,-.635,1.342)),((.124,-.635,1.342),(-.068,-.651,1.414))]:
        tube(black,a,b,.009)
    tube(black,(-.067,-.651,1.414),(-.139,-.659,1.441),.022)
    book(-.058,-.235,1.029,navy,.04)
    cup(.148,-.404,1.029)
    batch.transform=IDENTITY
    for yc in (4.52,5.35,9.74):
        xpos = -40.481 if yc<8 else -40.897
        for dx in (-.18,.18):
            for dy in (-.18,.18):
                tube(gray,(xpos+dx,yc+dy,.191),(xpos+dx*.9,yc+dy*.9,.642),.018)
        box(fabric,(xpos,yc,.665),(.433,.451,.071),.058)
        if yc<8:
            # Low backs tuck under the top, as seen from the student rows.
            box(shell,(xpos-.201,yc,.799),(.054,.416,.234),.022,-.10)
            tube(shell,(xpos-.212,yc-.18,.911),(xpos-.212,yc+.18,.911),.025,16)
        else:
            box(shell,(xpos-.202,yc,.922),(.054,.439,.453),.026,-.12)
    batch.finish('135 | Lectern, computer and chairs')

    # The classroom photograph shows a long oak desk below the screen.
    # Its right end leaves a clear path between the instructor and the seats.
    desk_x,desk_y = -39.64,4.93
    batch.place((desk_x,desk_y,.191))
    desk_oak=mat('Quarter-sawn oak','b8793b',.44,wood=True)
    desk_top=mat('Oak desktop','c99759',.41,wood=True)
    desk_ink=mat('Desk lettering','342820',.59)
    # End panels with recessed toe kicks, an apron and a veneered front.
    for side in (-1,1):
        box(graphite,(0,side*1.213,.029),(.513,.071,.058),.008)
        box(desk_oak,(0,side*1.213,.391),(.62,.043,.672),.005)
        box(walnut,(0,side*1.213,.071),(.632,.049,.033),.005)
    box(walnut,(.272,0,.39),(.039,2.428,.671),.006)
    box(desk_oak,(.296,0,.393),(.026,2.412,.655),.004)
    box(walnut,(.314,0,.706),(.014,2.429,.024),.003)
    box(walnut,(0,0,.729),(.689,2.567,.028),.017)
    box(desk_top,(0,0,.7625),(.733,2.616,.039),.023)
    text(desk_ink,(.311,-.773,.513),'PENN STATE',.096,'CENTER')
    batch.finish('135 | Oak teaching desk')

    # One short stack of letter-size notes near the instructor's end.
    for i,angle in enumerate((.041,.025,.068,.089)):
        batch.place((desk_x-.04+.001*i,desk_y+.926-.002*i,.973+.002*i),angle)
        box(paper,(0,0,.001),(.2794,.2159,.002),.001)
    box(ink_blue,(.113,0,.0022),(.004,.172,.0003))
    for i,w in enumerate((.145,.167,.131,.153,.105)):
        box(ink,(.09-.009*i,(w-.17)/2,.0022),(.001,w,.0003))
    for i in range(36):
        def plot_point(j):
            return (-.037+.035*response(j/6),-.083+.166*j/36,.00247)
        tube(ink_blue,plot_point(i),plot_point(i+1),.00058,4)
    box(ink,(-.037,0,.0022),(.0006,.166,.0003))
    batch.finish('135 | Lecture handouts')

    # The projected point traces the same response as the plotted line.
    tube(ink_blue,(0,0,0),(.002,0,0),.046,24)
    tube(slide_orange,(.002,0,0),(.005,0,0),.035,24)
    marker=batch.finish('135 | Response plot cursor')
    marker.location.x=xp+.023
    for frame in [1,*range(721,865)]:
        t=max(0,frame-721)/24.
        marker.location.y, marker.location.z = graph(t)
        for idx in (1,2):
            marker.keyframe_insert('location',index=idx,frame=frame)
    for curve in marker.animation_data.action.fcurves:
        for key in curve.keyframe_points:
            key.interpolation='LINEAR'
    bpy.context.scene.frame_set(bpy.context.scene.frame_current)

    for i in range(25):
        box(pearl,(-41.44+i*.614,5.8,3.493),(.015,10.23,.022))
    for i in range(16):
        box(pearl,(-34.017,1.235+i*.614,3.491),(15.17,.015,.023))
    for xx in (-39.30,-35.614,-31.930,-28.246):
        for yy in (2.156,4.612,7.068,9.524):
            box(aluminum,(xx,yy,3.441),(1.22,.609,.068))
            box(pearl if xx<-39 and 3<yy<9 else cream,(xx,yy,3.404),(1.159,.552,.014))
            for dy in (-.256,.256):
                box(ice,(xx,yy+dy,3.388),(1.167,.017,.019))
    for xx in (-37.777,-30.408):
        for yy in (1.546,5.84,10.133):
            box(gray,(xx,yy,3.463),(.549,.548,.045))
            for k in range(5):
                w = .51-k*.089
                for sign in (-1,1):
                    box(pearl,(xx+sign*w/2,yy,3.434-k*.004),(.022,w,.019))
                    box(pearl,(xx,yy+sign*w/2,3.434-k*.004),(w,.022,.019))
    tube(gray,(-36.69,5.81,3.478),(-36.69,5.81,3.138),.037)
    box(graphite,(-36.69,5.81,3.457),(.243,.243,.044),.023)
    box(pearl,(-36.69,5.81,3.092),(.373,.493,.144),.043)
    for i in range(11):
        box(graphite,(-36.499,5.65+i*.024,3.096),(.009,.012,.082))
    box(cyan,(-36.497,5.96,3.099),(.007,.022,.008))
    tube(black,(-36.861,5.81,3.098),(-36.903,5.81,3.098),.063,24)
    tube(cyan,(-36.90,5.81,3.098),(-36.917,5.81,3.098),.048,24)
    batch.finish('135 | Lighting grid and ceiling projector')

    def panel(name, pos, watts, w,h, target=None, color=(1.,.887,.756)):
        lamp = bpy.data.lights.new(name,'AREA')
        lamp.shape='RECTANGLE'
        lamp.size,lamp.size_y=w,h
        lamp.energy, lamp.color = watts, color
        ob = bpy.data.objects.new(name,lamp)
        collection.objects.link(ob)
        ob.location=pos
        if target:
            ob.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    for x in (-39.3,-35.614,-31.930,-28.246):
        for y in (3.384,8.296):
            panel('135 | Soft ceiling bank',(x,y,3.35),(24. if x<-37. else 55.),2.43,3.55)
    for y in (2.47,9.05):
        panel('135 | Chalkboard wash',(-39.82,y,3.293),15.,2.4,.38,(-41.4,y,1.8))
    panel('135 | Window spill',(-38.45,.839,1.835),182.,1.64,1.87,(-36.2,5.5,1.16),(.60,.79,1.))
