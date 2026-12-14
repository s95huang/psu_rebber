"""Parametric tablet-arm lecture chairs for Reber 135, in metres.

The room plan determines the seating positions. These are original furniture
models. They may be used independently of the rest of the room geometry.
"""
from math import pi, sin, cos, atan
from mathutils import Matrix


# Each station has a fixed writing surface. Only the pan pivots up. Keep
# occupied seats, the centre seat on the camera path and loose chairs down.
_UP = {
    'A': {-4, -3, 1}, 'B': {-5, -2, 2}, 'C': {-4, 1, 2}, 'D': {-3, -2, 3},
    'E': {-2}, 'F': {-4, 3}, 'G': {-5, -4, 3}, 'H': {-1, 3}, 'J': {-5, 1, 4},
    'K': {-4, -3, 5}, 'L': {-7, -6, 2, 5},
}
_FIRST = dict(A=3, B=2, C=3, D=3, E=3, F=3, G=5, H=5, J=5, K=5, L=6)


def _perimeter(radius_u, radius_v, arcs=4, steps=4):
    """Rounded square, with stations along straight edges for double curvature."""
    pts=[]
    for i,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(arcs+1):
            a = (i+j/arcs)*pi/2
            pts.append(((1-radius_u)*u+radius_u*cos(a),
                        (1-radius_v)*v+radius_v*sin(a)))
        for j in range(1,steps):
            f=1-2*j/steps
            if i%2==0:
                pts.append(((1-radius_u)*u*f,v))
            else:
                pts.append((u,(1-radius_v)*v*f))
    return pts


_BACK = _perimeter(.285,.31,5,6)
_PAN = _perimeter(.259,.237,4,3)
_PAD = _perimeter(.198,.89,4,1)
_TAG = _perimeter(.28,.64,3,1)
_TABLE = _perimeter(.267,.193,5,1)


def _cloth(base, variation):
    """Fine woven fabric over a subtle, irregular dye variation."""
    import bpy
    key='135 | Woven warm grey %d'%variation
    cached=bpy.data.materials.get(key)
    if cached:
        return cached
    m=base.copy()
    m.name=key
    nodes=m.node_tree.nodes
    link=m.node_tree.links.new
    bs=nodes.get('Principled BSDF')
    albedo=bs.inputs['Base Color'].default_value[:]
    bs.inputs['Sheen Weight'].default_value=.115
    bs.inputs['Roughness'].default_value=.85
    coord=nodes.new('ShaderNodeTexCoord')
    coord.location=(-1160,40)
    weave=nodes.new('ShaderNodeVectorMath')
    weave.location=(-945,-58)
    weave.operation='MULTIPLY'
    weave.inputs[1].default_value=(1.28,1.,1.52)
    grain=nodes.new('ShaderNodeTexNoise')
    grain.location=(-705,-58)
    grain.inputs['Scale'].default_value=636
    grain.inputs['Detail'].default_value=1.65
    grain.inputs['Roughness'].default_value=.645
    dye=nodes.new('ShaderNodeTexNoise')
    dye.location=(-705,282)
    dye.inputs['Scale'].default_value=29.
    dye.inputs['Detail'].default_value=3.1
    blend=nodes.new('ShaderNodeMixRGB')
    blend.location=(-468,202)
    blend.inputs[0].default_value=.36
    pigment=nodes.new('ShaderNodeValToRGB')
    pigment.location=(-252,224)
    for e,p,k in zip(pigment.color_ramp.elements,(.244,.743),(.62,1.35)):
        e.position=p
        e.color=tuple(min(1,c*k*(.956+.042*variation)) for c in albedo[:3])+(1.,)
    bump=nodes.new('ShaderNodeBump')
    bump.location=(-271,-60)
    bump.inputs['Distance'].default_value=.00034
    bump.inputs['Strength'].default_value=.28
    link(coord.outputs['Object'],weave.inputs[0])
    link(weave.outputs[0],grain.inputs['Vector'])
    link(coord.outputs['Object'],dye.inputs['Vector'])
    link(grain.outputs['Fac'],blend.inputs[1])
    link(dye.outputs['Fac'],blend.inputs[2])
    link(blend.outputs[0],pigment.inputs[0])
    link(pigment.outputs[0],bs.inputs['Base Color'])
    link(grain.outputs['Fac'],bump.inputs['Height'])
    link(bump.outputs[0],bs.inputs['Normal'])
    return m


def _finish(name,base,color,rough,metalness):
    import bpy
    key='135 | '+name
    mat=bpy.data.materials.get(key)
    if mat:
        return mat
    mat=base.copy()
    mat.name=key
    mat.diffuse_color=(*color,1.)
    bs=mat.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=mat.diffuse_color
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metalness
    return mat


def make_chair(batch,movable,row,idx,palette):
    """Build one chair in the local coordinates of an existing classroom batch."""
    shell,cloth,graphite,metal,black,gray,edge,oak = (
        palette[k] for k in ('shell','fabric','graphite','aluminum','black','gray','trim','oak'))
    fabric=_cloth(cloth,(ord(row)+idx*7)%3)
    binding=_finish('Pearl grey edge',shell,(.395,.378,.331),.39,.13)
    tag=_finish('Brushed pewter tag',metal,(.184,.167,.139),.52,.45)
    up=not movable and idx in _UP.get(row,())
    tube,box,rings=batch.tube,batch.box,batch._rings

    def loft(mat,contour,stations,mapper):
        rings(mat,[[mapper(ku*u,kv*v,h) for u,v in contour] for ku,kv,h in stations],True)

    # A moulded shell, hollowed at the lower back, with rounded shoulders.
    # The horizontal sections sweep forward towards both sides. All upholstery
    # and trim follow the same surface so the reveal remains consistent.
    def outer(y,z):
        return .217+.151*(z-.72)+.011*((z-.726)/.24)**2-.046*(y/.243)**2

    def back(u,v,d):
        y=u*(.234+.012*v+.006*(1-v*v))
        z=.726+.237*v-.012*u*u*(.5+.5*v)+.014*u*u*(.5-.5*v)
        return outer(y,z)+d,y,z

    first=len(batch.ids)
    loft(shell,_BACK,[
        (.075,.075,-.029),(.60,.60,-.029),(.954,.95,-.029),
        (.99,.99,-.025),(1,1,-.016),(.996,.996,-.008),(.981,.981,-.002),
        (.95,.95,.001),(.909,.909,.001),(.891,.891,-.002),(.882,.882,-.005),
        (.815,.815,-.005),(.47,.47,-.005),(.063,.063,-.005)],back)
    # The 2024 Purdue photo shows a narrow light rim along the top of
    # the seat backs. Bind the outer strips of the existing rounded profile
    # so the chair silhouette and clearances remain exactly as modelled.
    n=len(_BACK)
    rim_id=batch.mats.setdefault(binding,len(batch.mats))
    batch.ids[first+1+3*n:first+1+7*n]=[rim_id]*(4*n)
    # Thick front foam insert, tapered at the perimeter and softly crowned.
    loft(fabric,_BACK,[
        (.088,.081,-.078),(.37,.35,-.075),(.70,.693,-.069),
        (.807,.798,-.062),(.878,.869,-.055),(.918,.903,-.044),
        (.925,.914,-.034),(.918,.91,-.027),
        (.58,.576,-.026),(.067,.067,-.026)],back)
    # The exposed rear has a fitted textile panel in a continuous narrow
    # retaining bead. A small bevel catches the window light at the seam.
    loft(shell,_BACK,[
        (.855,.849,-.009),(.86,.852,-.002),(.85,.842,.0015),
        (.836,.828,.0015),(.826,.819,-.002)],back)
    loft(fabric,_BACK,[
        (.82,.814,-.007),(.831,.821,-.001),(.814,.807,.0025),
        (.758,.755,.005),(.61,.602,.007),(.34,.333,.008),
        (.058,.058,.009)],back)

    # Small pressed metal identification tag with two domed rivets.
    # Keep the text tangent to the back and centred within the tag.
    z_tag=.855
    slope=.151+2*.011*(z_tag-.726)/.24**2
    x_tag=outer(0,z_tag)+.0083
    def plate(u,v,d):
        return (x_tag+d+slope*.0085*v,.024*u,z_tag+.0085*v)
    loft(shell,_TAG,[(.98,.98,-.006),(1,1,-.002),(.978,.978,0)],plate)
    loft(tag,_TAG,[(.944,.893,-.0004),(.944,.893,.0007),(.89,.853,.0011)],plate)
    legend='%s %02d'%(row,_FIRST.get(row,5)-idx+1)
    name=batch.text(black,(x_tag+.0013,0,z_tag),legend,.0126,'CENTER')
    name.data.align_y='CENTER'
    name.data.extrude=.00015
    name.data.resolution_u=2
    name.matrix_world=name.matrix_world @ Matrix.Rotation(atan(slope),4,'X')
    for s in (-1,1):
        tube(tag,(x_tag+.0007,s*.018,z_tag),(x_tag+.0018,s*.018,z_tag),.0012,7)
        for z in (.586,.737):
            y=.216*s
            x=outer(y,z)
            tube(graphite,(x-.013,y,z),(x+.002,y,z),.010,10)
            tube(gray,(x+.002,y,z),(x+.004,y,z),.006,8)
            tube(black,(x+.004,y,z),(x+.0046,y,z),.0025,6)

    # Rotate pan and upholstery about the same through-pin, without moving
    # the back, arm pads or writing tablet. The seat crown stays at 498 mm.
    pivot=.056
    angle=1.19 if up else 0.
    def cushion(u,v,h):
        x=-.025+.214*u
        y=.226*v*(1-.018*u)
        z=h+.004*v*v-.006*(u+.27)**2
        return (pivot+(x-pivot)*cos(angle)+(z-.408)*sin(angle),y,
                .408-(x-pivot)*sin(angle)+(z-.408)*cos(angle))
    loft(shell,_PAN,[
        (.077,.077,.369),(.64,.68,.372),(.895,.92,.378),
        (.976,.977,.388),(1,1,.405),(.997,.995,.423),
        (.975,.978,.433),(.64,.66,.433),(.1,.1,.433)],cushion)
    loft(fabric,_PAN,[
        (.95,.955,.429),(.976,.97,.441),(.979,.968,.457),
        (.963,.956,.476),(.91,.90,.489),(.81,.80,.495),
        (.67,.66,.496),(.31,.30,.498),(.08,.08,.498)],cushion)
    tube(graphite,(pivot,-.265,.408),(pivot,.265,.408),.020,10)
    for s in (-1,1):
        y=s*.251
        def strut(mat,x1,z1,x2,z2,r):
            tube(mat,(x1,y,z1),(x2,y,z2),r,9)
        def cap(x,z,r):
            tube(graphite,(x,y-.018*s,z),(x,y+.028*s,z),r,14)
            tube(gray,(x,y+.028*s,z),(x,y+.031*s,z),r*.722,14)
            tube(metal,(x,y+.031*s,z),(x,y+.033*s,z),r*.289,8)
            tube(black,(x,y+.033*s,z),(x,y+.0336*s,z),r*.122,6)
        if movable:
            for end in (-1,1):
                strut(gray,end*.213,.017,end*.12,.392,.016)
                strut(black,end*.213,0,end*.213,.034,.021)
        else:
            # Thin floor plates, counterbored bolts and cast pedestal.
            box(black,(0,y,.004),(.387,.071,.008),.026)
            box(graphite,(0,y,.017),(.381,.067,.019),.026)
            for end in (-1,1):
                tube(gray,(end*.141,y,.026),(end*.141,y,.031),.014,9)
                tube(graphite,(end*.141,y,.031),(end*.141,y,.035),.009,6)
            rings(graphite,[
                [(x0+u*a,y+v*b,z) for u,v in _PAD] for x0,a,b,z in [
                    (0,.102,.029,.025),(0,.078,.027,.044),(.003,.047,.022,.082),
                    (.023,.037,.018,.301),(.032,.043,.019,.367),(.046,.047,.02,.389)]],True)
        box(graphite,(0,y,.395),(.304,.041,.053),.018)
        cap(pivot,.408,.049)
        strut(graphite,-.115,.388,-.14,.645,.018)
        strut(graphite,.102,.393,.162,.663,.021)
        # Brackets climb into the moulded back on each side.
        tube(graphite,(.149,y,.607),(.174,.224*s,.738),.02,9)
        tube(graphite,(.149,y,.592),(.151,.207*s,.592),.017,9)
        tube(graphite,(.173,.228*s,.736),(.179,.208*s,.736),.016,9)
        def arm(u,v,z):
            return (.009+.184*u,y+s*.012+.030*v,z+.004*u-.003*u*u)
        loft(graphite,_PAD,[(.978,.904,.622),(1,1,.635),(1,1,.646)],arm)
        loft(black,_PAD,[(.989,.972,.646),(1,1,.655),(.977,.952,.671),(.914,.762,.676)],arm)

    # Under-table locking pivot and cast bracket. Every desktop stays level.
    tube(gray,(-.142,.223,.633),(-.142,.278,.633),.028,12)
    tube(metal,(-.142,.278,.633),(-.142,.281,.633),.015,10)
    tube(graphite,(-.142,.281,.633),(-.142,.282,.633),.006,6)
    tube(gray,(-.142,.251,.633),(-.241,.237,.696),.019,10)
    box(graphite,(-.27,.224,.697),(.177,.059,.021),.013)
    box(graphite,(-.305,.119,.699),(.038,.229,.016),.012)
    # Rolled plywood edge, a line of pale veneer, and the writing surface.
    def tablet(u,v,z):
        return (-.294+.159*u,.058+.224*v,z)
    loft(edge,_TABLE,[(.97,.978,.7055),(.994,.994,.709),(.997,.997,.72)],tablet)
    loft(oak,_TABLE,[(.997,.997,.72),(1,1,.723),(1,1,.73),
                     (.992,.994,.734),(.972,.979,.736)],tablet)
