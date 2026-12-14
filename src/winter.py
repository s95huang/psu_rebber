"""Settled snow on Reber, with the approaches and traffic lanes plowed."""
import math
from random import Random


def snow(collection, Batch, material, grade):
    rng = Random(13512)
    rand, u = rng.random, rng.uniform
    powder = material('Winter • settled snow', 'f8fbff', .83, variation=('d5e0eb', 17, .005))
    crust = material('Winter • packed bank', 'edf3f9', .74, variation=('b5c2cc', 9, .013))
    grit = material('Winter • salt and grit', 'd0d7da', .57, variation=('7d7f80', 12, .011))
    ice = material('Winter • wet compacted ice', 'a8b0b6', .27, variation=('65696c', 6, .006))

    def finish():
        obj = b.finish()
        faces = obj.data.polygons
        faces.foreach_set('use_smooth', [True] * len(faces))

    def mesh(pts, nx, ny, mat):
        k = ny + 1
        quads = [(n, n+k, n+k+1, n+1) for i in range(nx)
                 for n in range(i*k, i*k+ny)]
        b.poly(pts, quads, mat)

    def field(l, r, a, c, slope=0, slope2=0, z=None, step=2.5):
        # Narrow skirt sinks into turf so the edge catches light above the walk.
        nx = max(1, math.ceil((r-l)/step))
        ny = max(1, math.ceil((c-a)/step))
        pts = []
        for i in range(-1, nx+2):
            x = l+(r-l)*min(nx,max(0,i))/nx
            if i == -1: x -= u(.036,.09)
            if i > nx: x += u(.036,.09)
            y0, y1 = a+x*slope, c+x*slope2
            for j in range(-1, ny+2):
                y = y0+(y1-y0)*min(ny,max(0,j))/ny
                if j == -1: y -= u(.035,.095)
                if j > ny: y += u(.035,.095)
                h = grade(x,y) if z is None else z
                if min(i,j,nx-i,ny-j) < 0:
                    h -= .061 if z is None else (.130 if z==-.605 else .008)
                else:
                    h += u(.046,.079) + .009*math.sin(x*1.4+y*.82)
                pts.append((x,y,h))
        mesh(pts,nx+2,ny+2,powder)

    def drift(x,y,x2,y2,z,w,h,step=.28,mat=powder,noise=.26,coarse=False):
        # Sweep a rounded, asymmetrical section around a wandering centreline.
        dx, dy = x2-x, y2-y
        length = math.hypot(dx,dy)
        nx = max(3,math.ceil(length/step))
        ax, ay = -dy/length, dx/length
        phases = (u(0,6.28),u(0,6.28))
        profile = ((-1,0),(-.58,.72),(0,1),(.60,.68),(1,0)) if coarse else (
            (-1,0),(-.81,.32),(-.54,.78),(-.19,.97),(.20,.92),(.59,.65),(.84,.21),(1,0))
        pts = []
        for i in range(nx+1):
            t = (i + (u(-.16,.16) if 0<i<nx else 0))/nx
            run = t*length
            cap = min(1,min(t,1-t)*nx/1.45)
            swing = math.sin(run*2.6+phases[0]) + .4*math.sin(run*7+phases[1])
            off = noise*(.38*swing+u(-.19,.19))
            bulge = 1+noise*(.42*math.cos(run*4.3+phases[1])+u(-.45,.44))
            depth = h*(1+noise*(.58*swing+u(-.55,.53)))
            for s,factor in profile:
                d = w*(off+s*bulge*(.65+.35*cap)*(1+noise*u(-.21,.21)))*.5
                px, py = x+t*dx+ax*d, y+t*dy+ay*d
                base = grade(px,py) if z is None else z
                height = depth*cap*factor*(1+noise*u(-.18,.18))
                if not factor or not cap: height = -min(.013,h*.32)
                pts.append((px,py,base+height))
        mesh(pts,nx,len(profile)-1,mat)

    b = Batch(collection,'Winter / lawns and planting beds')
    field(-120,120,-130,-23.6,0,.067,step=13)
    field(-120,120,72,170,step=13)
    for l,r in [(-120,-65),(-56,-50.18),(-47.83,-46),(51,120)]:
        field(l,r,-7.63,72,.067,step=5)
    field(-46,-42,-7.63,-2.37,.067)
    field(-46,-42,-.56,27.4)
    for l,r,end in [(-42,-35.6,.3),(-35.6,-32.4,-2.37),(-32.4,-26,.3),
                    (-26,-2.22,3.2),(2.22,25.45,3.2),(25.45,42,0)]:
        field(l,r,-7.63,end,.067,step=1.45)
        drift(l,-7.57+.067*l,r,-7.57+.067*r,None,.46,.13,.43,crust,.37)
    for l,r in [(-46,-21.3),(20.88,42.12)]:
        field(l,r,29.26,30.63,step=1.4)
        drift(l,30.55,r,30.55,-.72,.54,.18,.39,crust,.41)
        drift(l,29.33,r,29.33,-.72,.39,.13,.49,powder,.37,True)
    for l,r,y in [(-46,-35.6,25.16),(-32.5,-21.3,25.16),(20.88,32.1,25.42),(35.1,42.12,25.42)]:
        field(l,r,y,27.4,step=1.5)
        drift(l,27.31,r,27.31,-.72,.57,.15,.43,crust,.36,True)
    finish()

    b = Batch(collection,'Winter / Burrowes Road snowbanks')
    for a,c in [(-12.39,-10),(-22.42,-21.63)]:
        field(-120,120,a,c,.067,.067,step=2.5)
    for y,h,w in [(-12.35,.30,1.2),(-21.68,.24,.96),(-10.04,.13,.42)]:
        for l,r in [(-120,-47),(-47,44),(44,120)]:
            drift(l,y+.067*l,r,y+.067*r,None,w,h,.58 if l==-47 else 1.62,
                  crust,.43,l!=-47)
    finish()

    b = Batch(collection,'Winter / Alumni lot curbs and cleared footpath')
    for l,r in [(-40,0),(2.5,40)]:
        # A clean layer over the planted strip and a thrown ridge above it.
        field(l,r,34,34.55,z=-.605,step=1.5)
        drift(l,34.31,r,34.31,-.71,1.30,.285,.21,crust,.33)
        drift(l,34.22,r,34.22,-.605,.79,.15,.20,powder,.32)
        for _ in range(41):
            x = u(l+.22,r-.20)
            y = rng.choice([u(33.68,33.96),u(34.63,34.96)])
            drift(x-.24,y,x+u(.16,.98),y+u(-.10,.10),-.708,
                  u(.16,.54),u(.036,.157),.14,rng.choice([grit,crust]),.54,True)
    for x in (.04,2.48):
        drift(x,34,x,53.6,-.708,.41,.109,.185,crust,.44)
    for l,r in [(-21.25,-4.07),(4.07,20.83)]:
        drift(l,31.85,r,31.85,-.71,.55,.175,.26,powder,.41)
    for x in (-7.68,7.68):
        field(x-1.46,x+1.46,30.94,31.87,z=-.71,step=.52)
        drift(x-1.40,31.04,x+1.40,31.04,-.71,.35,.16,.29,powder,.34)
    for x in (-46,43.85):
        drift(x,34,x,72,-.71,1.48,.46,.49,crust,.44,True)
    drift(-46,72,44,72,-.71,1.56,.53,.48,crust,.41,True)
    finish()

    b = Batch(collection,'Winter / tire clearances and salt-stained slush')
    # Untouched snow between wheel tracks. The near pedestrian strip stays clear.
    for j,y in enumerate((36.95,48.5,54,67)):
        for i in range(32):
            if i==16 and j!=3: continue
            x = -38.75+i*2.5
            if rand()<.78:
                yy = y+u(-1.55,.03)
                drift(x+u(-.11,.11),yy,x+u(-.11,.11),yy+u(.73,2.53),
                      -.708,u(.46,1.16),u(.019,.065),.48,crust,.55,True)
            if rand()<.76:
                xx = x-1.24
                drift(xx,y-u(.23,2.28),xx+u(-.10,.10),y+u(.27,2.21),
                      -.708,u(.21,.54),u(.03,.095),.44,grit,.49,True)
    # Broken islands of crushed snow at the edges of plowed lanes.
    for _ in range(162):
        x = u(-17,17)
        y = rng.choice([u(38.24,39.70),u(34.6,35.07),u(45.91,46.76),u(33.58,33.97)])
        if -.36<x<2.8: continue
        z = -.710 if y<34 else -.708
        for j in range(rng.randint(1,3)):
            xx,yy = x+u(-.16,.16),y+u(-.19,.19)
            s = u(.046,.222)
            drift(xx-s,yy,xx+s,yy+u(-.086,.086),z,s*u(.5,1.36),s*u(.054,.24),
                  .16,rng.choice((grit,crust,ice)),.52,True)
    finish()

    b = Batch(collection,'Winter / roofs, coping and ledges')
    for l,r,a,c in [(-42,-26,.3,25.16),(25.45,41.94,0,25.42),(-26,25.45,3.2,22.2)]:
        field(l+.18,r-.18,a+.18,c-.18,z=11.58,step=3)
        for y,s in ((a,-1),(c,1)):
            for off,z,w,h in [(-.034,12.093,.295,.108),(.21,8.172,.445,.081)]:
                drift(l,y+s*off,r,y+s*off,z,w,h,.55,powder,.13,True)
        for x,s in ((l,-1),(r,1)):
            if abs(x)<41: continue
            for off,z,w,h in [(-.034,12.093,.295,.108),(.21,8.172,.445,.081)]:
                drift(x+s*off,a,x+s*off,c,z,w,h,.55,powder,.13,True)
    field(-21,20.7,22.30,30.83,z=7.96,step=2.6)
    for y,z,w,h in [(31.73,9.290,.41,.113),(31.94,8.2855,.415,.092)]:
        drift(-21.39,y,21.0,y,z,w,h,.39,powder,.16)
    for x,s in [(-21.3,-1),(20.88,1)]:
        drift(x+s*.045,22.24,x+s*.045,31.73,8.282,.37,.084,.43,powder,.15,True)
    for x in (-7.68,-2.56,2.56,7.68):
        if abs(x)>4: drift(x-1.51,30.987,x+1.51,30.987,.121,.17,.059,.21,powder,.17)
        for z in (3.629,4.412):
            drift(x-1.46,31.01,x+1.46,31.01,z,.127,.036,.31,powder,.17,True)
    for w,z in [(2.03,4.1825),(1.005,1.302)]:
        drift(-w/2,31.834,w/2,31.834,z,.105,.037,.16,powder,.19)
    finish()

    b = Batch(collection,'Winter / limestone sills and stair cheeks')
    for y,s,xc in [(3.2,-1,0),(.30,-1,-34.05),(0,-1,33.68),(25.16,1,-34.05),(25.42,1,33.68)]:
        for i in (range(-5,6) if xc==0 else (-1,0,1)):
            x = xc+i*(4.62 if xc==0 else 4.4)
            for k,z in enumerate((.778,4.598,8.608)):
                if i==0 and ((k<2 and not xc) or (k==0 and y!=0)): continue
                half = ((.93 if k==2 else 1.455) if xc==0 else (.795 if k==2 else .87))
                drift(x-half,y+s*.083,x+half,y+s*.083,z,.165,u(.029,.060),.38,powder,.22,True)
    for x,s in [(-42,-1),(41.94,1)]:
        for y in (3.44,8.08,12.77,17.36,21.98):
            for z in (.778,4.598,8.608):
                drift(x+s*.083,y-.82,x+s*.083,y+.82,z,.158,.046,.41,powder,.2,True)
    for x,y,width,n,d,flat in [(0,3.2,3.67,12,-1,1.42),(-34.05,.30,2.64,3,-1,1.43),
                                (-34.05,25.16,2.59,4,1,1.34),(33.68,25.42,2.59,4,1,1.34)]:
        a = 0
        for i in range(n+1):
            c = flat+i*.342+(1.96 if x==0 and i>=4 else 0)
            for side in (-1,1):
                xx = x+side*(width/2+.16)
                drift(xx,y+d*a,xx,y+d*c,.408+grade(x,y)*i/n,.421,u(.062,.102),.145,powder,.15)
            a = c
    finish()
