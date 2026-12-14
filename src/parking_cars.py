"""Procedural parking lot. The vehicles are modelled in metres facing -Y."""
from math import tau, pi, sin, cos, sqrt, exp
from random import Random
import bpy
from mathutils import Vector
from lobby import _Parts


def _paint(name,rgb,metal,rough,coat=0):
    key = 'Motor pool | '+name
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    m.diffuse_color = (*rgb,1)
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = m.diffuse_color
    p.inputs['Metallic'].default_value = metal
    p.inputs['Roughness'].default_value = rough
    p.inputs['Coat Weight'].default_value = coat
    p.inputs['Coat Roughness'].default_value = .074
    return m


def _window():
    # Thin laminated glass with a neutral transmitted tint and Fresnel reflections.
    m = _paint('Solar control glass',(.61,.70,.74),.88,.051,.34)
    t = m.node_tree
    if 'Window' not in t.nodes:
        tr = t.nodes.new('ShaderNodeBsdfTransparent')
        tr.location=(-260,570)
        tr.inputs[0].default_value=(.66,.733,.736,1)
        fr = t.nodes.new('ShaderNodeFresnel')
        fr.location=(-680,800)
        fr.inputs['IOR'].default_value=1.51
        fac = t.nodes.new('ShaderNodeMath')
        fac.operation='MULTIPLY_ADD'
        fac.location=(-450,800)
        fac.inputs[1].default_value=.88
        fac.inputs[2].default_value=.12
        mix=t.nodes.new('ShaderNodeMixShader')
        mix.name='Window'
        mix.location=(200,480)
        out=t.nodes['Material Output']
        out.location=(430,480)
        for a,b in ((fr,fac),(fac,mix),(mix,out)):
            t.links.new(a.outputs[0],b.inputs[0])
        t.links.new(tr.outputs[0],mix.inputs[1])
        t.links.new(t.nodes['Principled BSDF'].outputs[0],mix.inputs[2])
        m.diffuse_color=(.128,.189,.224,.33)
        m.surface_render_method='BLENDED'
    return m


# body type, half length, half width, shoulder level, height, tire radius,
# longitudinal positions of glass at the cowl, header, rear header, trunk.
_TYPES = [
    ('Touring saloon',2.37,.904,.877,1.455,.322,-1.26,-.378,.903,1.658),
    ('Sport utility',2.354,.966,1.021,1.712,.354,-1.251,-.407,1.315,2.015),
    ('Fastback',2.302,.922,.841,1.403,.313,-1.335,-.261,.666,1.834),
    ('Crossover',2.292,.94,.943,1.652,.344,-1.278,-.415,1.186,1.968),
    ('Compact',2.198,.884,.895,1.489,.315,-1.292,-.319,.794,1.623),
    ('Estate',2.41,.951,.969,1.573,.344,-1.225,-.413,1.40,2.044),
]


def _vehicle(collection,model,paint,shade=False):
    name,length,half,belt,height,radius,cowl,header,rear_top,rear_base=_TYPES[model]
    suv = model%2 == 1
    b=_Parts(collection)
    tube,box=b.tube,b.box
    def panel(mat,*pts):
        b.panel(pts,mat)
    def patch(n,m,sample,mat,flip=False,smooth=True):
        # Shared vertices across both principal curvatures give a continuous
        # normal field on large specular panels and curved glazing.
        start=len(b.v)
        for j in range(m+1):
            for i in range(n+1):
                b.v.append(Vector(sample(i/n,j/m)))
        for j in range(m):
            for i in range(n):
                l=start+j*(n+1)+i
                p=(l,l+1,l+n+2,l+n+1)
                b.face(p[::-1] if flip else p,mat,smooth)
    def line(n,sample,size,mat):
        path=[Vector(sample(j/n)) for j in range(n+1)]
        sides=6 if size>.024 else (4 if size>.01 else 3)
        start=len(b.v)
        for j,p in enumerate(path):
            tangent=(path[min(j+1,n)]-path[max(j-1,0)]).normalized()
            x=(x-x.dot(tangent)*tangent).normalized() if j else tangent.orthogonal().normalized()
            y=tangent.cross(x)
            for i in range(sides):
                a=tau*i/sides
                b.v.append(p+size*(x*cos(a)+y*sin(a)))
            if j:
                row=start+(j-1)*sides
                for i in range(sides):
                    l=row+i
                    h=row+(i+1)%sides
                    b.face((l,h,h+sides,l+sides),mat,True)
        b.face(tuple(reversed(range(start,start+sides))),mat)
        b.face(tuple(range(len(b.v)-sides,len(b.v))),mat)
    def dome(origin,scale,mat):
        def pos(u,v):
            a,q=tau*u,(v-.5)*3.05
            return Vector(origin)+Vector((scale[0]*cos(a)*cos(q),scale[1]*sin(a)*cos(q),scale[2]*sin(q)))
        patch(10,5,pos,mat)
    def lerp(a,c,v):
        return a+(c-a)*v
    rubber=_paint('Tread',(.012,.013,.014),.02,.76)
    trim=_paint('Moulding',(.021,.024,.031),.18,.34)
    carbon=_paint('Intake',(.005,.006,.009),.15,.52)
    glass=_window()
    chrome=_paint('Satin alloy',(.53,.565,.61),.88,.212)
    bright=_paint('Polished reflector',(.81,.85,.88),.88,.105,.77)
    rear=_paint('Tail lens',(.59,.009,.008),.21,.138,.82)
    amber=_paint('Marker',(.79,.213,.023),.21,.176,.91)
    plate=_paint('Plate',(.68,.694,.67),.19,.32)
    blue=_paint('Plate band',(.025,.055,.142),.22,.28)
    reflector=_paint('Lens',(.15,.20,.25),.57,.092,.88)
    cabin=_paint('Upholstery',(.069,.062,.054) if model in (1,4) else (.036,.039,.043),.03,.78)
    axles=(-length*.568,length*.571)
    foot=.2 if suv else .154
    end=length-.441
    def shoulder(y):
        # A gently falling nose, raised beltline and subtly flared wheel arches.
        h=max(0,(-y-.695)/(length-.695))
        return belt-(.217 if model==1 else .195)*h**2+.025*y/length+.029*exp(-((y+1.31)/.488)**2)-.079*max(0,y-length+.53)**2/.281
    def width(y):
        return half-.019*exp(-((y+.12)/.92)**2)+.012*exp(-((y-1.48)/.5)**2)
    def sweep(u):
        k = (.135,.207,.169,.139,.187,.16)[model]
        return k*u*u+(.441-k)*(1-sqrt(max(0,1-u*u)))**1.7
    def section(v):
        # Normalized section including rocker, door concavity and fender crease.
        vals=[(0,-.077),(.043,-.038),(.106,-.014),(.168,-.009),(.361,-.019),
              (.577,-.011),(.746,.001),(.799,-.006),(.878,-.008),(.941,-.022),(.98,-.046),(1,-.081)]
        f=v*(len(vals)-1)
        i=min(int(f),len(vals)-2)
        return tuple(lerp(vals[i][j],vals[i+1][j],f-i) for j in (0,1))
    def side_pos(side,y,v):
        t,d=section(v)
        ds=min(abs(y-a) for a in axles)
        base=foot
        if ds<radius+.039:
            base=radius+sqrt(max(0,(radius+.039)**2-ds**2))
        return Vector((side*(width(y)+d),y,lerp(base,shoulder(y),t)))
    # Lofts alongside each axle use angle-spaced knots exactly at each arch.
    knots=[-end,-.86,-.61,-.25,0,.3,.6,.85,end]
    for c in axles:
        knots.extend(c+(radius+.03899)*cos(pi*i/17) for i in range(18))
        knots.extend((c-radius-.041,c+radius+.041))
    knots.sort()
    for side in (-1,1):
        patch(len(knots)-1,11,lambda u,v:side_pos(side,knots[round(u*(len(knots)-1))],v),paint,side<0)
        for cy in axles:
            def arch(u,v):
                a=.018+(pi-.036)*u
                y=cy+(radius+.042+.024*v)*cos(a)
                return (side*(width(y)-.011+.012*sin(pi*v)),y,radius+(radius+.042+.024*v)*sin(a))
            patch(18,2,arch,trim if suv else paint,side>0)
        for a in (-.923,.103,.973):
            line(7,lambda v:side_pos(side,a+.052*(v-.57)**2,.089+.829*v)+Vector((side*.003,0,0)),.004,trim)
        for a in (-.072,.913):
            p=side_pos(side,a,.736)
            dome(p,(.016,.114,.027),trim)
            dome(p+Vector((side*.018,0,.003)),(.021,.094,.019),chrome if suv else paint)
        tube((side*(half-.032),-.899,foot+.078),(side*(half-.032),.917,foot+.078),.024,trim)
    box((0,0,.34),(1.385,3.73,.215),trim)
    def end_pos(sign,u,v):
        t,d=section(v)
        y=sign*(length-sweep(u))
        depth=(1-u*u)*(.07*(1-t)**2+.009*t**7+.017*exp(-((t-.54)/.11)**2))
        return Vector(((width(y)+d)*u,y-sign*depth,lerp(foot,shoulder(y),t)))
    for sign in (-1,1):
        patch(26,11,lambda u,v:end_pos(sign,sin(pi*(u-.5)),v),paint,sign>0)
    def hood(q,y):
        y=y-(1 if y>0 else -1)*max(0,(abs(y)-end)/.441)*sweep(q)
        crest=.017*exp(-((abs(q)-.73)/.103)**2)
        arch=(.092 if model==1 else .08)-.053*max(0,(abs(y)-1.775)/(length-1.775))**2
        z=shoulder(y)+arch*(1-q*q)**.63+crest
        return Vector((q*(width(y)-.081),y,z))
    # Crown the sheet metal over each pair of fenders.
    for a,c in ((-length,-.825),(.952,length)):
        patch(22,10,lambda u,v:hood(sin(pi*(u-.5)),lerp(a,c,v)),paint)
    patch(14,4,lambda u,v:hood(sin(pi*(u-.5)),lerp(-.825,.952,v)),paint)
    for side in (-1,1):
        line(9,lambda t:hood(side*(.771+.079*t),lerp(-length+.044,cowl+.167,t)),.0037,trim)

    # Front and rear glass are cambered across the car and along its rake.
    # The side glass and curved roof share their boundary curves.
    def wind(sign,u,v):
        front = sign < 0
        low = cowl if front else rear_base
        high = header if front else rear_top
        edge_y=low-sign*.216*u*u
        far_y=high-sign*.064*u*u
        x=u*lerp(half-.13,half-.296,v)+.017*u*sin(v*pi)
        y=lerp(edge_y,far_y,v)+sign*(.054 if model==1 else .037)*sin(v*pi)
        low_z=shoulder(edge_y)+.081-.041*u*u
        high_z=height-.071-.053*u*u
        z=lerp(low_z,high_z,v)+(.045 if model==1 else .033)*sin(pi*v)
        return Vector((x,y,z))
    def sideglass(side,u,v):
        a=wind(-1,side,v)
        c=wind(1,side,v)
        p=a.lerp(c,u)
        p.x+=side*(.038+.023*v)*sin(u*pi)
        p.z+=sin(pi*u)*(.067*v-.023*(1-v))+.011*sin(pi*u*2)
        return p
    for sign in (-1,1):
        def windshield(u,v):
            return wind(sign,2*u-1,v)
        patch(18,9,windshield,glass,sign>0)
        for a,c in ((0,.059),(.969,1)):
            patch(16,1,lambda u,v:windshield(u,lerp(a,c,v))+Vector((0,.003*sign,.002)),carbon,sign>0)
        # Cowl follows the glass all the way down into the hood.
        patch(16,1,lambda u,v:windshield(u,0)-Vector((0,0,.087*v)),trim)
        for side in (-1,1):
            line(8,lambda v:wind(sign,side,v),.036 if sign<0 else .06,paint)
            line(8,lambda v:wind(sign,side*.954,v)+Vector((0,.004*sign,.003)),.012,carbon)
    for side in (-1,1):
        patch(17,4,lambda u,v:sideglass(side,u,v),glass,side<0)
        for interval in ((0,.035),(.469,.514),(.947 if suv else .858,1)):
            a,c=interval
            mat=paint if c==1 or a==0 else trim
            patch(3,5,lambda u,v:sideglass(side,lerp(a,c,u),v)+Vector((side*.007,0,0)),mat,side<0)
        if suv:
            line(5,lambda v:sideglass(side,.796,v),.024,trim)
        for v in (0,1):
            line(14,lambda u:sideglass(side,u,v),.024 if v else .019,paint if v else trim)
            line(14,lambda u:sideglass(side,u,v)+Vector((side*.021,0,.009 if not v else -.012)),.009,bright)
        patch(18,1,lambda u,v:sideglass(side,u,0)-Vector((side*.006*v,0,.13*v)),paint)
        p=sideglass(side,.104,.134)
        tube(p,p+Vector((side*.168,0,.043)),.032,trim)
        p+=Vector((side*.164,.017,.066))
        dome(p,(.129,.091,.068),paint)
        dome(p+Vector((0,.058,0)),(.115,.039,.058),trim)
        dome(p+Vector((0,.071,0)),(.105,.033,.051),chrome)
        tube(p+Vector((-.069,-.082,0)),p+Vector((.069,-.082,0)),.007,bright)
    def roof(u,v):
        p=wind(-1,u,1).lerp(wind(1,u,1),v)
        p.x+=u*.061*sin(pi*v)
        p.z+=.067*sin(pi*v)+.011*sin(2*pi*v)
        return p
    patch(14,8,lambda u,v:roof(2*u-1,v),paint)
    for x in (-.482,.428):
        line(8,lambda v:wind(-1,x-.411+.818*v,.104+.037*v)+Vector((0,-.009,.009)),.011,trim)
        tube(wind(-1,x-.36,.03),wind(-1,x,.131),.009,trim)
    if suv and model!=3:
        for x in (-.817,.817):
            def roofrail(v):
                h=.061*min(1,sin(pi*v)*3.37)
                return roof(x,.037+v*.909)+Vector((0,0,h))
            line(15,roofrail,.024,chrome)
            for y in (.065,.935):
                dome(roof(x,y)+Vector((0,0,.022)),(.036,.098,.034),trim)
    # Visible cabin silhouettes instead of an opaque slab behind the windshield.
    for x in (-.384,.384):
        for j in range(2):
            y=.012+j*.686
            dome((x,y,belt+.094),(.224,.113,.21),cabin)
            dome((x,y,belt+.302),(.136,.073,.097),cabin)
    box((0,-.825,belt+.011),(1.402,.317,.127),trim)
    box((0,header+.012,height-.215),(.233,.057,.071),trim)
    tube((0,header+.012,height-.215),(0,header+.012,height-.061),.016,trim)
    line(16,lambda t:(-.364+.169*cos(tau*t),-.526-.046*sin(tau*t),belt+.052+.155*sin(tau*t)),.016,trim)
    if shade:
        foil=_paint('Folded foil',(.79,.80,.807),.46,.344)
        dark=_paint('Foil creases',(.494,.511,.537),.42,.388)
        for mat in (foil,dark):
            nodes=mat.node_tree.nodes
            links=mat.node_tree.links
            if not nodes.get('Crinkles'):
                t=nodes.new('ShaderNodeTexNoise')
                t.name='Crinkles'
                t.location=(-785,60)
                t.inputs['Scale'].default_value=79
                t.inputs['Roughness'].default_value=.72
                bump=nodes.new('ShaderNodeBump')
                bump.location=(-501,60)
                bump.inputs['Strength'].default_value=.51
                bump.inputs['Distance'].default_value=.026
                links.new(t.outputs[0],bump.inputs['Height'])
                links.new(bump.outputs[0],nodes['Principled BSDF'].inputs['Normal'])
        for i in range(18):
            def fold(u,v):
                t=lerp(-.924,.924,(i+u)/18)
                depth=.026+.055*(u if i%2==0 else 1-u)+.009*sin(t*53+v*19)
                return wind(-1,t,.079+v*(.823-.139*exp(-108*t*t)))+Vector((0,depth,-.002))
            patch(1,5,fold,dark if i%2 else foil,smooth=False)
    # Bumper contour lookup. A closed return under the edge of the bonnet
    # avoids the large flat front and vertical corners of a box-shaped body.
    def fascia(sign,x,z,lift=.009):
        u=max(-.993,min(.993,x/half))
        for _ in range(3):
            y=sign*(length-sweep(u))
            t=min(1,max(0,(z-foot)/(shoulder(y)-foot)))
            for i in range(1,12):
                ta,da=section((i-1)/11)
                tb,db=section(i/11)
                if t<=tb:
                    d=lerp(da,db,(t-ta)/(tb-ta))
                    break
            u=max(-.994,min(.994,x/(width(y)+d)))
        depth=.07*(1-t)**2+.009*t**7+.017*exp(-((t-.54)/.11)**2)
        return Vector((x,sign*(length-sweep(u)-depth*(1-u*u)+lift),z))
    def badge(sign,z):
        p=fascia(sign,0,z,.039)
        d=Vector((0,sign,0))
        if model in (1,4):
            dome(p,(.082,.023,.039),bright)
            dome(p+d*.008,(.074,.021,.032),blue)
            tube(p+d*.029+Vector((-.043,0,-.008)),p+d*.03+Vector((.04,0,.01)),.005,chrome,5)
            return
        if model in (2,3):
            for side in (-1,1):
                tube(p+Vector((0,0,-.031)),p+Vector((side*.048,0,.021)),.009,chrome,5)
                tube(p+Vector((0,0,-.012)),p+Vector((side*.06,0,.034)),.005,chrome,5)
            return
        tube(p-d*.03,p+d*.009,.044,bright,18)
        tube(p,p+d*.013,.035,carbon,18)
        for hand in (-1,1):
            tube(p+d*.016+Vector((hand*.027,0,.011)),p+d*.016+Vector((0,0,-.014)),.004,bright,5)

    def number_plate(sign,z):
        p=fascia(sign,0,z,.043)
        def decal(x,h,w,d,lift,mat):
            a=p.y+sign*lift
            panel(mat,(x-w/2,a,z+h-d/2),(x+w/2,a,z+h-d/2),
                      (x+w/2,a,z+h+d/2),(x-w/2,a,z+h+d/2))
        box(p,(.327,.034,.17),trim)
        decal(0,0,.304,.151,.018,plate)
        decal(0,.06,.303,.026,.019,blue)
        decal(0,-.062,.303,.021,.019,amber)
        # Invented block glyphs at plate scale.
        for i in range(6):
            x=(i-2.5)*.044
            bits=(0b1101101,0b0110111,0b1110110,0b1011011,0b1111110,0b1100110)
            for k in range(7):
                if bits[(i+model)%6] & (1<<k):
                    if k<3:
                        decal(x,(k-1)*.033,.023,.006,.020,blue)
                    else:
                        decal(x+(.012 if k%2 else -.012),.017 if k<5 else -.017,.006,.033,.020,blue)
    for sign in (-1,1):
        def bevel(u,v):
            t=sin((u-.5)*pi)
            a=end_pos(sign,t,1)
            c=hood(t,sign*length)
            p=a.lerp(c,v)
            p.y+=sign*.002*sin(pi*v)
            return p
        patch(26,3,bevel,paint,sign>0)
        front=sign<0
        horizon=shoulder(sign*length)
        def inset(lo,hi,bottom,top,mat,offset,lip):
            def at(u,v,depth):
                curve=(max(0,1-(2*v-1)**6))**.35
                width=lerp(lo,hi,v)*(.919+.081*curve)
                x=(2*u-1)*width
                z=lerp(bottom,top,v)+.009*(2*u-1)**2
                return fascia(sign,x,z,depth)
            patch(12,5,lambda u,v:at(u,v,offset),mat,sign>0)
            if lip:
                for v in (0,1):
                    line(8,lambda t:at(t,v,offset+.003),.008,lip)
                for u in (0,1):
                    line(5,lambda t:at(u,t,offset+.003),.009,lip)
        if front:
            lo,hi,low,high=[(.494,.394,.223,.422),(.306,.414,.491,.749),
                        (.529,.358,.199,.445),(.270,.443,.372,.691),
                        (.224,.37,.481,.615),(.378,.414,.489,.724)][model]
            inset(lo,hi,low,high,carbon,.012,chrome if model in (1,5) else trim)
            if model in (3,5):
                for j in range(-6,7):
                    line(4,lambda t:fascia(sign,j*lerp(lo,hi,t)/7.5,lerp(low,high,t),.021),.006,trim if model==3 else chrome)
            else:
                for j in range(1,5 if model==1 else 6):
                    t=j/(5 if model==1 else 6)
                    patch(7,1,lambda u,v:fascia(sign,(2*u-1)*lerp(lo,hi,t)*.96,
                          lerp(low,high,t)+(.019 if model==1 else .009)*v,.026),chrome if model==1 else trim)
            if model in (0,2):
                if model==0:
                    inset(.304,.416,.503,.568,trim,.018,chrome)
                badge(sign,.54 if model==0 else .514)
            else:
                badge(sign,(high+low)/2)
                inset(.517,.467,foot+.071,foot+.156,carbon,.017,None)
            if model in (1,3,4):
                number_plate(sign,.411 if suv else .394)
        else:
            number_plate(sign,horizon-.235)
            badge(sign,horizon-.105)
            inset(.69,.735,foot+.031,foot+.11,trim,.011,None)
        for side in (-1,1):
            # Swept-back polycarbonate lamp cluster. Outer lens, silver reflector,
            # projector barrels and the fine light-pipe at the lower edge.
            def lamp(t,f,h):
                x=side*lerp(.357 if model in (0,2,4) else .388,half*.96,t)
                y=length-sweep(abs(x)/half)
                dz=(.037+.041*sin(t*pi)**.7)*(1-.42*t**5)
                z=shoulder(sign*y)-(.107 if front else .145)+.023*t
                if model in (0,2,3):
                    z+=.047*t-.031
                if model==1:
                    z+=.024*sin(t*pi)-.011*t
                    dz*=1.14-.32*t
                elif model==2:
                    z+=.034*t
                    dz*=.575
                return fascia(sign,x,z+f*dz,h)
            for l,r,mat,d in [(-1.1,1.07,carbon,.017),(-.91,.93,reflector if front else rear,.022),
                              (-.87,-.667,bright,.028),(.72,.87,chrome if front else rear,.029)]:
                patch(10,2,lambda u,v:lamp(u,lerp(l,r,v),d),mat,side*sign>0)
            patch(4,2,lambda u,v:lamp(.776+.149*u,v*1.28-.619,.035),amber if front else rear,side*sign>0)
            for j in range(1 if model in (1,2,5) else 2):
                p=lamp(.231+.255*j,.009,.029)
                normal=Vector((side*(.207+.132*j),sign,.004)).normalized()
                if model==2:
                    patch(10,1,lambda u,v:lamp(.041+.67*u,-.36+.16*v,.036),bright,side*sign>0)
                    break
                for r,d,mat in ((.049,.01,bright),(.041,.012,carbon),(.031,.015,reflector if front else rear)):
                    tube(p-normal*.015,p+normal*d,r,mat,12)
                if model in (1,5):
                    for t in (.42,.50,.58,.66):
                        p=lamp(t,.064,.028)
                        tube(p-normal*.011,p+normal*.014,.021,bright,8)
            if front:
                def vent(u,v):
                    x=side*(.528+.261*u+.037*v-.018*sin(pi*u))
                    z=foot+.094+.136*v+.038*u+.033*u*v+.025*sin(pi*u)
                    if model in (1,4):
                        x-=side*.04*v
                        z+=.06*v
                    elif model in (0,5):
                        z-=.04*u*v
                    return fascia(sign,x,z,.014)
                if model in (1,2,4):
                    def lower(u,v):
                        p=vent(.06+u*.878,.165+.569*v)
                        return p
                    patch(7,3,lower,trim,side<0)
                    for j in range(2):
                        line(6,lambda u:lower(u,.243+j*.37),.008,bright)
                else:
                    patch(6,4,vent,trim,side<0)
                    line(6,lambda u:vent(u,.06),.009,chrome)
                    p=vent(.572,.484)
                    n=Vector((side*.327,sign,0))
                    tube(p-n*.009,p+n*.012,.042,chrome,13)
                    tube(p,p+n*.015,.034,reflector,13)
            else:
                p=fascia(sign,.617*side,foot+.061,.043)
                tube(p,p+Vector((0,.036,0)),.038,chrome,14)
                tube(p,p+Vector((0,.037,0)),.031,carbon,14)
    # Lathed tires, recessed discs, spoke wheels and hub caps.
    for side in (-1,1):
        for cy in axles:
            def pt(offset,rad,t):
                return (side*(half+offset),cy+rad*cos(t),radius+rad*sin(t))
            profile = [(-.224,.63),(-.217,.93),(-.184,1),(-.116,1),(-.111,.986),(-.103,1),
                       (-.041,1),(-.003,.936),(.006,.809),(.002,.682),(.012,.654),(-.018,.581)]
            start = len(b.v)
            steps = 28
            for d,r in profile:
                for j in range(steps):
                    b.v.append(Vector(pt(d,r*radius,j*tau/steps)))
            for j in range(steps):
                for i in range(len(profile)-1):
                    l = start+i*steps+j
                    h = start+i*steps+(j+1)%steps
                    ring = (l,h,h+steps,l+steps)
                    b.face(ring if side>0 else ring[::-1],rubber if i<9 else chrome,True)
            tube(pt(-.064,0,0),pt(-.059,0,0),radius*.634,trim,22)
            tube(pt(-.059,0,0),pt(-.055,0,0),radius*.46,reflector,18)
            tube(pt(-.068,0,0),pt(.013,0,0),.061,chrome,22)
            tube(pt(.013,0,0),pt(.016,0,0),.027,trim,18)
            for j in range(6 if suv else 5):
                a = j*tau/(6 if suv else 5)
                for hand in (-1,1):
                    angle = a+hand*(.134 if suv else .183)
                    panel(chrome,pt(.011,.047,a-.152),pt(.008,.648*radius,angle-.068),
                          pt(.008,.648*radius,angle+.068),pt(.011,.047,a+.152))
                    panel(reflector,pt(.01,.047,a-.152),pt(.008,.648*radius,angle-.068),
                          pt(-.007,.648*radius,angle-.056),pt(-.007,.047,a-.132))
                tube(pt(.014,.039,a),pt(.019,.039,a),.008,trim,6)
                tube(pt(.019,.039,a),pt(.021,.039,a),.005,chrome,6)
    return b.finish('Campus Parking • '+name+(' / silver sunshade' if shade else ''))


def furnish(collection):
    rng = Random(718)
    colors = [('Pearl white',(.826,.83,.815)),('Silver',(.467,.486,.511)),('Graphite',(.029,.031,.039)),
              ('Atlantic',(.018,.035,.083)),('Garnet',(.225,.032,.029)),('Sage',(.11,.153,.131))]
    paints = [_paint(name,rgb,.23 if i==0 else .54,.223,.87) for i,(name,rgb) in enumerate(colors)]
    models = {}
    def park(x,y,suv,color,yaw):
        near={-13.75:5,-11.25:2,-8.75:4,-1.25:1,3.75:0,6.25:3,8.75:2,11.25:4,13.75:5,16.25:0}
        model=near[x] if x in near else int(suv)+2*(round((x+2*y)*4.14)%3)
        shade=x==3.75
        if (model,shade) not in models:
            models[model,shade]=_vehicle(collection,model,paints[0],shade)
        data = models[model,shade]
        obj = bpy.data.objects.new(data.name+' / '+colors[color][0],data)
        collection.objects.link(obj)
        obj.location = (x,y,-.708)
        obj.rotation_euler.z = yaw
        paint_slot = obj.material_slots[list(data.materials).index(paints[0])]
        paint_slot.link = 'OBJECT'
        paint_slot.material = paints[color]
    # User-provided parking view. The walkway at x=1.25 remains unobstructed.
    for x,suv,color in ((-13.75,True,1),(-11.25,False,2),(-8.75,False,1),
                        (-1.25,True,0),(3.75,False,0),(6.25,True,3),
                        (8.75,False,0),(11.25,False,1),(13.75,True,2),(16.25,False,1)):
        yaw={-13.75:-.017,-11.25:pi+.019,-8.75:.021,11.25:-.018,13.75:pi+.015,16.25:pi-.024}
        park(x,36.95,suv,color,yaw.get(x,pi))
    stalls = [(36.95,[0,2,3,5,8,25,27,29]),
              (48.5,[0,4,7,12,17,22,25,28]),
              (54.0,[1,6,13,19,24,31]),(67,[7,14,22,25])]
    for y,slots in stalls:
        for n in slots:
            park(-38.75+n*2.5+rng.uniform(-.05,.05),y if y==36.95 else y+rng.uniform(-.08,.08),
                 rng.randrange(2),rng.choice((0,0,1,1,2,2,3,4,5)),
                 rng.choice([0,pi])+rng.uniform(-.025,.025))

