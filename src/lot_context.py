"""Small, editable street details along the north edge of the alumni lot.

The bicycles, stands and planting are illustrative. The positions leave the
covered entrance, drop-off aisle, marked stalls and entrance tour clear.
"""
from math import cos, sin, tau, pi
from random import Random


def accents(collection, Batch, material, grade):
    """Add bicycle parking by the blank wall and shade at the edge of the lot."""
    from vegetation import plant

    def paint(name, value, rough=.5, metal=0):
        return material('Alumni lot | '+name, value, rough, metal)

    steel = paint('Brushed stainless', 'bfcbcc', .31, .79)
    alloy = paint('Alloy', '83898a', .245, .73)
    tire = paint('Tread', '17191b', .78)
    dark = paint('Cables and grips', '24272b', .58)
    saddle = paint('Brown leather', '653626', .46)
    amber = paint('Amber reflector', 'ffab24', .25, .11)
    red = paint('Tail reflector', 'cd1b16', .2, .23)
    cream = paint('Ivory paint', 'eee7c8', .29, .31)
    frame_colors = [paint(n, h, .275, .42) for n,h in (
        ('Vermilion', 'bf3428'), ('Goldenrod', 'eda52f'),
        ('Harbor blue', '126b88'), ('Light sage', 'a5c9ba'))]

    def line(batch, pts, radius, mat, sides=8):
        for a,b in zip(pts,pts[1:]):
            batch.pipe(a,b,radius,mat,sides)

    def ring(batch, center, radius, thickness, mat, n=48, k=8, width=1.):
        # Swept torus in the XZ plane. The tyre, rim and chain ring share a hub axis.
        cx,cy,cz = center
        pts,faces = [],[]
        for i in range(n):
            t = tau*i/n
            for j in range(k):
                q = tau*j/k
                r = radius + thickness*cos(q)
                pts.append((cx+r*cos(t),cy+thickness*width*sin(q),cz+r*sin(t)))
                a,b = i*k+j,i*k+(j+1)%k
                faces.append((a,b,(b+k)%(n*k),(a+k)%(n*k)))
        batch.poly(pts,faces,mat)

    def rack(x, y, z):
        b = Batch(collection, 'Bicycle stand | Bent stainless', (x,y,z))
        for s in (-1,1):
            xx = s*.381
            b.pipe((xx,0,.008),(xx,0,.691),.025,steel,14)
            b.pipe((xx,0,0),(xx,0,.015),.072,alloy,20)
            for j in range(4):
                dx,dy = xx+.051*cos(j*pi/2),.051*sin(j*pi/2)
                b.pipe((dx,dy,.015),(dx,dy,.025),.008,steel,6)
            bend = [(s*(.25+.131*cos(t*pi/20)),0,.691+.131*sin(t*pi/20))
                    for t in range(11)]
            line(b,bend,.025,steel,14)
        b.pipe((-.251,0,.822),(.251,0,.822),.025,steel,14)
        b.finish()

    def bicycle(x,y,z,angle,i):
        city = i in (0,3)
        b = Batch(collection, 'Bicycle | '+('Town bike' if city else 'Road bike'),
                  (x,y,z), angle)
        color = frame_colors[i]
        trim = saddle if city else dark
        tire_radius = .021 if city else .015
        rz = .352
        hub = .526 if city else .508
        for side in (-1,1):
            axle = side*hub
            ring(b,(axle,0,rz),rz-tire_radius,tire_radius,tire,56,8)
            ring(b,(axle,0,rz),rz-2*tire_radius-.007,.009,alloy,56,6,1.18)
            ring(b,(axle,0,rz),rz-2*tire_radius-.014,.003,steel,48,4)
            b.pipe((axle,-.075,rz),(axle,.075,rz),.021,steel,12)
            for j in range(28):
                t = tau*j/28 + i*.197
                s = 1 if j%2 else -1
                r = rz-2*tire_radius-.009
                a = t+(.86 if j%4<2 else -.86)
                b.pipe((axle+.021*cos(a),.027*s,rz+.021*sin(a)),
                       (axle+r*cos(t),0,rz+r*sin(t)),.00155,steel,4)
            for s in (-1,1):
                b.pipe((axle,.022*s,rz),(axle,.03*s,rz),.029,alloy,12)
                b.pipe((axle,.068*s,rz),(axle,.083*s,rz),.011,dark,6)
            t = 1.03+i+side
            b.pipe((axle+.176*cos(t),.002,rz+.176*sin(t)),
                   (axle+.233*cos(t),.002,rz+.233*sin(t)),.007,amber,8)
            if city:
                for s in (-1,1):
                    line(b,[(axle+.376*cos(t*pi/20),s*.018,rz+.376*sin(t*pi/20))
                            for t in range(-1,21)],.007,steel)
                    b.pipe((axle,s*.049,rz),(axle+.35*side,s*.018,.48),.004,alloy,6)
        crank = (-.086,0,.295)
        seat = (-.208,0,.752 if city else .798)
        head_low,head_high = (.381,0,.723),(.326,0,.903 if city else .845)
        b.pipe(crank,seat,.02,color,12)
        b.pipe(crank,head_low,.026,color,12,.021)
        b.pipe((-.132,0,.47) if city else seat,head_high,.018,color,10)
        b.pipe(head_low,head_high,.027,color,12)
        # Paired seat stays, chain stays and curved fork blades.
        for s in (-1,1):
            rear = (-hub,.057*s,rz)
            b.pipe(rear,(-.086,.039*s,.295),.012,color,8)
            b.pipe(rear,seat,.011,color,8)
            line(b,[(hub,.051*s,rz),(.472,.051*s,.416),
                    (.399,.037*s,.674),head_low],.014,color)
            b.pipe((.391,.032*s,.664),(.391,.04*s,.738),.007,dark,7)
        b.pipe((-.21,0,seat[2]),(-.245,0,.925),.015,steel,10)
        # Tapered padded saddle.
        b.pipe((-.343,0,.949),(-.139,0,.948),.033,trim,10,.016)
        for s in (-1,1):
            b.pipe((-.339,s*.039,.949),(-.201,s*.008,.941),.031,trim,10,.018)
            b.pipe((-.274,s*.024,.926),(-.207,s*.024,.916),.005,steel,6)
        # Chain, chainring, cassette and pedals.
        gear = (-.086,.055,.295)
        ring(b,gear,.089,.008,alloy,32,6)
        for j in range(5):
            t = j*tau/5
            b.pipe(gear,(-.086+.086*cos(t),.055,.295+.086*sin(t)),.006,steel,6)
        b.pipe((-hub,.028,rz),(-hub,.049,rz),.055,alloy,16,.034)
        b.pipe((-.086,-.069,.295),(-.086,.068,.295),.027,alloy,12)
        for s in (-1,1):
            b.pipe((-.086,.055,.295+s*.093),(-hub,.049,rz+s*.043),.004,dark,6)
            a = i*1.39+.372
            ped = (-.086+s*.161*cos(a),s*.063,.295+s*.161*sin(a))
            b.pipe((-.086,s*.063,.295),ped,.011,steel,8)
            b.box(ped[0],s*.103,ped[2],.073,.091,.025,dark)
            b.box(ped[0],s*.148,ped[2],.048,.005,.014,amber)
        # Handlebars, brake levers and cables.
        height = 1.049 if city else .939
        line(b,[head_high,(.305,0,height-.033),(.399,0,height)],.014,alloy)
        b.pipe((.399,-.182,height),(.399,.182,height),.013,steel)
        for s in (-1,1):
            if city:
                line(b,[(.399,.178*s,height),(.324,.236*s,height+.035),
                        (.225,.257*s,height+.043)],.015,steel)
                b.pipe((.338,.235*s,height+.038),(.213,.265*s,height+.045),.019,trim)
            else:
                curved = [(.397+.076*sin(q*pi/12),s*.189,height-.076+.076*cos(q*pi/12))
                          for q in range(15)]
                line(b,curved,.015,dark)
                b.pipe(curved[-1],(.298,.19*s,height-.146),.016,dark)
            b.pipe((.4,.167*s,height),(.471,.202*s,height-.068),.007,dark,6)
            line(b,[(.411,.17*s,height),(.491,.111*s,height-.056),
                    (.476,.039*s,height-.122),(.391,.037*s,.698)],.003,dark,5)
        b.pipe((-.258,0,.843),(-.291,0,.843),.018,red,10)
        b.pipe((.383,0,height-.069),(.43,0,height-.069),.021,cream,10)
        # Luggage rack and open wire basket on the two commuters.
        if city:
            for s in (-1,1):
                b.pipe((-hub,.064*s,rz),(-.621,.076*s,.759),.006,steel,7)
                b.pipe((-.697,.076*s,.759),(-.267,.033*s,.759),.006,steel,7)
            for j in range(6):
                b.pipe((-.683+j*.065,-.07,.759),(-.683+j*.065,.07,.759),.004,alloy,6)
        if i==0:
            for l in range(3):
                x0,x1,y0,h = .454-l*.008,.654+l*.024,.107+l*.014,.795+.084*l
                line(b,[(x0,-y0,h),(x1,-y0,h),(x1,y0,h),(x0,y0,h),(x0,-y0,h)],.004,dark,6)
            for s in (-1,1):
                b.pipe((hub,s*.066,rz),(.583,s*.096,.796),.005,steel,6)
                for j in range(7):
                    b.pipe((.454+j*.033,s*.107,.795),(.438+j*.044,s*.135,.963),.002,dark,5)
                    b.pipe((.654,j*.035-.106,.795),(.702,j*.045-.135,.963),.002,dark,5)
            b.box(.551,0,.795,.201,.213,.009,dark)
        b.finish()

    # Park parallel to the wall. All bicycle parts stay behind y=32.65,
    # well away from the entrance, curb and first parked vehicle row.
    for i,(x,a) in enumerate(((-10.612,.021),(-13.32,pi-.034),(-15.42,-.053),(-18.47,pi+.029))):
        z = grade(x,32.28)+.004
        rack(x,32.075,z)
        bicycle(x,32.347,z,a,i)
    rack(-20.305,32.075,grade(-20.305,32.075)+.004)

    # Tree roots stay in the grass between the pavement and the crosswalk,
    # plus the two grassy verges flanking the background road.
    rng = Random(47301)
    def planted(kind,x,y,h):
        return plant(kind,(x,y,grade(x,y)-.072),h,rng.randrange(10000),collection)

    for x,y,h in [(-24.31,29.937,10.56),(-31.35,30.003,12.83),(-41.67,29.89,13.11),
                  (-46.86,36.61,10.19),(-47,47.55,12.37),(-46.94,56.82,10.17),
                  (-53.74,24.05,14.74),(-52.56,32.1,16.17),(-54.14,42.1,15.62),
                  (-53.13,53.36,13.7),(-68.35,31.4,13.06),(-69.08,47.92,14.32)]:
        planted('maple',x,y,h)

    bed = Batch(collection, 'Alumni lot | Planted borders')
    soil = paint('Dark bark mulch','493529',.92)
    for a,b,y,span,n in [(-25.71,-21.86,29.951,1.14,6),
                         (-32.03,-27.64,29.952,1.09,7),
                         (-41.66,-36.17,26.317,1.62,7),
                         (-31.81,-27.2,26.193,1.56,6)]:
        bed.box((a+b)/2,y,grade(a,y)-.049,b-a,span,.036,soil)
        for i in range(n):
            p = a+(b-a)*(i+.5)/n
            bush = planted('shrub',p,y+rng.uniform(-.065,.065),rng.uniform(.67,.967))
            bush.scale.y *= .79
    bed.finish()
    for y in [27.67,34.55,38.17,49.5,53.61]:
        for j in range(4):
            planted('shrub',-52.32+rng.uniform(-.43,.48),y+j*1.04,rng.uniform(.93,1.73))
