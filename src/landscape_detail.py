"""Burrowes Road ground planting. All planting positions are illustrative."""
from math import sin, cos, tau, floor, sqrt
from random import Random

import bpy
from mathutils import Vector


def enrich(collection, grade):
    """Plant low spring borders, tree wells, and grass at the paving margins."""
    rng = Random(42319)
    u = rng.uniform
    up = Vector((0,0,1))

    def radial(t):
        return Vector((cos(t),sin(t),0))

    def surface(x,y):
        # Mirror the mesh's two-metre sampling, including changes of slope.
        a = floor(x/2)*2
        f = .5*(x-a)
        return (1-f)*grade(a,y)+f*grade(a+2,y)-.052

    def mat(name, color):
        key = 'Spring / '+name
        if key in bpy.data.materials:
            return bpy.data.materials[key]
        m = bpy.data.materials.new(key)
        m.diffuse_color = (*color,1)
        m.use_nodes = True
        p = m.node_tree.nodes.get('Principled BSDF')
        p.inputs['Base Color'].default_value = m.diffuse_color
        p.inputs['Roughness'].default_value = .74
        return m

    greens = [mat('Sedge '+str(i),rgb) for i,rgb in enumerate([
        (.022,.066,.021), (.054,.119,.037), (.095,.174,.043),
        (.163,.237,.057), (.258,.29,.066), (.093,.173,.113)])]
    ground = [mat('Hardwood mulch '+str(i),rgb) for i,rgb in enumerate([
        (.044,.023,.014), (.091,.049,.027), (.134,.069,.031), (.206,.13,.066)])]
    cream = mat('Ivory petals',(.93,.84,.62))
    lemon = mat('Daffodil',(.96,.65,.088))
    orange = mat('Corolla',(.83,.338,.018))
    lawn = [mat('Fescue '+str(i),rgb) for i,rgb in enumerate([
        (.08,.139,.026),(.131,.202,.039),(.212,.283,.069),(.171,.232,.049)])]

    verts, faces, slots, indices = [], [], {}, []
    def panel(mat,*points):
        i = len(verts)
        verts.extend(points)
        faces.append(tuple(range(i,len(verts))))
        indices.append(slots.setdefault(mat,len(slots)))

    def save(name):
        mesh = bpy.data.meshes.new('Planting | '+name)
        mesh.from_pydata(verts,[],faces)
        for s in slots:
            mesh.materials.append(s)
        mesh.polygons.foreach_set('material_index',indices)
        mesh.update()
        obj = bpy.data.objects.new(mesh.name,mesh)
        collection.objects.link(obj)
        verts.clear()
        faces.clear()
        indices.clear()
        slots.clear()

    def sedge(base, size, count):
        # Wide tapered leaves arch out of a dense crown.
        t = u(0,tau)
        for j in range(count):
            r = radial(t + j*2.39996 + u(-.36,.36))
            f = u(.13,.96)
            p = base + r*(size*.13*f)
            h = size*u(.74,1.27)
            k = p + (r*.32*f + up*(.78-.38*f))*h
            q = p + (r*f + up*(1.09-.97*f))*h
            w = r.cross(up)*size*u(.021,.049)
            color = rng.choice((0,1,1,2,2,3,5))
            panel(greens[color],p-w,p+w,k+w,k-w)
            panel(greens[min(color+1,5)],k-w,k+w,q)

    def flowers(base, count):
        petal = lemon if rng.random() < .59 else cream
        for _ in range(count):
            d = radial(u(0,tau))
            p = base + d*u(.008,.16)
            q = p + up*u(.23,.397) + d*u(.006,.048)
            v = d.cross(up)*.0038
            panel(greens[2],p-v,p+v,q+v,q-v)
            panel(greens[1],p-d*.003,p+d*.003,q+d*.003,q-d*.003)
            # Bent neck and six recurved petals around a small trumpet.
            n = Vector((u(-.84,.84),u(-1,.04),u(.31,.96))).normalized()
            a = up.cross(n).normalized()
            b = n.cross(a)
            h = u(.039,.061)
            def ring(angle):
                return (a*cos(angle)+b*sin(angle))*h
            for j in range(6):
                theta = tau*j/6
                c = ring(theta)
                w = ring(theta+tau/4)*.325
                panel(petal,q,q+.56*c-w+.24*h*n,q+c+.12*h*n,q+.56*c+w+.24*h*n)
                c1 = ring(theta+tau/6)
                panel(orange if j%3 else lemon,q+c*.19,q+c1*.19,
                      q+c1*.33+n*h*.54,q+c*.33+n*h*.54)
                panel(lemon,q,q+c*.19,q+c1*.19)
            sedge(p,u(.215,.335),5)

    # Narrow planted islands outside the entrance retaining cheeks, plus
    # irregular mulch wells around existing maples and cherry trees.
    beds = [(-31.9,-6.55,2.06,1.78),(-20,-5.3,1.63,1.37),
            (24.3,-4,1.37,1.19),
            (-3.52,-2.77,1.00,1.85),(3.52,-2.77,1.00,1.85)]
    for k,(x,y,rx,ry) in enumerate(beds):
        def at(t,f):
            spread = f*(1+.043*sin(3*t+k)+.027*cos(5*t+k))
            a = x+rx*spread*cos(t)
            b = y+ry*spread*sin(t)
            return Vector((a,b,surface(a,b)+.017+.043*(1-f)))
        center = at(0,0)
        for j in range(48):
            a,b = at(tau*j/48,1),at(tau*(j+1)/48,1)
            panel(ground[0],a,b,center)
            panel(ground[1],a-up*.041,b-up*.041,b,a)
        for j in range(330):
            p = at(u(0,tau),sqrt(rng.random())*.974)
            r = radial(u(0,tau))*u(.018,.069)
            w = r.cross(up)*u(.21,.56)
            s = p+up*u(.003,.017)
            panel(rng.choice(ground),p-r+up*.002,s-w,p+r+up*.002,s+w)
        save('Mulch and bark %02d'%(k+1))
        groups = 20 if k<3 else 26
        for i in range(groups):
            angle = tau*(i+u(-.23,.23))/groups
            p = at(angle,u(.48,.86))-up*.028
            sedge(p,u(.18,.379),rng.randint(16,29))
            if i%6 in (1,2,3):
                flowers(p,rng.randint(3,6))
        if k>=3:
            for j in range(8):
                p = at(u(0,tau),u(.05,.5))-up*.028
                sedge(p,u(.25,.36),30)
                if j%3 == 0:
                    flowers(p,5)
        save('Daffodils and sedges %02d'%(k+1))

    # A broken planting edge softens the existing foundation shrubs.
    for i,(a,b,y) in enumerate(((-23.6,-3.08,-.34),(3.08,23.6,-.34),
                                (-31.87,-26.6,-.86),(26.2,41,-.85))):
        for j in range(round((b-a)*1.8)):
            x = a+(j+u(.09,.91))/1.8
            yy = y + u(-.113,.18)
            p = Vector((x,yy,grade(x,yy)-(.047 if y>-.5 else .017)))
            sedge(p,u(.227,.414),rng.randint(14,26))
            if j%8 in (1,2,3):
                flowers(p,rng.randint(4,7))
        save('Foundation borders %02d'%(i+1))

    # Scattered short clumps along the sidewalk. Keep tree wells, the branch
    # walk and the full approach to the stairs clear.
    for i in range(4):
        for _ in range(1000):
            if i < 2:
                x = u(-47,14)
                y = .067*x + (-7.58+u(0,.57)**2 if i==0 else -10.06-u(0,.65)**2)
            elif i == 2:
                x = u(-45,-4)
                y = u(-8.5,-2.54)
            else:
                x = rng.choice((-1,1))*u(2.23,6.36)
                y = u(-7.25,-1.12)
            if abs(x)<2.22 or any(((x-a)/w)**2+((y-b)/h)**2 < 1.12 for a,b,w,h in beds):
                continue
            z = surface(x,y)
            for j in range(5):
                r = radial(u(0,tau))
                p = Vector((x,y,z-.009))+r*u(.001,.034)
                side = r.cross(up)*u(.004,.009)
                panel(rng.choice(lawn),p-side,p+side,p+up*u(.041,.113)+r*u(.009,.046))
        save('Turf margins %02d'%(i+1))

    # A few petals blown out from the flowering canopy.
    for a,b,r in ((-20,-5.3,3.1),(24.3,-4,1.85),(-31.9,-6.55,2.95)):
        for _ in range(122):
            f = u(.655,1)
            angle = u(0,tau)
            x,y = a+r*f*cos(angle),b+r*f*sin(angle)
            p = Vector((x,y,surface(x,y)+.005))
            v = radial(u(0,tau))*u(.012,.044)
            w = v.cross(up)*.52
            panel(cream if a != -31.9 else ground[3],p-v,p-w+up*.004,p+v+up*.006,p+w)
    save('Scattered petals and leaves')
